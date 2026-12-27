
import cv2
import mediapipe as mp
import time
import os

# Model dosyasının konumu
MODEL_PATH = "hand_landmarker.task"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("hand_landmarker.task dosyasi bulunamadi!")

# MediaPipe Tasks ayarları
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=RunningMode.VIDEO,
    num_hands=2
)

# El noktaları arasındaki bağlantılar
connections = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

# Kamera
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Kamera acilamadi!")
    exit()

print("El algilama sistemi baslatildi.")

try:
    with HandLandmarker.create_from_options(options) as detector:

        while True:
            success, frame = camera.read()

            if not success:
                print("Goruntu alinamadi.")
                break

            frame = cv2.flip(frame, 1)

            # BGR görüntüyü RGB'ye dönüştür
            rgb_frame = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            # MediaPipe görüntüsü oluştur
            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            # Video zaman damgası
            timestamp = int(time.perf_counter() * 1000)

            # El algılama
            result = detector.detect_for_video(
                mp_image, timestamp
            )

            # Algılanan elleri çiz
            if result.hand_landmarks:

                for hand in result.hand_landmarks:

                    points = []

                    for landmark in hand:
                        x = int(landmark.x * frame.shape[1])
                        y = int(landmark.y * frame.shape[0])
                        points.append((x, y))

                    # Parmak bağlantılarını çiz
                    for start, end in connections:
                        cv2.line(
                            frame,
                            points[start],
                            points[end],
                            (0, 255, 0),
                            3
                        )

                    # 21 noktayı göster
                    for point in points:
                        cv2.circle(
                            frame,
                            point,
                            6,
                            (0, 0, 255),
                            -1
                        )

                cv2.putText(
                    frame,
                    "EL ALGILANDI",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

            else:
                cv2.putText(
                    frame,
                    "EL BEKLENIYOR",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2
                )

            cv2.imshow("Sessiz Hasta Yardim Sistemi", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:
    camera.release()
    cv2.destroyAllWindows()
