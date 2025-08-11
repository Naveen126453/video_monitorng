# import cv2
# import numpy as np
# from pymongo import MongoClient
# from datetime import datetime
# import base64
# import io

# # Connect to MongoDB
# client = MongoClient("mongodb://localhost:27017/")
# db = client["tv_monitor"]
# collection = db["events"]

# # Open video source
# cap = cv2.VideoCapture(0)  # Use webcam or provide a video file path or rtsp/http stream

# def is_black_frame(frame, threshold=10):
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#     avg_brightness = np.mean(gray)
#     return avg_brightness < threshold

# def frame_to_base64(frame):
#     _, buffer = cv2.imencode('.jpg', frame)
#     return base64.b64encode(buffer).decode('utf-8')

# previous_frame = None
# static_counter = 0
# STATIC_FRAME_LIMIT = 50  # approx 2 seconds if 25fps

# print("Monitoring started. Press 'q' to quit.")

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         print("Error: Could not read frame.")
#         break

#     timestamp = datetime.now()

#     event_type = None

#     # 1. Black Screen Detection
#     if is_black_frame(frame):
#         event_type = "black_screen"

#     # 2. Buffering Detection (no significant pixel change between frames)
#     elif previous_frame is not None:
#         diff = cv2.absdiff(previous_frame, frame)
#         non_zero_count = np.count_nonzero(diff)
#         if non_zero_count < 1000:
#             static_counter += 1
#         else:
#             static_counter = 0

#         if static_counter >= STATIC_FRAME_LIMIT:
#             event_type = "buffering_screen"
#             static_counter = 0  # Reset after storing

#     previous_frame = frame.copy()

#     # Store the event in MongoDB
#     if event_type:
#         frame_data = {
#             "timestamp": timestamp,
#             "event": event_type,
#             "frame": frame_to_base64(frame)
#         }
#         collection.insert_one(frame_data)
#         print(f"{event_type.upper()} detected and stored at {timestamp}")

#     # Display the frame
#     cv2.imshow("Live Monitoring", frame)
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# # Cleanup
# cap.release()
# cv2.destroyAllWindows()
# client.close()

import cv2
import numpy as np
from pymongo import MongoClient
from datetime import datetime
import os

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["tv_monitor"]
collection = db["events"]

# Create directory to store captured frames
FRAME_DIR = "captured_frames"
os.makedirs(FRAME_DIR, exist_ok=True)

# Open video source
cap = cv2.VideoCapture("/home/adi/Downloads/buffering.mp4")  # Use webcam or provide a video file path or stream

def is_black_frame(frame, threshold=10):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    avg_brightness = np.mean(gray)
    return avg_brightness < threshold

previous_frame = None
static_counter = 0
STATIC_FRAME_LIMIT = 50  # ~2 seconds if 25fps

print("Monitoring started. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read frame.")
        break

    timestamp = datetime.now()
    timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S_%f")

    event_type = None

    # 1. Black Screen Detection
    if is_black_frame(frame):
        event_type = "black_screen"

    # 2. Buffering Detection
    elif previous_frame is not None:
        diff = cv2.absdiff(previous_frame, frame)
        non_zero_count = np.count_nonzero(diff)
        if non_zero_count < 1000:
            static_counter += 1
        else:
            static_counter = 0

        if static_counter >= STATIC_FRAME_LIMIT:
            event_type = "buffering_screen"
            static_counter = 0

    previous_frame = frame.copy()

    # Store the event
    if event_type:
        # Save frame as image file
        image_filename = f"{event_type}_{timestamp_str}.jpg"
        image_path = os.path.join(FRAME_DIR, image_filename)
        cv2.imwrite(image_path, frame)

        # Insert into MongoDB
        frame_data = {
            "timestamp": timestamp,
            "event": event_type,
            "image_path": image_path
        }
        collection.insert_one(frame_data)

        print(f"{event_type.upper()} detected and saved to {image_path}")

    # Display the frame
    cv2.imshow("Live Monitoring", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
client.close()
