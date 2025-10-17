import torch
import cv2
from ultralytics import YOLO
from handlePoints import handle_points

# Load trained YOLOv8 model (pose)
# model_name = "finetuned-yolo11n-v3"
# model = YOLO(f"models/{model_name}.pt")
model = YOLO(f"finetuned-yolo11n-v3.pt")

# Force CPU usage
model.to(torch.device("cpu"))

# Open webcam
cap = cv2.VideoCapture(0) 

if not cap.isOpened():
    print("Failed to open webcam.")
    exit()

print("Webcam opened. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to read frame.")
        break

    # Run inference
    results = model.predict(source=frame, show=False, save=False, conf=0.7)
    
    if len(results) > 0:
        result = results[0]
        
        # Take most confident
        result.boxes = result.boxes[0:1]
        result.keypoints = result.keypoints[0:1]
        
        if result.keypoints.data is not None and len(result.keypoints.data) > 0:
            handle_points(result.keypoints.data[0])
        
        # Draw result on the frame
        frame = result.plot()

    # Show the frame
    cv2.imshow("YOLOv11n Arm Pose", frame)

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
