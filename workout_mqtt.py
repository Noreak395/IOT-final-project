
import cv2
import mediapipe as mp
import math
import time
import paho.mqtt.client as mqtt


# ==========================================
# 1. ESP32-CAM CONFIGURATION
# ==========================================

CAMERA_URL = "http://192.168.1.16:81/stream"


# ==========================================
# 2. MQTT CONFIGURATION
# ==========================================

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "gym/workout/pushups"

mqtt_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="GymLaptopPushupPublisher"
)

mqtt_connected = False

try:
    print("Connecting to MQTT broker...")

    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()

    for _ in range(30):
        if mqtt_client.is_connected():
            mqtt_connected = True
            break
        time.sleep(0.2)

    if mqtt_connected:
        print("MQTT connected!")
    else:
        print("MQTT connection not confirmed.")

except Exception as error:
    print("MQTT error:", error)


def publish_pushup_count(count):

    if mqtt_connected and mqtt_client.is_connected():

        try:
            mqtt_client.publish(
                MQTT_TOPIC,
                str(count),
                qos=0
            )

            print("MQTT Push-up Count Sent:", count)

        except Exception as error:
            print("MQTT publishing error:", error)


# ==========================================
# 3. MEDIAPIPE CONFIGURATION
# ==========================================

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=2,
    smooth_landmarks=True,
    enable_segmentation=True,
    min_detection_confidence=0.75,
    min_tracking_confidence=0.75
)


# ==========================================
# 4. PUSH-UP VARIABLES
# ==========================================

pushup_count = 0
pushup_state = "UP"

PUSHUP_DOWN_ANGLE = 95
PUSHUP_UP_ANGLE = 150

VISIBILITY_THRESHOLD = 0.75


# ==========================================
# 5. HELPER FUNCTIONS
# ==========================================

def get_coordinates(landmarks, point):

    landmark = landmarks[point]

    return (landmark.x, landmark.y)


def is_visible(landmarks, points):

    return all(
        landmarks[point].visibility > VISIBILITY_THRESHOLD
        for point in points
    )


def calculate_angle(a, b, c):

    angle = math.degrees(
        math.atan2(c[1] - b[1], c[0] - b[0]) -
        math.atan2(a[1] - b[1], a[0] - b[0])
    )

    angle = abs(angle)

    if angle > 180:
        angle = 360 - angle

    return angle


# ==========================================
# 6. PUSH-UP DETECTION
# ==========================================

def detect_pushup(landmarks):

    global pushup_count, pushup_state

    required_points = [
        mp_pose.PoseLandmark.LEFT_SHOULDER,
        mp_pose.PoseLandmark.LEFT_ELBOW,
        mp_pose.PoseLandmark.LEFT_WRIST,
        mp_pose.PoseLandmark.RIGHT_SHOULDER,
        mp_pose.PoseLandmark.RIGHT_ELBOW,
        mp_pose.PoseLandmark.RIGHT_WRIST
    ]

    if not is_visible(landmarks, required_points):
        return None

    left_shoulder = get_coordinates(
        landmarks, mp_pose.PoseLandmark.LEFT_SHOULDER
    )

    left_elbow = get_coordinates(
        landmarks, mp_pose.PoseLandmark.LEFT_ELBOW
    )

    left_wrist = get_coordinates(
        landmarks, mp_pose.PoseLandmark.LEFT_WRIST
    )

    right_shoulder = get_coordinates(
        landmarks, mp_pose.PoseLandmark.RIGHT_SHOULDER
    )

    right_elbow = get_coordinates(
        landmarks, mp_pose.PoseLandmark.RIGHT_ELBOW
    )

    right_wrist = get_coordinates(
        landmarks, mp_pose.PoseLandmark.RIGHT_WRIST
    )

    left_angle = calculate_angle(
        left_shoulder, left_elbow, left_wrist
    )

    right_angle = calculate_angle(
        right_shoulder, right_elbow, right_wrist
    )

    average_angle = (left_angle + right_angle) / 2

    if average_angle < PUSHUP_DOWN_ANGLE:

        if pushup_state == "UP":
            pushup_state = "DOWN"
            print("Push-up DOWN")

    elif average_angle > PUSHUP_UP_ANGLE:

        if pushup_state == "DOWN":

            pushup_count += 1
            pushup_state = "UP"

            print("Push-up Count:", pushup_count)

            publish_pushup_count(pushup_count)

    return average_angle


# ==========================================
# 7. CONNECT TO ESP32-CAM
# ==========================================

print("Connecting to ESP32-CAM...")

cap = cv2.VideoCapture(CAMERA_URL)

if not cap.isOpened():

    print("ERROR: Could not connect to ESP32-CAM.")

    pose.close()
    mqtt_client.loop_stop()
    mqtt_client.disconnect()

    raise SystemExit

print("ESP32-CAM connected!")
print("PUSH-UP WORKOUT STARTED!")

# Send initial count
publish_pushup_count(0)


# ==========================================
# 8. MAIN LOOP
# ==========================================

try:

    while True:

        success, frame = cap.read()

        if not success:
            print("Camera frame unavailable.")
            break

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = pose.process(rgb_frame)

        body_detected = False
        angle = None

        if results.pose_landmarks:

            landmarks = results.pose_landmarks.landmark

            body_points = [
                mp_pose.PoseLandmark.LEFT_SHOULDER,
                mp_pose.PoseLandmark.RIGHT_SHOULDER,
                mp_pose.PoseLandmark.LEFT_HIP,
                mp_pose.PoseLandmark.RIGHT_HIP
            ]

            body_detected = is_visible(
                landmarks,
                body_points
            )

            if body_detected:

                mp_drawing.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS
                )

                angle = detect_pushup(landmarks)

        # ==================================
        # DISPLAY DASHBOARD
        # ==================================

        cv2.rectangle(
            frame,
            (0, 0),
            (frame.shape[1], 145),
            (30, 30, 30),
            -1
        )

        cv2.putText(
            frame,
            "IOT WORKOUT ASSISTANT",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.85,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "Mode: PUSH-UP",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "Push-ups: {}".format(pushup_count),
            (20, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.85,
            (0, 255, 0),
            2
        )

        status = (
            "PERSON DETECTED"
            if body_detected
            else "NO RELIABLE POSE"
        )

        cv2.putText(
            frame,
            status,
            (20, 180),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0) if body_detected else (0, 0, 255),
            2
        )

        if angle is not None:

            cv2.putText(
                frame,
                "Elbow Angle: {}".format(int(angle)),
                (20, 215),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2
            )

        cv2.putText(
            frame,
            "R: Reset | Q: Quit",
            (20, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        cv2.imshow(
            "IoT Workout Assistant - Push-up",
            frame
        )

        # ==================================
        # KEYBOARD CONTROLS
        # ==================================

        key = cv2.waitKey(1) & 0xFF

        if key == ord("r"):

            pushup_count = 0
            pushup_state = "UP"

            print("Push-up Counter Reset")

            publish_pushup_count(0)

        elif key == ord("q"):

            print("Workout Assistant Stopped")
            break

finally:

    cap.release()
    pose.close()
    cv2.destroyAllWindows()

    mqtt_client.loop_stop()
    mqtt_client.disconnect()

    print("Camera and MQTT disconnected.")
