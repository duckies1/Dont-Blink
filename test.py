import cv2
import numpy as np
import dlib
# from retinaface import RetinaFace

# faceDetector = dlib.cnn_face_detection_model_v1(r"E:\Programming\DL\Project - Don't Blink\models\mmod_human_face_detector.dat")
faceDetector = dlib.get_frontal_face_detector()
landmarkDetector = dlib.shape_predictor(r"E:\Programming\DL\Project - Don't Blink\models\shape_predictor_68_face_landmarks.dat")

def dist(p1, p2):
    return np.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

vid = cv2.VideoCapture(0)
while True:
    ret, frame = vid.read()
    if not ret:
        break
    faceRects = faceDetector(frame, 1)
    # faceRects = RetinaFace.detect_faces("img1.jpg")j
    for faceRect in faceRects:
        landmarks = landmarkDetector(frame, faceRect)
        pl1 = (landmarks.part(37).x, landmarks.part(37).y)
        pl2 = (landmarks.part(41).x, landmarks.part(41).y)
        pl3 = (landmarks.part(38).x, landmarks.part(38).y)
        pl4 = (landmarks.part(40).x, landmarks.part(40).y)
        pr1 = (landmarks.part(44).x, landmarks.part(44).y)
        pr2 = (landmarks.part(46).x, landmarks.part(46).y)
        pr3 = (landmarks.part(43).x, landmarks.part(43).y)
        pr4 = (landmarks.part(47).x, landmarks.part(47).y)

        aspectl1 = (landmarks.part(36).x, landmarks.part(36).y); aspectl2 = (landmarks.part(39).x, landmarks.part(39).y)
        aspectr1 = (landmarks.part(42).x, landmarks.part(42).y); aspectr2 = (landmarks.part(45).x, landmarks.part(45).y)

        aspectl = int(dist(aspectl1, aspectl2)) ** 2
        aspectr = int(dist(aspectr1, aspectr2)) ** 2

        markl = int(dist((pl1), (pl2)) * dist((pl3), (pl4)))
        markr = int(dist((pr1), (pr2)) * dist((pr3), (pr4)))

        cv2.putText(frame, f"L: {markl} R: {markr} \n Aspectl: {aspectl} Aspect2: {aspectr}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        if dist((pl1), (pl2)) < 5 or dist((pr1), (pr2)) < 5:
            cv2.putText(frame, "Blink Detected", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        for i in range(68):
            x = landmarks.part(i).x
            y = landmarks.part(i).y
            cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
    cv2.imshow("frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

