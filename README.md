<div align="center">

# 📷 ESP32-CAM Facial Recognition Boardroom Security System

**Ultrasonic-Triggered Access Control with Firebase Storage, Python Cloud Functions & Telegram Alerts**

[![Platform](https://img.shields.io/badge/Hardware-ESP32--CAM%20(AI--Thinker)-0D1117?style=for-the-badge&logo=espressif&logoColor=E7352C)](./esp32_cam_security.ino)
[![Backend](https://img.shields.io/badge/Cloud-Firebase%20%2B%20Python-0D1117?style=for-the-badge&logo=firebase&logoColor=FFCA28)](./functions/main.py)
[![Alerts](https://img.shields.io/badge/Notifications-Telegram%20Bot-0D1117?style=for-the-badge&logo=telegram&logoColor=00FFFF)](./functions/main.py)

</div>

---

### 📌 Overview

A smart **boardroom access control and security surveillance system** built using the **AI-Thinker ESP32-CAM** module and an **HC-SR04 ultrasonic proximity sensor**. 

When a person approaches within **10 cm** of the boardroom entrance, the system triggers the onboard Flash LED, captures a **640×480 VGA JPEG**, and uploads it directly to **Firebase Storage**. A **Firebase Cloud Function (Python 3.11)** running `face_recognition` is automatically triggered to verify the person's identity against authorized Firestore records and dispatch instant, real-time photo alerts to **Telegram**.

---

### ✨ Key Features

* **Ultrasonic Distance Trigger:** Polled by HC-SR04 (`TRIG` at GPIO 13, `ECHO` at GPIO 15). Captures images only when entry threshold `≤ 10 cm` is crossed, eliminating continuous streaming overhead.
* **Dual-Core Cloud Face Recognition Pipeline:** Real-time Python 3.11 Cloud Function comparing 128-D face encodings against the `employees` collection with a strict tolerance threshold of `0.5`.
* **Instant Telegram Alerts:** Dispatches real-time security alerts directly to a Telegram chat containing access status, confidence score, and photographic proof:
  * `✅ AUTHORIZED`: Access granted with matched employee name and ID.
  * `🚨 SECURITY BREACH`: Unauthorized person detected.
  * `🟦 MOTION DETECTED`: Presence detected with no face identified.
* **Robust Hardware Stabilizations:** Designed with a dedicated 5V DC-DC buck converter rail to prevent ESP32-CAM brownout resets during camera + Flash LED power spikes, and a `1 kΩ / 2 kΩ` voltage divider on the `ECHO` pin to protect 3.3V logic.

---

### 🔌 Hardware Architecture & Wiring

<div align="center">
  <img src="./Connections.png" alt="ESP32-CAM Security System Wiring Diagram" width="85%">
</div>

#### Pin Assignment Table

| Component / Signal | ESP32-CAM Pin | Notes |
| :--- | :--- | :--- |
| **HC-SR04 `TRIG`** | `GPIO 13` | Trigger input pulse |
| **HC-SR04 `ECHO`** | `GPIO 15` | Voltage divided via `1 kΩ / 2 kΩ` to drop 5V to safe 3.3V logic |
| **Onboard Flash LED** | `GPIO 4` | Triggered for 100 ms during exposure |
| **Power Output (5V)** | `5V` | Regulated 5V output from Buck Converter |
| **Common Ground** | `GND` | Common ground across Buck Converter, ESP32, and HC-SR04 |

---

### 🛠️ Field Deployment Lessons Solved

1. **Power Supply & Brownout Protection:** Built with a dedicated 5V DC-DC buck converter. Standard USB-TTL programmers often fail during simultaneous WiFi transmission and high-current Flash LED pulses.
2. **Logic Level Shifting:** Added a `1 kΩ` and `2 kΩ` voltage divider on the HC-SR04 `ECHO` line to scale down 5V return pulses to 3.3V, safeguarding GPIO 15 from overvoltage.
3. **Firestore Face Encoding Serialization:** Converts 128-dimensional NumPy arrays into native Python lists (`.tolist()`) for Firestore storage, reinstantiated back into NumPy arrays during evaluation.

---

### 🚀 Getting Started

#### 1. Hardware Preparation
* Flash `esp32_cam_security.ino` using an FTDI adapter with `GPIO 0` grounded.
* Ensure your 5V buck converter is powered by your 12V battery/UPS supply.

#### 2. Cloud Function Deployment
Ensure Firebase CLI is installed and your environment is authenticated:
```bash
firebase deploy --only functions
