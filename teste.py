import cv2

# Força uso do V4L2
cap = cv2.VideoCapture("/dev/video1", cv2.CAP_V4L2)
if not cap.isOpened():
    print("Não abriu /dev/video0!")
    exit(1)

print(" câmera iniciada com sucesso. Pressione ESC para sair.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Falha na captura do frame.")
        break

    cv2.imshow("Teste Cam", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
