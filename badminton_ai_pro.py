import openai
import cv2
import numpy as np
import time
import json
import threading
import tkinter as tk
from openai import OpenAI
from elevenlabs.client import ElevenLabs
from elevenlabs import play

# ===== LOAD CONFIG =====
with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

THRESHOLD_MOTION = config["motion_threshold"]
COOLDOWN = config["cooldown"]
CAMERA_INDEX = config["camera_index"]

OPENAI_API_KEY = config["openai_key"]
ELEVEN_API_KEY = config["eleven_key"]

client = OpenAI(api_key=OPENAI_API_KEY)
tts = ElevenLabs(api_key=ELEVEN_API_KEY)

running = False
last_event_time = 0

# ===== AI =====
def generate_comment(event):
    prompt = f"BLV cầu lông chuyên nghiệp, bình luận ngắn: {event}"
    
    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0.8
    )
    return res.choices[0].message.content.strip()

def speak(text):
    try:
        audio = tts.generate(text=text, voice="Adam")
        play(audio)
    except:
        print("TTS error")

# ===== VIDEO DETECT =====
def detect_video():
    global running, last_event_time

    cap = cv2.VideoCapture(CAMERA_INDEX)

    ret, prev_frame = cap.read()
    prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)

    while running:
        ret, frame = cap.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # tính difference giữa frame
        diff = cv2.absdiff(prev_gray, gray)
        motion = np.sum(diff)

        prev_gray = gray

        now = time.time()

        # detect smash (motion lớn đột biến)
        if motion > THRESHOLD_MOTION and now - last_event_time > COOLDOWN:
            last_event_time = now

            print("SMASH DETECTED (VIDEO)")
            text = generate_comment("cú smash cực mạnh")
            print("AI:", text)

            time.sleep(1.2)
            speak(text)

# ===== UI =====
def start():
    global running
    if not running:
        running = True
        threading.Thread(target=detect_video, daemon=True).start()

def stop():
    global running
    running = False

root = tk.Tk()
root.title("Badminton AI PRO MAX")

tk.Label(root, text="AI Bình luận cầu lông (VIDEO)", font=("Arial", 14)).pack(pady=10)
tk.Button(root, text="START", command=start, width=20, height=2).pack(pady=5)
tk.Button(root, text="STOP", command=stop, width=20, height=2).pack(pady=5)

root.mainloop()