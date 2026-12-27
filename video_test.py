
import cv2
from video_manager import VideoManager

camera = cv2.VideoCapture(0)
video_manager = VideoManager()

print("Video kaydini baslatmak icin R tusuna basin.")
print("Cikis yapmak icin Q tusuna basin.")

try:

    while True:

        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        video_manager.add_frame(frame)

        if video_manager.recording:

            cv2.putText(
                frame,
                "REC",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                3
            )

        cv2.imshow("Video Recording Test", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("r"):

            video_manager.start_recording("TEST001")

        if key == ord("q"):
            break

finally:

    camera.release()
    cv2.destroyAllWindows()
