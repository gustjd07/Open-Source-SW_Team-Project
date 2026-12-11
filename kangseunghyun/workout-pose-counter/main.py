import argparse
import os
import urllib.request
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from pose_core import calculate_angle, ExerciseCounter, draw_hud

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
MODEL_PATH = "pose_landmarker_lite.task"

POSE_CONNECTIONS = [
    (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24), (23, 25), (24, 26),
    (25, 27), (26, 28)
]


def ensure_model():
    if not os.path.exists(MODEL_PATH):
        print("Downloading pose_landmarker_lite.task...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)


def parse_args():
    parser = argparse.ArgumentParser(description="OpenCV + MediaPipe Workout Pose Counter")
    parser.add_argument("--source", type=str, default="0")
    parser.add_argument("--exercise", type=str, default="pushup", choices=["pushup", "squat"])
    return parser.parse_args()


def main():
    args = parse_args()
    ensure_model()

    source = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video source: {args.source}")

    base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
    options = vision.PoseLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        min_pose_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    counter = ExerciseCounter(exercise_type=args.exercise)
    timestamp_ms = 0

    with vision.PoseLandmarker.create_from_options(options) as landmarker:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            h, w, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            timestamp_ms += 33
            results = landmarker.detect_for_video(mp_image, timestamp_ms)

            primary_angle = 0.0
            joint_pixel = None

            if results.pose_landmarks and len(results.pose_landmarks) > 0:
                lm = results.pose_landmarks[0]

                if args.exercise == "pushup":
                    shoulder = [lm[11].x, lm[11].y]
                    elbow = [lm[13].x, lm[13].y]
                    wrist = [lm[15].x, lm[15].y]
                    hip = [lm[23].x, lm[23].y]
                    ankle = [lm[27].x, lm[27].y]

                    primary_angle = calculate_angle(shoulder, elbow, wrist)
                    posture_angle = calculate_angle(shoulder, hip, ankle)
                    joint_pixel = (int(elbow[0] * w), int(elbow[1] * h))
                    state = counter.update(primary_angle, posture_angle)
                else:
                    hip = [lm[23].x, lm[23].y]
                    knee = [lm[25].x, lm[25].y]
                    ankle = [lm[27].x, lm[27].y]

                    primary_angle = calculate_angle(hip, knee, ankle)
                    joint_pixel = (int(knee[0] * w), int(knee[1] * h))
                    state = counter.update(primary_angle)

                for start_idx, end_idx in POSE_CONNECTIONS:
                    p1 = (int(lm[start_idx].x * w), int(lm[start_idx].y * h))
                    p2 = (int(lm[end_idx].x * w), int(lm[end_idx].y * h))
                    cv2.line(frame, p1, p2, (0, 255, 255), 2)
                for idx in {i for pair in POSE_CONNECTIONS for i in pair}:
                    cx, cy = int(lm[idx].x * w), int(lm[idx].y * h)
                    cv2.circle(frame, (cx, cy), 4, (0, 128, 255), -1)
            else:
                state = counter._state()
                state["feedback"] = "NO BODY DETECTED"

            frame = draw_hud(frame, state, primary_angle, joint_pixel)
            cv2.imshow("Workout Pose Counter", frame)

            key = cv2.waitKey(10) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("r"):
                counter.reset()

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
