
import cv2

# Bilgisayar kamerasını aç
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Kamera açılamadı!")
    exit()

print("Kamera başarıyla açıldı.")

while True:
    ret, frame = camera.read()

    if not ret:
        print("Görüntü alınamadı!")
        break

    # Görüntüyü aynala
    frame = cv2.flip(frame, 1)

    # Ekranda göster
    cv2.imshow("Sessiz Hasta Yardim Sistemi", frame)

    # Q tuşuna basınca kapat
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()
