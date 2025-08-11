# import pymongo
# import base64
# import cv2
# import numpy as np
# from datetime import datetime

# client = pymongo.MongoClient("mongodb://localhost:27017/")
# db = client["tv_monitor"]
# collection = db["events"]
# entry = collection.find_one({"event": "black_screen"})
# if entry and "frame" in entry:
#     img_data = base64.b64decode(entry["frame"])
#     np_img = np.frombuffer(img_data, np.uint8)
#     frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

#     # Display the frame
#     cv2.imshow("Black Screen Frame", frame)
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()
# else:
#     print("No black screen frame found.")


from pymongo import MongoClient
import base64
import numpy as np
import cv2

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["videoDB"]
collection = db["frames"]

# Fetch all stored frames
documents = collection.find()

for i, doc in enumerate(documents):
    print(f"\n--- Frame {i+1} ---")
    print(f"Timestamp: {doc.get('timestamp')}")
    print(f"Event Type: {doc.get('event')}")

    # Decode and show frame
    encoded_frame = doc.get('frame')
    if encoded_frame:
        img_data = base64.b64decode(encoded_frame)
        np_img = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        cv2.imshow("Stored Frame", frame)
        if cv2.waitKey(0) & 0xFF == ord('q'):
            break

cv2.destroyAllWindows()
