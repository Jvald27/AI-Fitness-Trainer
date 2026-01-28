# AI Fitness Trainer 🏋️‍♂️🦾

An AI-powered personal trainer that uses Computer Vision to track your workout form and count reps in real-time. Built with Python, MediaPipe, and OpenCV.

## 🌟 Features
- **Dual Exercise Detection**: Choose between Bicep Curls and Squats via a custom GUI.
- **Voice Feedback**: Integrated with J.A.R.V.I.S. (Text-to-Speech) to count reps and provide form warnings.
- **Form Correction**: Real-time trigonometric analysis of back alignment during squats.
- **Alternating Arm Tracking**: Capable of tracking independent reps for both left and right arms simultaneously.

## 📸 How it Works
The system uses the **MediaPipe Pose** model to identify 33 body landmarks.


By calculating the angles between specific joints (e.g., Shoulder-Elbow-Wrist for curls), the AI determines the phase of the movement (Up/Down) and increments the rep count.

## 🛠️ Installation & Setup
1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/AI_Trainer.git](https://github.com/your-username/AI_Trainer.git)
   cd AI_Trainer