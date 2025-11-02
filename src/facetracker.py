import cv2
import numpy as np
import serial
import time
import serial.tools.list_ports

# ============================================
# CONFIGURATION
# ============================================
ARDUINO_CONNECTED = True  # SET TO False TO TEST WITHOUT ARDUINO
BAUD_RATE = 9600
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
CENTER_THRESHOLD = 80  # Dead zone in pixels

# Auto-detect Arduino port (optional fallback)
def find_arduino_port():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "Arduino" in port.description or "ACM" in port.device or "COM" in port.device:
            print(f"Arduino found at {port.device}")
            return port.device
    return None

ARDUINO_PORT = find_arduino_port() or '/dev/ttyACM0'  # Change if needed

# ===m=========================================
# ARDUINO SETUP
# ============================================
arduino = None
if ARDUINO_CONNECTED:
    try:
        arduino = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("✅ Arduino connected on", ARDUINO_PORT)
    except Exception as e:
        print(f"❌ Arduino connection failed: {e}")
        ARDUINO_CONNECTED = False

# ============================================
# FACE DETECTION SETUP
# ============================================
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
if face_cascade.empty():
    raise IOError("Failed to load haarcascade XML!")

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

prev_face_center = None
prev_time = time.time()
last_command = 'S'
last_command_time = time.time()

print("🎥 Face Tracking System Started! Press 'q' to quit")

# ============================================
# MAIN LOOP
# ============================================
while True:
    ret, frame = cap.read()
    if not ret:
        print("Camera read failed!")
        break

    frame = cv2.flip(frame, 1)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))

    frame_center_x = FRAME_WIDTH // 2
    frame_center_y = FRAME_HEIGHT // 2

    # Draw UI
    cv2.line(frame, (frame_center_x - 20, frame_center_y), (frame_center_x + 20, frame_center_y), (0, 255, 0), 2)
    cv2.line(frame, (frame_center_x, frame_center_y - 20), (frame_center_x, frame_center_y + 20), (0, 255, 0), 2)
    cv2.rectangle(frame, (frame_center_x - CENTER_THRESHOLD, 0),
                  (frame_center_x + CENTER_THRESHOLD, FRAME_HEIGHT), (0, 255, 255), 1)

    motor_command = 'S'
    movement_direction = "CENTERED"
    speed = 0.0

    if len(faces) > 0:
        # Largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        face_center_x = x + w // 2
        face_center_y = y + h // 2

        # Draw face
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 3)
        cv2.circle(frame, (face_center_x, face_center_y), 5, (0, 0, 255), -1)
        cv2.line(frame, (face_center_x, face_center_y), (frame_center_x, frame_center_y), (255, 0, 255), 2)

        offset_x = face_center_x - frame_center_x
        offset_y = face_center_y - frame_center_y

        # Direction logic
        if offset_x < -CENTER_THRESHOLD:
            motor_command = 'L'
            movement_direction = "LEFT"
        elif offset_x > CENTER_THRESHOLD:
            motor_command = 'R'
            movement_direction = "RIGHT"
        else:
            motor_command = 'S'

        # Speed calculation
        current_time = time.time()
        if prev_face_center is not None:
            dt = current_time - prev_time
            if dt > 0:
                dx = face_center_x - prev_face_center[0]
                dy = face_center_y - prev_face_center[1]
                distance = np.sqrt(dx**2 + dy**2)
                speed = distance / dt
        prev_face_center = (face_center_x, face_center_y)
        prev_time = current_time

    else:
        cv2.putText(frame, "No Face Detected", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        prev_face_center = None
        motor_command = 'S'
        offset_x = 0
        offset_y = 0

    # === SEND COMMAND TO ARDUINO (WITH DEBOUNCE & DEBUG) ===
    current_time = time.time()
    if ARDUINO_CONNECTED and arduino:
        # Only send if command changed OR every 0.1s (avoid spam)
        if motor_command != last_command or (current_time - last_command_time > 0.1):
            try:
                cmd_str = motor_command + '\n'  # Add newline for reliability
                arduino.write(cmd_str.encode())
                print(f"Sent to Arduino: '{motor_command}' | Direction: {movement_direction} | Offset: {offset_x:+4d}")
                last_command = motor_command
                last_command_time = current_time
            except Exception as e:
                print(f"Serial write error: {e}")
                ARDUINO_CONNECTED = False

    # === DISPLAY INFO ===
    cv2.putText(frame, f"Direction: {movement_direction}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(frame, f"Speed: {speed:.1f} px/s", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(frame, f"Offset X: {offset_x:+4d} px", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    if ARDUINO_CONNECTED:
        cv2.putText(frame, f"Motor: {motor_command}", (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

    cv2.imshow('Auto Face Tracking', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ============================================
# CLEANUP
# ============================================
cap.release()
cv2.destroyAllWindows()

if ARDUINO_CONNECTED and arduino:
    try:
        arduino.write(b'S\n')
        time.sleep(0.1)
        arduino.close()
        print("Arduino stopped and closed.")
    except:
        pass

print("System stopped. Bye!")