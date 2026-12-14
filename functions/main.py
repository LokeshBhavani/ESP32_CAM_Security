import io
import os
import requests
import numpy as np
from PIL import Image
import face_recognition
import firebase_functions as ff
import firebase_admin
from firebase_admin import credentials, firestore, storage

# Initialize Firebase Admin SDK
firebase_admin.initialize_app()
db = firestore.client()

# Telegram Configuration (Replace with your actual Bot Token and Chat ID)
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

def send_telegram_alert(message, image_bytes=None):
    """Dispatches real-time security notification to Telegram with optional image snapshot"""
    try:
        if image_bytes:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
            files = {"photo": ("alert.jpg", image_bytes, "image/jpeg")}
            data = {"chat_id": TELEGRAM_CHAT_ID, "caption": message}
            response = requests.post(url, data=data, files=files, timeout=15)
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            data = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
            response = requests.post(url, data=data, timeout=15)
        return response.status_code == 200
    except Exception as e:
        print(f"Telegram Alert Error: {e}")
        return False

@ff.storage_fn.on_object_finalized(
    bucket="esp32cam-aa7be.appspot.com",
    memory=ff.options.MemoryOption.GB_2,
    timeout_sec=540
)
def recognize_face_on_upload(event: ff.storage_fn.CloudEvent[ff.storage_fn.ObjectInBucketInfo]) -> None:
    """Triggered on image upload to /captures/ — runs face recognition & dispatches Telegram alerts"""
    file_path = event.data.name
    
    # Only process files inside captures/ directory
    if not file_path.startswith("captures/"):
        return

    bucket = storage.bucket(event.data.bucket)
    blob = bucket.blob(file_path)
    
    # Generate temporary download URL for Telegram
    blob.make_public()
    image_url = blob.public_url

    try:
        # Download image directly into memory
        img_data = blob.download_as_bytes()
        img = Image.open(io.BytesIO(img_data)).convert("RGB")
        img_np = np.array(img)

        # Detect face locations and generate 128-D encodings
        face_locations = face_recognition.face_locations(img_np)
        if not face_locations:
            # Case 1: No Face Detected
            db.collection("unknown_faces").add({
                "timestamp": firestore.SERVER_TIMESTAMP,
                "imageUrl": image_url,
                "reason": "no_face_detected"
            })
            send_telegram_alert("🟦 [BOARDROOM ALERT]: Motion detected, but NO FACE identified.", img_data)
            return

        face_encodings = face_recognition.face_encodings(img_np, face_locations)
        unknown_encoding = face_encodings[0]

        # Fetch registered employees from Firestore
        employees_ref = db.collection("employees").stream()
        known_encodings = []
        known_employees = []

        for emp in employees_ref:
            data = emp.to_dict()
            if "face_encoding" in data:
                known_encodings.append(np.array(data["face_encoding"]))
                known_employees.append(data)

        if not known_encodings:
            # No registered personnel in database yet
            db.collection("unknown_faces").add({
                "timestamp": firestore.SERVER_TIMESTAMP,
                "imageUrl": image_url,
                "reason": "empty_database"
            })
            send_telegram_alert("🚨 [BOARDROOM ALERT]: Unregistered face detected. Database is empty!", img_data)
            return

        # Compare face against authorized personnel (tolerance=0.5)
        matches = face_recognition.compare_faces(known_encodings, unknown_encoding, tolerance=0.5)
        face_distances = face_recognition.face_distance(known_encodings, unknown_encoding)

        if True in matches:
            # Case 2: Match Found — Authorized Access
            best_match_idx = np.argmin(face_distances)
            matched_emp = known_employees[best_match_idx]
            confidence = float(1.0 - face_distances[best_match_idx])

            db.collection("access_logs").add({
                "employeeName": matched_emp["name"],
                "employeeId": matched_emp["employeeId"],
                "timestamp": firestore.SERVER_TIMESTAMP,
                "imageUrl": image_url,
                "confidence": confidence
            })
            send_telegram_alert(
                f"✅ [ACCESS GRANTED]: {matched_emp['name']} (ID: {matched_emp['employeeId']}) entered boardroom.\nMatch Confidence: {confidence*100:.1f}%",
                img_data
            )
        else:
            # Case 3: No Match Found — Unauthorized Entry
            db.collection("unknown_faces").add({
                "timestamp": firestore.SERVER_TIMESTAMP,
                "imageUrl": image_url,
                "reason": "unauthorized"
            })
            send_telegram_alert("🚨 [SECURITY BREACH]: UNAUTHORIZED PERSON detected at boardroom entry!", img_data)

    except Exception as e:
        print(f"Face Recognition Pipeline Error: {e}")

@ff.https_fn.on_request()
def add_employee(req: ff.https_fn.Request) -> ff.https_fn.Response:
    """HTTP endpoint to register new authorized employees with a face image"""
    if req.method != "POST":
        return ff.https_fn.Response("Only POST accepted", status=405)

    req_data = req.get_json(silent=True)
    if not req_data or "name" not in req_data or "employeeId" not in req_data or "imageUrl" not in req_data:
        return ff.https_fn.Response("Missing required parameters (name, employeeId, imageUrl)", status=400)

    try:
        # Download employee registration image
        response = requests.get(req_data["imageUrl"], timeout=15)
        if response.status_code != 200:
            return ff.https_fn.Response("Could not download image from provided URL", status=400)

        img = Image.open(io.BytesIO(response.content)).convert("RGB")
        img_np = np.array(img)
        encodings = face_recognition.face_encodings(img_np)

        if not encodings:
            return ff.https_fn.Response("No face detected in registration image", status=400)

        # Save employee and face encoding list to Firestore
        db.collection("employees").document(req_data["employeeId"]).set({
            "name": req_data["name"],
            "employeeId": req_data["employeeId"],
            "face_encoding": encodings[0].tolist(),
            "imageUrl": req_data["imageUrl"],
            "addedAt": firestore.SERVER_TIMESTAMP
        })

        return ff.https_fn.Response("Employee registered successfully!", status=200)
    except Exception as e:
        return ff.https_fn.Response(f"Registration Error: {str(e)}", status=500)
