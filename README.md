# 🤖 Face Tracking with Arduino and OpenCV

A real-time **face tracking system** that uses **OpenCV** for computer vision and **Arduino** to control a **stepper motor**.  
The camera detects a human face, determines its position on screen, and rotates the motor **left** or **right** to keep the face centered.

---


## 🚀 Features

- Real-time face detection using OpenCV  
- Smooth serial communication between Python and Arduino  
- Stepper motor control using Arduino `Stepper.h` library  
- Auto-adjusts motor direction based on face position  

---

## ⚙️ Hardware Requirements

| Component | Description |
|------------|--------------|
| Arduino Uno / Nano | Microcontroller board |
| 28BYJ-48 Stepper Motor + ULN2003 Driver | For rotation |
| USB Cable | Connect Arduino to PC |
| Webcam | For face detection |

---

## 💻 Software Requirements

- Python 3.x  
- Arduino IDE  
- OpenCV (`cv2`)  
- NumPy  
- PySerial  

### Install Python Dependencies:
```bash
pip install opencv-python numpy pyserial
