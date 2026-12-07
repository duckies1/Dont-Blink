# blink_detector.py
import cv2
import numpy as np
import dlib
import threading
import time

class BlinkDetector:
    def __init__(self):
        self.blink_detected = False
        self.running = True

        # Load models
        self.faceDetector = dlib.get_frontal_face_detector()
        path = r"E:\Programming\DL\Dont Blink\models\shape_predictor_68_face_landmarks.dat"
        self.landmarkDetector = dlib.shape_predictor(path)

        # Start thread
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def dist(self, p1, p2):
        return np.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

    def _run(self):
        vid = cv2.VideoCapture(0)
        last_blink_time = 0
        cooldown = 1.0  # seconds (so it doesn’t trigger multiple times per blink)

        while self.running:
            ret, frame = vid.read()
            if not ret:
                continue

            faceRects = self.faceDetector(frame, 1)
            for faceRect in faceRects:
                landmarks = self.landmarkDetector(frame, faceRect)

                # Eye landmarks
                pl1 = (landmarks.part(37).x, landmarks.part(37).y)
                pl2 = (landmarks.part(41).x, landmarks.part(41).y)
                pr1 = (landmarks.part(44).x, landmarks.part(44).y)
                pr2 = (landmarks.part(46).x, landmarks.part(46).y)

                # Blink condition (your tuned threshold)
                if self.dist(pl1, pl2) < 5 or self.dist(pr1, pr2) < 5:
                    if time.time() - last_blink_time > cooldown:
                        self.blink_detected = True
                        last_blink_time = time.time()
                        print("Blink detected!")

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
