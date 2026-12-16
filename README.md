# Mail and WhatsApp Notification Light

A notification system running on a Windows PC and a single Arduino.

- When a new email arrives in Gmail's **Primary** tab, the mail light turns on.
- While there are unread messages on WhatsApp, the WhatsApp light turns on.
- Pressing the button opens the last 20 primary emails in the browser and turns off the mail light.

## Files

| File | Role |
|---|---|
| `main.py` | Mail and WhatsApp monitoring, Arduino communication, web page |
| `mail_kontrol.ino` | Lights and button on the Arduino |

## Circuit

| Component | Connection |
|---|---|
| Mail LED | Pin 8 → 220 Ω → LED → GND |
| WhatsApp LED | Built-in LED or Pin 13 → 220 Ω → LED → GND |
| Button | Pin 2 ↔ GND |

## Setup

1. Upload `mail_kontrol.ino` using the Arduino IDE, then close the Serial Monitor.
2. Install the required libraries:

   ```powershell
   pip install python-fasthtml pyserial
