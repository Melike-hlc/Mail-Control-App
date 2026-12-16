import email, imaplib, os, re, shutil, sqlite3, sys, tempfile, threading, time, webbrowser
from email.header import decode_header, make_header

import serial, uvicorn
from fasthtml.common import *

os.chdir(os.path.dirname(os.path.abspath(__file__)))
if sys.stdout is None:  # running windowless with pythonw
    sys.stdout = sys.stderr = open("log.txt", "a", encoding="utf-8", buffering=1)

PORT = os.environ.get("ARDUINO_PORT", "COM3")
ADDRESS = os.environ.get("MAIL_ADDRESS")
PASSWORD = os.environ.get("MAIL_PASSWORD")
URL = "http://127.0.0.1:5001"

messages, status, mail_new = [], "Connecting...", False

# ---- WhatsApp (copied from your first file) ----
DB_PATH = os.path.join(
    os.environ["LOCALAPPDATA"],
    "Microsoft", "Windows", "Notifications", "wpndatabase.db",
)

QUERY = """
SELECT n.Payload
FROM Notification n
JOIN NotificationHandler h ON n.HandlerId = h.RecordId
WHERE n.Type = 'badge' AND LOWER(h.PrimaryId) LIKE '%whatsapp%'
"""


def has_unread():
    tmp = tempfile.mkdtemp()
    try:
        for suffix in ("", "-wal", "-shm"):
            src = DB_PATH + suffix
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(tmp, "w.db" + suffix))
        con = sqlite3.connect(os.path.join(tmp, "w.db"))
        try:
            rows = con.execute(QUERY).fetchall()
        finally:
            con.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    for (payload,) in rows:
        if isinstance(payload, bytes):
            payload = payload.decode("utf-8", errors="ignore")
        match = re.search(r'value="([^"]*)"', str(payload))
        value = match.group(1).strip().lower() if match else ""
        if value not in ("", "0", "none"):
            return True
    return False


# ---- Mail ----
def decode(x):
    return str(make_header(decode_header(x or "")))

def check_mail():
    global messages, status, mail_new
    try: last = int(open("last_uid.txt").read())
    except (OSError, ValueError): last = None
    while True:
        try:
            with imaplib.IMAP4_SSL("imap.gmail.com", timeout=20) as m:
                m.login(ADDRESS, PASSWORD)
                m.select("INBOX", readonly=True)
                uids = m.uid("search", None, "X-GM-RAW", '"category:primary"')[1][0].split()[-20:]
                found = []
                for uid in reversed(uids):  # newest first
                    data = m.uid("fetch", uid, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")[1]
                    h = email.message_from_bytes(data[0][1])
                    found.append((decode(h["From"]), decode(h["Subject"]), h["Date"]))
            messages = found
            if uids:
                newest = int(uids[-1])
                if last is not None and newest > last: mail_new = True
                last = newest
                with open("last_uid.txt", "w") as f: f.write(str(last))
            status = "Last check: " + time.strftime("%H:%M:%S")
        except Exception as e:
            status = f"Mail error: {e}"
        time.sleep(30)

# ---- Arduino ----
def arduino_loop():
    while True:
        try:
            with serial.Serial(PORT, 9600, timeout=1) as arduino:
                time.sleep(2)  # Arduino resets when the port opens
                next_check = 0
                while True:
                    if time.time() >= next_check:  # WhatsApp every 10 seconds
                        next_check = time.time() + 10
                        try: arduino.write(b"1" if has_unread() else b"0")
                        except Exception as e: print("WhatsApp:", e)
                    arduino.write(b"M" if mail_new else b"m")
                    if arduino.readline().strip() == b"A":  # button
                        webbrowser.open(URL)
        except (serial.SerialException, OSError) as e:
            print("Arduino:", e)
            time.sleep(5)

# ---- Web page ----
app, rt = fast_app()

def message_list():
    return Div(P(Small(status)),
        *[Article(Strong(subject), P(sender), Small(date)) for sender, subject, date in messages],
        id="list", hx_get="/refresh", hx_trigger="every 10s", hx_swap="outerHTML")

@rt("/")
def get():
    global mail_new
    mail_new = False  # page opened: mail LED off
    return Titled("Inbox", message_list())

@rt("/refresh")
def get():
    return message_list()

if __name__ == "__main__":
    if ADDRESS and PASSWORD:
        threading.Thread(target=check_mail, daemon=True).start()
    else:
        status = "Mail is not configured"
    threading.Thread(target=arduino_loop, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=5001, access_log=False)
