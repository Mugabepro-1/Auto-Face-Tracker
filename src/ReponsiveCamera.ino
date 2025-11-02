#include <Stepper.h>

const int stepsPerRevolution = 2048; // for 28BYJ-48 + gearbox
Stepper myStepper(stepsPerRevolution, 8, 10, 9, 11);

// Controls
int currentDirection = 0; // -1 = left, 0 = stop, +1 = right
int stepsPerIteration = 1; // number of micro-steps per loop iteration (1 is safest)
unsigned long statusInterval = 500; // ms between status prints
unsigned long lastStatusTime = 0;

void setup() {
  Serial.begin(9600);
  myStepper.setSpeed(10); // base RPM for step() calls (not critical here)
  Serial.println("STEPper DEBUG READY");
  Serial.println("Waiting for commands: 'L', 'R', 'S' (newline terminated)");
}

void loop() {
  // Read incoming serial chars (non-blocking)
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r' || c == '\n') {
      // ignore newlines
      continue;
    }
    c = toupper(c);
    Serial.print("DEBUG: Received raw char: ");
    Serial.println(c);

    if (c == 'L') {
      currentDirection = -1;
      Serial.println("DEBUG: Command -> LEFT");
    } else if (c == 'R') {
      currentDirection = 1;
      Serial.println("DEBUG: Command -> RIGHT");
    } else if (c == 'S') {
      currentDirection = 0;
      Serial.println("DEBUG: Command -> STOP");
    } else {
      Serial.print("DEBUG: Unknown command: ");
      Serial.println(c);
    }
  }

  // Act on currentDirection: step small amount each loop (keeps MCU responsive)
  if (currentDirection != 0) {
    // Step forward or backward a small number of steps
    myStepper.step(currentDirection * stepsPerIteration);
  } else {
    // stopped: you can optionally idle here
  }

  // Periodic status print so the Serial Monitor shows activity
  unsigned long now = millis();
  if (now - lastStatusTime >= statusInterval) {
    lastStatusTime = now;
    Serial.print("STATUS: dir=");
    if (currentDirection < 0) Serial.print("L");
    else if (currentDirection > 0) Serial.print("R");
    else Serial.print("S");
    Serial.print(" | stepsPerIter=");
    Serial.println(stepsPerIteration);
  }

  // tiny delay so serial prints don't flood (tweak if needed)
  delay(2);
}






























