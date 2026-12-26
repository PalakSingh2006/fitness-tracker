# FitGram: AI Fitness Rep Counter

Real-time exercise tracking with MediaPipe pose estimation. It counts reps and times planks using just a webcam.

**Live demo:** https://scintillating-meringue-35248f.netlify.app

## Features
- Live pose skeleton and rep counting
- Plank hold timer
- Instagram-inspired interface
- Workout activity history
- Web app and Python desktop app

## Exercises
| Exercise | Web | Desktop GUI |
|---|:-:|:-:|
| Push-ups | ✅ | ✅ |
| Sit-ups | ✅ | ✅ |
| Pull-ups | ✅ | ✅ |
| Plank | ✅ | ✅ |
| Squats | ✅ | ❌ |
| Bicep curls | ✅ | ❌ |
| Shoulder press | ✅ | ❌ |
| Jumping jacks | ✅ | ❌ |

## How it works
MediaPipe detects body landmarks in each video frame. Joint angles and positions are then used to recognise each stage of a movement and count a rep.

## Run the web app
Open the live demo, choose an exercise, click **Start workout** and allow camera access.

## Run the desktop app
Requires Python 3.9 to 3.12.

```bash
git clone https://github.com/PalakSingh2006/fitness-tracker.git
cd fitness-tracker
pip install -r requirements.txt
python fitness_insta.py
```
## Accuracy
Tested on the web app by one person, comparing its results with manual measurements.

| Exercise | Real reps | App count | Correct | Recall | Precision |
|---|---|---|---|---|---|
| Push-ups | | | | | |
| Sit-ups | | | | | |
| Pull-ups | | | | | |
| Squats | | | | | |
| Bicep curls | | | | | |
| Shoulder press | | | | | |
| Jumping jacks | | | | | |

| Exercise | Stopwatch time (s) | App time (s) | Difference (s) |
|---|---|---|---|
| Plank | | | |
## Tech stack
Python, OpenCV, MediaPipe, NumPy, Tkinter, Pillow, HTML, CSS, JavaScript

## Limitations
Counting depends on lighting, camera angle and how much of your body is visible. It does not replace advice from a fitness trainer.

## Author
Palak Yadav
