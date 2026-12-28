
import cv2
import mediapipe as mp
import time
import math

from pathlib import Path
from call_manager import create_help_call
from video_manager import VideoManager


MODEL_PATH = "hand_landmarker.task"

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode


options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=MODEL_PATH
    ),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)


# Kamera ve video kayit sistemi
camera = cv2.VideoCapture(0)
video_manager = VideoManager()


# Yardim cagrisi ayarlari
gesture_start = None
CALL_DURATION = 2
COOLDOWN_DURATION = 10

cooldown = 0
call_created = False
gesture_latched = False
last_call_id = None


def distance(a, b):

    return math.sqrt(
        (a.x - b.x) ** 2 +
        (a.y - b.y) ** 2
    )


def is_help_gesture(hand):

    fingers_open = (
        hand[8].y < hand[6].y and
        hand[12].y < hand[10].y and
        hand[16].y < hand[14].y and
        hand[20].y < hand[18].y
    )

    palm_width = distance(hand[5], hand[17])

    if palm_width == 0:
        return False

    thumb_folded = (
        distance(hand[4], hand[9]) / palm_width < 0.75
    )

    return fingers_open and thumb_folded


print("Sessiz Hasta Yardim Cagri Sistemi baslatildi.")
print("Video kayit modulu aktif.")
print("Cikis yapmak icin Q tusuna basin.")


try:

    if not camera.isOpened():
        raise RuntimeError("Kamera acilamadi.")

    with HandLandmarker.create_from_options(options) as detector:

        while True:

            success, frame = camera.read()

            if not success:
                print("Kameradan goruntu alinamadi.")
                break

            frame = cv2.flip(frame, 1)

            # Goruntuyu video tamponuna gonder
            video_manager.add_frame(frame)

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp = int(
                time.perf_counter() * 1000
            )

            result = detector.detect_for_video(
                mp_image,
                timestamp
            )

            current_time = time.monotonic()
            gesture_detected = False

            if result.hand_landmarks:

                for hand in result.hand_landmarks:

                    points = []

                    for landmark in hand:

                        x = int(
                            landmark.x * frame.shape[1]
                        )

                        y = int(
                            landmark.y * frame.shape[0]
                        )

                        points.append((x, y))

                    for start, end in [
                        (0, 1), (1, 2), (2, 3), (3, 4),
                        (0, 5), (5, 6), (6, 7), (7, 8),
                        (5, 9), (9, 10), (10, 11),
                        (11, 12), (9, 13), (13, 14),
                        (14, 15), (15, 16), (13, 17),
                        (17, 18), (18, 19), (19, 20),
                        (0, 17)
                    ]:

                        cv2.line(
                            frame,
                            points[start],
                            points[end],
                            (0, 255, 0),
                            2
                        )

                    for point in points:

                        cv2.circle(
                            frame,
                            point,
                            5,
                            (0, 0, 255),
                            -1
                        )

                    if is_help_gesture(hand):
                        gesture_detected = True

            if gesture_detected:

                if gesture_start is None:
                    gesture_start = current_time

                elapsed = current_time - gesture_start

                if (
                    elapsed >= CALL_DURATION
                    and current_time >= cooldown
                    and not gesture_latched
                    and not video_manager.recording
                ):

                    # Yardim cagrisi olustur
                    call_info = create_help_call(
                        room="Demo Odası"
                    )

                    last_call_id = call_info["call_id"]

                    # Cagri numarasiyla video kaydini baslat
                    video_manager.start_recording(
                        last_call_id
                    )

                    call_created = True
                    gesture_latched = True

                    cooldown = (
                        current_time + COOLDOWN_DURATION
                    )

                cv2.putText(
                    frame,
                    "HELP GESTURE DETECTED",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    f"Duration: {elapsed:.1f} sec",
                    (20, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

            else:

                gesture_start = None
                gesture_latched = False

            if call_created:

                cv2.putText(
                    frame,
                    "HELP CALL CREATED!",
                    (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    3
                )

                cv2.putText(
                    frame,
                    f"Call ID: {last_call_id}",
                    (20, 170),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                if current_time >= cooldown:
                    call_created = False

            # Video kayit gostergesi
            if video_manager.recording:

                cv2.circle(
                    frame,
                    (25, 210),
                    8,
                    (0, 0, 255),
                    -1
                )

                cv2.putText(
                    frame,
                    "RECORDING...",
                    (45, 217),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

            cv2.imshow(
                "Silent Help Call System",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

finally:

    try:

        # Erken cikista mevcut goruntuleri kaydet
        if video_manager.recording:

            print("Devam eden video kaydi tamamlanıyor.")
            video_manager.save_video()

    finally:

        camera.release()
        cv2.destroyAllWindows()

        print("Sistem kapatildi.")
