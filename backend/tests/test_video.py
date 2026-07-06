import cv2

video_path = "outputs/video_a65fdd70c9ff4e25bfbab3815ebd20e6.mp4"

cap = cv2.VideoCapture(video_path)

print("Opened:", cap.isOpened())

frame_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame_count += 1

print("Total Frames:", frame_count)

cap.release()