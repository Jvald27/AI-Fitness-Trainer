import cv2
import mediapipe as mp
import numpy as np
import pyttsx3
import threading
import time
import tkinter as tk
from tkinter import font as tkfont


# --- 1. VOICE ENGINE ---
class JarvisVoice:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 180)
        self.last_spoken_time = 0

    def speak(self, text):
        current_time = time.time()
        if current_time - self.last_spoken_time > 0.7:
            def run():
                local_engine = pyttsx3.init()
                local_engine.say(text)
                local_engine.runAndWait()

            threading.Thread(target=run, daemon=True).start()
            self.last_spoken_time = current_time


jarvis = JarvisVoice()


# --- 2. MATH BRAIN ---
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180.0 else angle


# --- 3. THE AI TRAINER ENGINE ---
def run_ai_trainer(selected_mode):
    mp_drawing = mp.solutions.drawing_utils
    mp_pose = mp.solutions.pose

    counter = 0
    l_stage = "down"
    r_stage = "down"
    form_feedback = "Good"

    cap = cv2.VideoCapture(0)

    with mp_pose.Pose(min_detection_confidence=0.7, min_tracking_confidence=0.7) as pose:
        jarvis.speak(f"{selected_mode} mode activated. Ready when you are.")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break

            image = cv2.flip(frame, 1)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            try:
                landmarks = results.pose_landmarks.landmark
                form_feedback = "Good"

                if selected_mode == "CURLS":
                    # Left Arm (11, 13, 15)
                    l_sh = [landmarks[11].x, landmarks[11].y]
                    l_el = [landmarks[13].x, landmarks[13].y]
                    l_wr = [landmarks[15].x, landmarks[15].y]

                    # Right Arm (12, 14, 16)
                    r_sh = [landmarks[12].x, landmarks[12].y]
                    r_el = [landmarks[14].x, landmarks[14].y]
                    r_wr = [landmarks[16].x, landmarks[16].y]

                    l_angle = calculate_angle(l_sh, l_el, l_wr)
                    r_angle = calculate_angle(r_sh, r_el, r_wr)

                    # Alternating Logic
                    if l_angle > 150: l_stage = "down"
                    if l_angle < 40 and l_stage == "down":
                        l_stage = "up";
                        counter += 1;
                        jarvis.speak(str(counter))

                    if r_angle > 150: r_stage = "down"
                    if r_angle < 40 and r_stage == "down":
                        r_stage = "up";
                        counter += 1;
                        jarvis.speak(str(counter))

                elif selected_mode == "SQUATS":
                    # Hip, Knee, Ankle (23, 25, 27)
                    hip = [landmarks[23].x, landmarks[23].y]
                    knee = [landmarks[25].x, landmarks[25].y]
                    ank = [landmarks[27].x, landmarks[27].y]
                    sh = [landmarks[11].x, landmarks[11].y]

                    sq_angle = calculate_angle(hip, knee, ank)
                    bk_angle = calculate_angle(sh, hip, knee)

                    if sq_angle < 140:
                        if bk_angle < 50:
                            form_feedback = "KEEP BACK STRAIGHT!"
                            jarvis.speak("Watch your back")

                    if sq_angle > 155: l_stage = "down"  # Using l_stage as generic squat stage
                    if sq_angle < 100 and l_stage == "down":
                        l_stage = "up";
                        counter += 1;
                        jarvis.speak(f"Squat {counter}")

            except:
                pass

            # --- UI RENDERING ---
            cv2.rectangle(image, (0, 0), (350, 150), (0, 0, 0), -1)
            cv2.putText(image, f'MODE: {selected_mode}', (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.putText(image, f'COUNT: {counter}', (10, 85), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
            cv2.putText(image, f'FORM: {form_feedback}', (10, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (0, 0, 255) if form_feedback != "Good" else (0, 255, 0), 2)

            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            cv2.imshow('Jose AI Trainer', image)

            if cv2.waitKey(10) & 0xFF == ord('q'):
                jarvis.speak(f"Session ended. Total {selected_mode.lower()}: {counter}")
                break

    cap.release()
    cv2.destroyAllWindows()


# --- 4. GUI LAUNCHER ---
def start_app(mode):
    root.withdraw()  # Hide the menu
    run_ai_trainer(mode)
    root.deiconify()  # Show menu again when camera closes


root = tk.Tk()
root.title("Jose AI Trainer Launcher")
root.geometry("400x400")
root.configure(bg='#1e1e1e')

title_font = tkfont.Font(family="Verdana", size=16, weight="bold")
btn_font = tkfont.Font(family="Verdana", size=12, weight="bold")

tk.Label(root, text="AI FITNESS TRAINER", bg='#1e1e1e', fg='cyan', font=title_font).pack(pady=30)

tk.Button(root, text="START BICEP CURLS", command=lambda: start_app("CURLS"),
          width=25, height=2, bg='#28a745', fg='white', font=btn_font).pack(pady=15)

tk.Button(root, text="START SQUATS", command=lambda: start_app("SQUATS"),
          width=25, height=2, bg='#6f42c1', fg='white', font=btn_font).pack(pady=15)

tk.Label(root, text="Press 'q' in the camera window to quit", bg='#1e1e1e', fg='gray', font=("Verdana", 9)).pack(
    side="bottom", pady=20)

root.mainloop()