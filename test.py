import cv2
import dlib
from blink_detector import MODEL_PATH, EAR_THRESHOLD, eye_aspect_ratio
# from retinaface import RetinaFace

# faceDetector = dlib.cnn_face_detection_model_v1(r"E:\Programming\DL\Project - Don't Blink\models\mmod_human_face_detector.dat")
faceDetector = dlib.get_frontal_face_detector()
landmarkDetector = dlib.shape_predictor(MODEL_PATH)

vid = cv2.VideoCapture(0)
while True:
    ret, frame = vid.read()
    if not ret:
        break
    faceRects = faceDetector(frame, 1)
    # faceRects = RetinaFace.detect_faces("img1.jpg")j
    for faceRect in faceRects:
        landmarks = landmarkDetector(frame, faceRect)
        ear = eye_aspect_ratio(landmarks)
        cv2.putText(frame, f"EAR: {ear:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        if ear < EAR_THRESHOLD:
            cv2.putText(frame, "Blink Detected", (50, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        for i in range(68):
            x = landmarks.part(i).x
            y = landmarks.part(i).y
            cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
    cv2.imshow("frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

