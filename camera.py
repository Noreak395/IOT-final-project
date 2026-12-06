
import cv2
import mediapipe as mp
import math

# ==========================================
# 1. ESP32-CAM CONFIGURATION
# ==========================================

CAMERA_URL = "http://10.20.85.126:81/stream"

# ==========================================
# 2. MEDIAPIPE CONFIGURATION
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
# 3. WORKOUT VARIABLES
# ==========================================

jumping_jack_count = 0
pushup_count = 0

jump_state = "CLOSED"
pushup_state = "UP"

workout_mode = "JUMPING JACK"

# Detection thresholds
LEG_OPEN_RATIO = 1.5
PUSHUP_DOWN_ANGLE = 95
PUSHUP_UP_ANGLE = 150

VISIBILITY_THRESHOLD = 0.75

# ==========================================
# 4. HELPER FUNCTIONS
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
# 5. JUMPING JACK DETECTION
# ==========================================

def detect_jumping_jack(landmarks):
    global jumping_jack_count, jump_state

    required_points = [
        mp_pose.PoseLandmark.LEFT_SHOULDER,
        mp_pose.PoseLandmark.RIGHT_SHOULDER,
        mp_pose.PoseLandmark.LEFT_WRIST,
        mp_pose.PoseLandmark.RIGHT_WRIST,
        mp_pose.PoseLandmark.LEFT_ANKLE,
        mp_pose.PoseLandmark.RIGHT_ANKLE
    ]

    if not is_visible(landmarks, required_points):
        return

    left_shoulder = get_coordinates(
        landmarks, mp_pose.PoseLandmark.LEFT_SHOULDER
    )
    right_shoulder = get_coordinates(
        landmarks, mp_pose.PoseLandmark.RIGHT_SHOULDER
    )

    left_wrist = get_coordinates(
        landmarks, mp_pose.PoseLandmark.LEFT_WRIST
    )
    right_wrist = get_coordinates(
        landmarks, mp_pose.PoseLandmark.RIGHT_WRIST
    )

    left_ankle = get_coordinates(
        landmarks, mp_pose.PoseLandmark.LEFT_ANKLE
    )
    right_ankle = get_coordinates(
        landmarks, mp_pose.PoseLandmark.RIGHT_ANKLE
    )

    shoulder_width = abs(
        left_shoulder[0] - right_shoulder[0]
    )

    if shoulder_width < 0.01:
        return

    ankle_distance = abs(
        left_ankle[0] - right_ankle[0]
    )

    arms_open = (
        left_wrist[1] < left_shoulder[1] and
        right_wrist[1] < right_shoulder[1]
    )

    legs_open = (
        ankle_distance / shoulder_width > LEG_OPEN_RATIO
    )

    if arms_open and legs_open:
        if jump_state == "CLOSED":
            jump_state = "OPEN"
            print("Jumping Jack: OPEN")

    else:
        if jump_state == "OPEN":
            jumping_jack_count += 1
            jump_state = "CLOSED"
            print("Jumping Jack Count:", jumping_jack_count)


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

    elif average_angle > PUSHUP_UP_ANGLE:
        if pushup_state == "DOWN":
            pushup_count += 1
            pushup_state = "UP"
            print("Push-up Count:", pushup_count)

    return average_angle


# ==========================================
# 7. CONNECT TO ESP32-CAM
# ==========================================

print("Connecting to ESP32-CAM...")

cap = cv2.VideoCapture(CAMERA_URL)

if not cap.isOpened():
    print("ERROR: Could not connect to ESP32-CAM.")
    pose.close()
    raise SystemExit

print("ESP32-CAM connected!")
print("IoT Workout Assistant started.")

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
            frame, cv2.COLOR_BGR2RGB
        )

        results = pose.process(rgb_frame)

        # Default status
        body_detected = False

        if results.pose_landmarks:

            landmarks = results.pose_landmarks.landmark

            # Require a plausible set of body landmarks
            body_points = [
                mp_pose.PoseLandmark.LEFT_SHOULDER,
                mp_pose.PoseLandmark.RIGHT_SHOULDER,
                mp_pose.PoseLandmark.LEFT_HIP,
                mp_pose.PoseLandmark.RIGHT_HIP
            ]

            body_detected = is_visible(
                landmarks, body_points
            )

            if body_detected:

                # Draw landmarks only when the core body is visible
                mp_drawing.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS
                )

                if workout_mode == "JUMPING JACK":
                    detect_jumping_jack(landmarks)

                elif workout_mode == "PUSH-UP":
                    angle = detect_pushup(landmarks)

                    if angle is not None:
                        cv2.putText(
                            frame,
                            f"Elbow Angle: {int(angle)}",
                            (20, 165),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 255, 0),
                            2
                        )

        # ==================================
        # DISPLAY DASHBOARD
        # ==================================

        cv2.rectangle(
            frame,
            (0, 0),
            (frame.shape[1], 125),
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
            "Mode: " + workout_mode,
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

        if workout_mode == "JUMPING JACK":
            reps = jumping_jack_count
        else:
            reps = pushup_count

        cv2.putText(
            frame,
            f"Reps: {reps}",
            (20, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        status = "PERSON DETECTED" if body_detected else "NO RELIABLE POSE"

        cv2.putText(
            frame,
            status,
            (20, 155),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0) if body_detected else (0, 0, 255),
            2
        )

        cv2.putText(
            frame,
            "J: Jumping Jack | P: Push-up | R: Reset | Q: Quit",
            (20, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        cv2.imshow("IoT Workout Assistant", frame)

        # ==================================
        # KEYBOARD CONTROLS
        # ==================================

        key = cv2.waitKey(1) & 0xFF

        if key == ord("j"):
            workout_mode = "JUMPING JACK"
            jump_state = "CLOSED"
            print("Jumping Jack Mode Selected")

        elif key == ord("p"):
            workout_mode = "PUSH-UP"
            pushup_state = "UP"
            print("Push-up Mode Selected")

        elif key == ord("r"):
            jumping_jack_count = 0
            pushup_count = 0
            jump_state = "CLOSED"
            pushup_state = "UP"
            print("Counters Reset")

        elif key == ord("q"):
            print("Workout Assistant Stopped")
            break

finally:
    cap.release()
    pose.close()
    cv2.destroyAllWindows()
