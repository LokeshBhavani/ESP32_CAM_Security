<div align="center">

# 📷 ESP32-CAM Facial Recognition Security System

**Ultrasonic-Triggered Boardroom Access Control with Firebase, Python Cloud Functions & Telegram Alerts**

[![Hardware](https://img.shields.io/badge/Hardware-ESP32--CAM-0D1117?style=for-the-badge&logo=espressif&logoColor=E7352C)](./Esp32CAM_Security.ino)
[![Cloud](https://img.shields.io/badge/Cloud-Firebase%20%2B%20Python-0D1117?style=for-the-badge&logo=firebase&logoColor=FFCA28)](./functions/main.py)
[![Alerts](https://img.shields.io/badge/Alerts-Telegram%20Bot-0D1117?style=for-the-badge&logo=telegram&logoColor=00FFFF)](./functions/main.py)

</div>

---

### 📌 Overview

A smart boardroom security system built with an **AI-Thinker ESP32-CAM** and an **HC-SR04 ultrasonic sensor**. When someone approaches within **10 cm**, the ESP32-CAM triggers its flash LED, captures a VGA JPEG frame, and uploads it to **Firebase Storage**—invoking a **Python Cloud Function** that verifies the face against registered Firestore records and sends an instant photo alert to **Telegram**.

---

### ✨ Key Features

* **Proximity-Triggered Capture:** Polls the HC-SR04 sensor (`≤ 10 cm`) so images are captured only on approach, avoiding continuous video streaming overhead.
* **Cloud Facial Recognition:** Python Cloud Function (`face_recognition`) compares 128-D face encodings against authorized personnel stored in Cloud Firestore.
* **Instant Telegram Notifications:** Sends real-time photo alerts classified as **Authorized Entry**, **Unauthorized Person**, or **No Face Detected**.
* **Hardware Power & Logic Protection:** Uses a dedicated **5V DC buck converter** to prevent brownout resets during Wi-Fi + flash spikes, plus a **`1kΩ / 2kΩ` voltage divider** to step the 5V `ECHO` signal down to safe 3.3V ESP32 logic.

---

### 🔌 Wiring & Pinout

<div align="center">
  <img src="./Connections.png" alt="ESP32-CAM Security System Wiring Diagram" width="85%">
</div>

| Component / Signal | ESP32-CAM Pin | Notes |
| :--- | :--- | :--- |
| **HC-SR04 `TRIG`** | `GPIO 13` | Ultrasonic trigger pulse |
| **HC-SR04 `ECHO`** | `GPIO 15` | 5V stepped down to 3.3V via `1kΩ + 2kΩ` resistor divider |
| **Onboard Flash LED** | `GPIO 4` | Illuminates subject during frame capture |
| **5V Buck Converter (`VOUT+`)** | `5V` | Regulated 5V power rail for ESP32-CAM & HC-SR04 |
| **Common Ground (`VOUT-`)** | `GND` | Shared ground across all modules |

---

### 🚀 Quick Setup

1. **Flash Firmware:** Open `Esp32CAM_Security.ino` in Arduino IDE (board: **AI Thinker ESP32-CAM**), add your Wi-Fi and Firebase credentials, ground `GPIO 0`, and upload.
2. **Deploy Cloud Functions:** Add your Telegram Bot Token and Chat ID in `functions/main.py`, then run:
   ```bash
   firebase deploy --only functions
