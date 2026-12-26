# AI Fitness Rep Counter

Real-time exercise tracking using pose estimation — counts situps and times
plank holds using nothing but your webcam.

## How it works

1. **Pose estimation** — MediaPipe's Pose model detects 33 body keypoints
   per frame (shoulders, hips, knees, ankles, etc.) from the webcam feed.
2. **Angle geometry** — For each exercise, the app computes the angle formed
   by three key joints (e.g., shoulder-hip-knee for situps) using vector math.
3. **State machine** — A simple "up/down" or "in-position/out-of-position"
   state machine tracks transitions to count reps or accumulate hold time.
4. **Live feedback** — Overlays rep count / hold time and form feedback
   directly on the video feed.

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
# Situp rep counter
python fitness_tracker.py --exercise situp

# Plank hold timer
python fitness_tracker.py --exercise plank
```

Press `q` to quit. Needs a webcam.

## Extending this project (good next steps for your resume story)

- **Add more exercises**: pushups (elbow angle), squats (knee angle),
  pilates poses — same pattern, different joint triplet + thresholds.
- **Add an ML classifier**: instead of hand-tuned angle thresholds, collect
  labeled keypoint sequences and train a small model (Random Forest or a
  1D CNN/LSTM over keypoint sequences) to classify exercise type and rep
  phase automatically. This turns it from "geometry project" into a proper
  ML project with a trained model.
- **Mobile deployment**: convert to TensorFlow Lite / MediaPipe Tasks API
  for an on-device mobile version.
- **Form correction detail**: track more joint angles simultaneously (e.g.,
  neck alignment, knee angle) to give more specific corrective feedback.

## Tech stack

- **MediaPipe Pose** — real-time pose landmark detection
- **OpenCV** — video capture and rendering
- **NumPy** — angle/vector math

## Resume bullet

> Built a real-time exercise tracker using MediaPipe pose estimation and
> joint-angle geometry to count reps and hold-times for situps and planks,
> with live form-correction feedback (Python, OpenCV, NumPy)
