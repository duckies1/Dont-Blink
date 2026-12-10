# blink_detector.py
import cv2
import numpy as np
import dlib
import threading
import time
from pathlib import Path

MODEL_PATH = str(Path(__file__).resolve().parent / "models" / "shape_predictor_68_face_landmarks.dat")
EAR_THRESHOLD = 0.21  # eyes count as closed below this; raise it if blinks are missed

def eye_aspect_ratio(landmarks):
    """Eye height / eye width, averaged over both eyes. Independent of camera distance."""
    def dist(a, b):
        p, q = landmarks.part(a), landmarks.part(b)
        return np.hypot(p.x - q.x, p.y - q.y)

    left = (dist(37, 41) + dist(38, 40)) / (2 * dist(36, 39))
    right = (dist(43, 47) + dist(44, 46)) / (2 * dist(42, 45))
    return (left + right) / 2

class BlinkDetector:
    def __init__(self):
        self.blink_detected = False
        self.running = True

        # Load models
        self.faceDetector = dlib.get_frontal_face_detector()
        self.landmarkDetector = dlib.shape_predictor(MODEL_PATH)

        # Start thread
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        vid = cv2.VideoCapture(0)
        last_blink_time = 0
        eyes_closed = False
        cooldown = 1.0  # seconds (so it doesn’t trigger multiple times per blink)

        while self.running:
            ret, frame = vid.read()
            if not ret:
                continue

            faceRects = self.faceDetector(frame, 1)
            for faceRect in faceRects:
                landmarks = self.landmarkDetector(frame, faceRect)

                closed = eye_aspect_ratio(landmarks) < EAR_THRESHOLD

                # Trigger only when the eyes go from open to closed
                if closed and not eyes_closed and time.time() - last_blink_time > cooldown:
                    self.blink_detected = True
                    last_blink_time = time.time()
                    print("Blink detected!")
                eyes_closed = closed

            # Optional small delay for CPU efficiency
            time.sleep(0.01)

        vid.release()

    def get_blink(self):
        """Returns True once per blink."""
        if self.blink_detected:
            self.blink_detected = False
            return True
        return False

    def stop(self):
        self.running = False
