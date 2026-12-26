"""GUI for the fitness tracker. Keep fitness_tracker.py in the same folder.

    python fitness_gui.py
"""
import tkinter as tk
from tkinter import messagebox

import cv2
import numpy as np
from PIL import Image, ImageTk

from fitness_tracker import (PlankTimer, SitupCounter, calculate_angle,
                             get_points, mp_drawing, mp_pose)

# name: (joints needed, how to set up)
EXERCISES = {
    "Push-ups": (("SHOULDER", "ELBOW", "WRIST", "ANKLE"), "Side-on, whole body visible"),
    "Sit-ups": (("SHOULDER", "HIP", "KNEE"), "Side-on, start lying down"),
    "Pull-ups": (("SHOULDER", "ELBOW", "WRIST"), "Face the camera, start hanging"),
    "Plank": (("SHOULDER", "HIP", "ANKLE"), "Side-on, whole body visible"),
}


class ArmCounter:
    """Push-ups and pull-ups, based on the elbow angle."""

    def __init__(self, pullup):
        self.pullup = pullup
        self.count = 0
        self.stage = None

    def update(self, points):
        shoulder, elbow, wrist = points[:3]
        angle = calculate_angle(shoulder, elbow, wrist)
        if self.pullup:
            if wrist[1] >= shoulder[1]:  # hands not overhead
                self.stage = None
            elif angle > 150:
                self.stage = "hang"
            elif angle < 80 and self.stage == "hang":
                self.stage = "top"
                self.count += 1
        else:
            ankle = points[3]
            dx, dy = abs(ankle[0] - shoulder[0]), abs(ankle[1] - shoulder[1])
            if np.degrees(np.arctan2(dy, dx)) > 45:  # standing, not a push-up
                self.stage = None
            elif angle > 150:
                if self.stage == "down":
                    self.count += 1
                self.stage = "up"
            elif angle < 95 and self.stage == "up":
                self.stage = "down"


class App:
    def __init__(self, root):
        self.root = root
        self.cap = None
        self.job = None
        self.pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
        root.title("AI Fitness Tracker")

        self.choice = tk.StringVar(value="Push-ups")
        bar = tk.Frame(root)
        bar.pack(pady=8)
        for name in EXERCISES:
            tk.Radiobutton(bar, text=name, value=name, variable=self.choice, width=10,
                           indicatoron=False, command=self.reset).pack(side="left", padx=3)

        self.score = tk.Label(root, font=("Segoe UI", 28, "bold"))
        self.score.pack()
        self.hint = tk.Label(root, font=("Segoe UI", 12))
        self.hint.pack()
        self.video = tk.Label(root, text="Press Start to open the camera")
        self.video.pack(padx=10, pady=5)

        controls = tk.Frame(root)
        controls.pack(pady=8)
        for text, action in (("Start", self.start), ("Stop", self.stop), ("Reset", self.reset)):
            tk.Button(controls, text=text, width=10, command=action).pack(side="left", padx=5)

        root.protocol("WM_DELETE_WINDOW", self.close)
        self.reset()

    def reset(self):
        name = self.choice.get()
        if name == "Plank":
            self.tracker = PlankTimer()
        elif name == "Sit-ups":
            self.tracker = SitupCounter()
        else:
            self.tracker = ArmCounter(pullup=name == "Pull-ups")
        self.hint.config(text=EXERCISES[name][1])
        self.show_score()

    def show_score(self):
        if isinstance(self.tracker, PlankTimer):
            self.score.config(text=f"Hold: {self.tracker.held():.1f}s")
        else:
            self.score.config(text=f"Reps: {self.tracker.count}")

    def start(self):
        if self.cap:
            return
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.cap.release()
            self.cap = None
            messagebox.showerror("Camera", "Could not open the webcam.")
            return
        self.loop()

    def loop(self):
        ok, frame = self.cap.read()
        if not ok:
            self.stop()
            messagebox.showerror("Camera", "The webcam stopped sending video.")
            return
        frame = cv2.flip(frame, 1)
        dark = frame.mean() < 40
        results = self.pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        points = None
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            points = get_points(results.pose_landmarks.landmark,
                                EXERCISES[self.choice.get()][0], frame.shape)

        if isinstance(self.tracker, PlankTimer):
            self.tracker.update(bool(points) and self.tracker.is_valid(*points))
        elif points:
            if isinstance(self.tracker, SitupCounter):
                self.tracker.update(calculate_angle(*points))
            else:
                self.tracker.update(points)

        if dark:
            status = "Too dark: open the camera shutter or turn on a light"
        elif not points:
            status = "Body not fully visible: move back"
        else:
            status = "Tracking"
        self.hint.config(text=f"{EXERCISES[self.choice.get()][1]}  |  {status}")
        self.show_score()

        image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        image.thumbnail((800, 500))
        photo = ImageTk.PhotoImage(image)
        self.video.config(image=photo, text="")
        self.video.image = photo  # keep a reference
        self.job = self.root.after(10, self.loop)

    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        if self.cap:
            self.cap.release()
            self.cap = None
        if isinstance(self.tracker, PlankTimer):
            self.tracker.update(False)  # pause the timer

    def close(self):
        self.stop()
        self.pose.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()