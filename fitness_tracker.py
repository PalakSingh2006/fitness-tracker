"""
AI Fitness Rep Counter: situps (rep count) and planks (hold timer).

    python fitness_tracker.py --exercise situp
    python fitness_tracker.py --exercise plank

Place the camera side-on with your whole body visible. 'r' resets, 'q' quits.
"""
import argparse
import time

import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils


def calculate_angle(a, b, c):
    """Angle in degrees (0-180) at point b."""
    ba, bc = np.subtract(a, b), np.subtract(c, b)
    cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8)
    return float(np.degrees(np.arccos(np.clip(cosine, -1.0, 1.0))))


def get_points(landmarks, names, shape, min_visibility=0.5):
    """Pixel points from whichever body side is more visible, or None."""
    h, w = shape[:2]
    sides = [[landmarks[mp_pose.PoseLandmark[f"{side}_{n}"].value] for n in names]
             for side in ("LEFT", "RIGHT")]
    best = max(sides, key=lambda pts: min(p.visibility for p in pts))
    if min(p.visibility for p in best) < min_visibility:
        return None
    return [(p.x * w, p.y * h) for p in best]


class SitupCounter:
    DOWN_ANGLE = 115  # lying back with knees bent; tune for your camera
    UP_ANGLE = 80     # crunched up

    def __init__(self):
        self.count = 0
        self.stage = None  # must be seen lying down before a rep counts

    def update(self, angle):
        if angle > self.DOWN_ANGLE:
            self.stage = "down"
        elif angle < self.UP_ANGLE and self.stage == "down":
            self.stage = "up"
            self.count += 1


class PlankTimer:
    MIN_BODY_ANGLE = 160  # shoulder-hip-ankle, straight body
    MAX_TILT = 35         # degrees from horizontal, so standing doesn't count

    def __init__(self):
        self.total = 0.0
        self.start = None

    def is_valid(self, shoulder, hip, ankle):
        dx, dy = abs(ankle[0] - shoulder[0]), abs(ankle[1] - shoulder[1])
        tilt = np.degrees(np.arctan2(dy, dx))
        return calculate_angle(shoulder, hip, ankle) >= self.MIN_BODY_ANGLE and tilt <= self.MAX_TILT

    def update(self, valid):
        now = time.monotonic()
        if valid and self.start is None:
            self.start = now
        elif not valid and self.start is not None:
            self.total += now - self.start
            self.start = None

    def held(self):
        return self.total + (time.monotonic() - self.start if self.start is not None else 0)


def put(frame, text, row, color=(0, 255, 0)):
    cv2.putText(frame, text, (10, 35 * row), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)


def run(exercise, camera):
    situp = exercise == "situp"
    tracker = SitupCounter() if situp else PlankTimer()
    names = ("SHOULDER", "HIP", "KNEE" if situp else "ANKLE")

    cap = cv2.VideoCapture(camera)
    if not cap.isOpened():
        raise SystemExit("Could not open webcam. Close other camera apps or try --camera 1")

    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            results = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

            points = None
            if results.pose_landmarks:
                mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                points = get_points(results.pose_landmarks.landmark, names, frame.shape)

            if situp:
                if points:
                    tracker.update(calculate_angle(*points))
                put(frame, f"Reps: {tracker.count}", 1)
                put(frame, f"Stage: {tracker.stage or 'lie down to start'}", 2)
            else:
                valid = bool(points) and tracker.is_valid(*points)
                tracker.update(valid)  # also pauses if you leave the frame
                put(frame, f"Hold: {tracker.held():.1f}s", 1)
                put(frame, "Good form!" if valid else "Get into a straight plank", 2)

            if points:
                put(frame, f"Angle: {int(calculate_angle(*points))}", 3, (255, 255, 255))
            else:
                put(frame, "Show your full body, side-on", 3, (0, 0, 255))

            cv2.imshow("Fitness Tracker", frame)
            key = cv2.waitKey(10) & 0xFF
            if key == ord("q"):
                break
            if key == ord("r"):
                tracker = SitupCounter() if situp else PlankTimer()

    cap.release()
    cv2.destroyAllWindows()
    print(f"Total reps: {tracker.count}" if situp else f"Total hold: {tracker.held():.1f}s")


def main():
    parser = argparse.ArgumentParser(description="AI Fitness Rep Counter")
    parser.add_argument("--exercise", choices=["situp", "plank"], default="situp")
    parser.add_argument("--camera", type=int, default=0)
    args = parser.parse_args()
    run(args.exercise, args.camera)


if __name__ == "__main__":
    main()