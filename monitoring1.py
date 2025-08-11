# import cv2
# import datetime
# from pymongo import MongoClient
# from bson.binary import Binary
# import time

# # MongoDB setup
# client = MongoClient("mongodb://localhost:27017/")
# db = client["video_database"]
# collection = db["frames"]

# def capture_frame():
#     video_path = "/home/adi/Downloads/buffering.mp4"
#     cap = cv2.VideoCapture(video_path)
#     time.sleep(2)  # Allow camera to warm up
#     ret, frame = cap.read()
#     cap.release()
#     if not ret:
#         print("Failed to capture frame")
#         return None
#     return frame

# def frame_to_binary(frame):
#     success, buffer = cv2.imencode('.jpg', frame)
#     if not success:
#         print("Failed to encode frame")
#         return None
#     return Binary(buffer.tobytes())

# def get_event():
#     # Placeholder: Return a static string or logic-based event
#     return "motion_detected"

# def main():
#     while True:
#         frame = capture_frame()
#         if frame is not None:
#             binary_frame = frame_to_binary(frame)
#             event = get_event()
#             document = {
#                 "timestamp": datetime.datetime.utcnow(),
#                 "event": event,
#                 "frame": binary_frame
#             }
#             result = collection.insert_one(document)
#             print(f"Inserted frame with ID: {result.inserted_id}")
#         else:
#             print("No frame captured.")

#         # Capture every 5 seconds
#         time.sleep(5)

# if __name__ == "__main__":
#     main()


import cv2
import datetime
import numpy as np
from pymongo import MongoClient
from bson.binary import Binary
import time

# MongoDB setup
client = MongoClient("mongodb://localhost:27017/")
db = client["video_database"]
collection = db["frames"]

# Thresholds
BLACK_THRESHOLD = 10  # Pixel intensity threshold to consider black
BUFFERING_SIMILARITY_THRESHOLD = 0.99

previous_frame = None

def capture_frame():
    # cap = cv2.VideoCapture(0)
    video_path = "/home/adi/Downloads/buffering.mp4"
    cap = cv2.VideoCapture(video_path)
    time.sleep(2)  # Allow camera to warm up
    ret, frame = cap.read()
    cap.release()
    return frame if ret else None

def is_black_screen(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mean_intensity = np.mean(gray)
    return mean_intensity < BLACK_THRESHOLD

def is_buffering(current_frame, previous_frame):
    if previous_frame is None:
        return False
    # Flatten and normalize
    current_flat = current_frame.flatten().astype("float")
    previous_flat = previous_frame.flatten().astype("float")
    norm_current = np.linalg.norm(current_flat)
    norm_previous = np.linalg.norm(previous_flat)
    if norm_current == 0 or norm_previous == 0:
        return True
    similarity = np.dot(current_flat, previous_flat) / (norm_current * norm_previous)
    return similarity > BUFFERING_SIMILARITY_THRESHOLD

def frame_to_binary(frame):
    success, buffer = cv2.imencode('.jpg', frame)
    return Binary(buffer.tobytes()) if success else None

def main():
    global previous_frame
    while True:
        frame = capture_frame()
        if frame is None:
            print("Failed to capture frame.")
            continue

        event = "normal"

        if is_black_screen(frame):
            print("🔲 Black screen detected.")
            event = "black_screen"

        elif is_buffering(frame, previous_frame):
            print("🔁 Buffering frame detected.")
            event = "buffering"

        binary_frame = frame_to_binary(frame)
        if binary_frame is None:
            print("Failed to convert frame to binary.")
            continue

        # Store in MongoDB
        document = {
            "timestamp": datetime.datetime.utcnow(),
            "event": event,
            "frame": binary_frame
        }
        collection.insert_one(document)
        print(f"📦 Stored frame with event: {event} at {document['timestamp']}")

        previous_frame = frame.copy()
        time.sleep(5)

if __name__ == "__main__":
    main()

