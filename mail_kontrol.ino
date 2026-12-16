// Mail LED: pin 8 (with a 220 ohm resistor)
// WhatsApp LED: pin 13 (on-board LED, or external with 220 ohm)
// Button (opens the mail page): between pin 2 and GND
bool wasPressed = false;

void setup() {
  Serial.begin(9600);
  pinMode(8, OUTPUT);
  pinMode(13, OUTPUT);
  pinMode(2, INPUT_PULLUP);
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == 'M') digitalWrite(8, HIGH);   // new mail
    if (c == 'm') digitalWrite(8, LOW);    // mail page opened
    if (c == '1') digitalWrite(13, HIGH);  // WhatsApp on
    if (c == '0') digitalWrite(13, LOW);   // WhatsApp off
  }

  bool pressed = digitalRead(2) == LOW;
  if (pressed && !wasPressed) Serial.println("A");
  wasPressed = pressed;
  delay(30);
}
