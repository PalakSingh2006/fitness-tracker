"""Instagram-style UI. Needs fitness_tracker.py and fitness_gui.py beside it."""
import json
import time
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageDraw, ImageTk

from fitness_gui import EXERCISES, App
from fitness_tracker import PlankTimer, mp_pose

BG, CARD, TEXT, MUTED, BLUE = "#000000", "#121212", "#f5f5f5", "#a8a8a8", "#0095f6"
HISTORY = Path(__file__).with_name("history.json")
ICONS = {"Push-ups": "PU", "Sit-ups": "SU", "Pull-ups": "PL", "Plank": "PK"}
COLORS = [(254, 218, 117), (250, 126, 30), (214, 41, 118), (150, 47, 191), (79, 91, 213)]


def story_image(label, active, size=68):
    """A circle with a gradient ring (grey if not selected)."""
    s = size * 4  # draw large, then shrink for smooth edges
    grad = Image.new("RGB", (len(COLORS), 1))
    grad.putdata(COLORS)
    grad = grad.resize((s, s), Image.BILINEAR).rotate(45)
    if not active:
        grad = Image.new("RGB", (s, s), (60, 60, 60))
    img = Image.new("RGB", (s, s), BG)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, s - 1, s - 1), fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse((14, 14, s - 15, s - 15), fill=BG)
    d.ellipse((30, 30, s - 31, s - 31), fill=(38, 38, 38))
    text = Image.new("L", (24, 12), 0)
    ImageDraw.Draw(text).text((6, 0), label, fill=255)
    text = text.resize((192, 96), Image.BICUBIC)
    img.paste((245, 245, 245), ((s - 192) // 2, (s - 96) // 2), text)
    return ImageTk.PhotoImage(img.resize((size, size), Image.LANCZOS))


def label(parent, text="", size=10, color=TEXT, bold=False, bg=BG):
    return tk.Label(parent, text=text, fg=color, bg=bg,
                    font=("Segoe UI", size, "bold" if bold else "normal"))


def button(parent, text, command, bg=BG, fg=TEXT):
    return tk.Button(parent, text=text, command=command, bg=bg, fg=fg, bd=0,
                     activebackground=CARD, activeforeground=TEXT,
                     font=("Segoe UI", 11, "bold"), cursor="hand2", pady=6)


class InstaApp(App):
    def __init__(self, root):
        self.root, self.cap, self.job, self.tracker = root, None, None, None
        self.pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
        root.title("FitGram")
        root.configure(bg=BG)
        root.geometry("430x670")
        root.resizable(False, False)
        label(root, "FitGram", 20, bold=True).pack(anchor="w", padx=14)

        nav = tk.Frame(root, bg=BG)
        nav.pack(side="bottom", fill="x")
        for text, action in (("Home", self.show_home), ("Activity", self.show_activity),
                             ("Reset", self.reset)):
            button(nav, text, action).pack(side="left", expand=True, fill="x")

        self.home = tk.Frame(root, bg=BG)
        self.feed = tk.Frame(root, bg=BG)
        self.choice = tk.StringVar(value="Push-ups")
        stories = tk.Frame(self.home, bg=BG)
        stories.pack(pady=4)
        self.circles = {}
        for name in EXERCISES:
            col = tk.Frame(stories, bg=BG)
            col.pack(side="left", padx=12)
            circle = tk.Label(col, bg=BG, cursor="hand2")
            circle.pack()
            circle.bind("<Button-1>", lambda e, n=name: self.select(n))
            label(col, name, 9).pack()
            self.circles[name] = circle

        card = tk.Frame(self.home, bg=CARD, width=410, height=308)
        card.pack(pady=4)
        card.pack_propagate(False)
        self.video = label(card, "Tap Start workout", 12, MUTED, bg=CARD)
        self.video.pack(expand=True)
        self.score = label(self.home, size=22, bold=True)
        self.score.pack(anchor="w", padx=14)
        self.hint = label(self.home, color=MUTED)
        self.hint.config(wraplength=400, justify="left", height=2)
        self.hint.pack(anchor="w", padx=14)
        self.toggle = button(self.home, "Start workout", self.start_stop, BLUE, "white")
        self.toggle.pack(fill="x", padx=14, pady=4)

        root.protocol("WM_DELETE_WINDOW", self.close)
        self.select("Push-ups")
        self.show_home()

    def select(self, name):
        self.stop()
        self.save()
        self.tracker = None  # already saved
        self.choice.set(name)
        for n, circle in self.circles.items():
            photo = story_image(ICONS[n], n == name)
            circle.config(image=photo)
            circle.image = photo
        self.reset()

    def reset(self):
        self.save()
        super().reset()

    def save(self):
        """Store the current set in the activity feed, if anything was done."""
        t = self.tracker
        if t is None:
            return
        if isinstance(t, PlankTimer):
            result = f"{t.held():.1f}s hold" if t.held() >= 1 else None
        else:
            result = f"{t.count} reps" if t.count else None
        if result:
            entry = [time.strftime("%d %b, %H:%M"), self.choice.get(), result]
            HISTORY.write_text(json.dumps(self.history() + [entry]))

    def history(self):
        try:
            return json.loads(HISTORY.read_text())
        except (OSError, ValueError):
            return []

    def start_stop(self):
        self.stop() if self.cap else self.start()

    def start(self):
        super().start()
        if self.cap:
            self.toggle.config(text="Stop", bg="#363636")

    def stop(self):
        if self.tracker is not None:
            super().stop()
            self.toggle.config(text="Start workout", bg=BLUE)

    def loop(self):
        # App.loop draws at up to 800x500, so shrink frames to fit the card
        original = Image.Image.thumbnail
        Image.Image.thumbnail = lambda img, size, *a: original(img, (410, 308))
        try:
            super().loop()
        finally:
            Image.Image.thumbnail = original

    def show_home(self):
        self.feed.pack_forget()
        self.home.pack(fill="both", expand=True)

    def show_activity(self):
        self.stop()
        self.save()
        super().reset()  # start a fresh set so it isn't saved twice
        self.home.pack_forget()
        for child in self.feed.winfo_children():
            child.destroy()
        label(self.feed, "Activity", 14, bold=True).pack(anchor="w", padx=14, pady=6)
        entries = self.history()[-7:][::-1]
        if not entries:
            label(self.feed, "No workouts yet", color=MUTED).pack(pady=30)
        for when, name, result in entries:
            post = tk.Frame(self.feed, bg=CARD)
            post.pack(fill="x", padx=14, pady=3)
            label(post, f"{name}  ·  {result}", 12, bold=True, bg=CARD).pack(anchor="w", padx=10)
            label(post, when, 9, MUTED, bg=CARD).pack(anchor="w", padx=10, pady=(0, 4))
        self.feed.pack(fill="both", expand=True)

    def close(self):
        self.save()
        super().close()


if __name__ == "__main__":
    root = tk.Tk()
    InstaApp(root)
    root.mainloop()