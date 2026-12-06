
import cv2

CAMERA_URL = "http://10.20.85.126:81/stream"

print("Connecting to ESP32-CAM...")

cap = cv2.VideoCapture(CAMERA_URL)

if not cap.isOpened():
    print("Camera connection failed!")
    exit()

print("Camera connected!")

while True:

    success, frame = cap.read()

    if not success:
        print("Cannot receive camera frame")
        break

    cv2.imshow("ESP32-CAM Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
