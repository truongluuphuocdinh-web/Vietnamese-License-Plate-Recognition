from PIL import Image
import cv2
import torch
import math 
import function.utils_rotate as utils_rotate
from IPython.display import display
import os
import time
import argparse
import function.helper as helper
from function.province_map import get_province
import pathlib
pathlib.PosixPath = pathlib.WindowsPath

# load model
yolo_LP_detect = torch.hub.load('yolov5', 'custom', path='model/LP_detector_nano_61.pt', force_reload=True, source='local')
yolo_license_plate = torch.hub.load('yolov5', 'custom', path='model/LP_ocr_nano_62.pt', force_reload=True, source='local')
yolo_license_plate.conf = 0.60

prev_frame_time = 0
new_frame_time = 0

vid = cv2.VideoCapture('http://192.168.1.16:8080/video')  
# vid = cv2.VideoCapture("1.mp4")

frame_count = 0
last_boxes = []  # lưu lại kết quả nhận diện gần nhất, để hiện lại trên các khung hình bị bỏ qua

while(True):
    ret, frame = vid.read()
    if not ret:
        break

    frame_count += 1

    # chỉ xử lý AI 1 trên mỗi 3 khung hình, các khung còn lại chỉ hiện lại kết quả cũ
    if frame_count % 3 == 0:
        plates = yolo_LP_detect(frame, size=320)
        list_plates = plates.pandas().xyxy[0].values.tolist()
        last_boxes = []  # làm mới danh sách kết quả

        for plate in list_plates:
            flag = 0
            x = int(plate[0]) # xmin
            y = int(plate[1]) # ymin
            w = int(plate[2] - plate[0]) # xmax - xmin
            h = int(plate[3] - plate[1]) # ymax - ymin  
            crop_img = frame[y:y+h, x:x+w]
            cv2.imwrite("crop.jpg", crop_img)
            lp = ""
            for cc in range(0,2):
                for ct in range(0,2):
                    lp = helper.read_plate(yolo_license_plate, utils_rotate.deskew(crop_img, cc, ct))
                    if lp != "unknown":
                        province = get_province(lp)
                        display_text = f"{lp} - {province}" if province else lp
                        last_boxes.append((int(plate[0]), int(plate[1]), int(plate[2]), int(plate[3]), display_text))
                        flag = 1
                        break
                if flag == 1:
                    break

    # luôn vẽ lại kết quả gần nhất lên MỌI khung hình, kể cả khung bị bỏ qua AI
    for (x1, y1, x2, y2, text) in last_boxes:
        cv2.rectangle(frame, (x1, y1), (x2, y2), color=(0, 0, 225), thickness=2)
        cv2.putText(frame, text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (36, 255, 12), 2)

    new_frame_time = time.time()
    fps = 1 / (new_frame_time - prev_frame_time) if prev_frame_time else 0
    prev_frame_time = new_frame_time
    fps = int(fps)
    cv2.putText(frame, str(fps), (7, 70), cv2.FONT_HERSHEY_SIMPLEX, 3, (100, 255, 0), 3, cv2.LINE_AA)
    cv2.imshow('frame', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

vid.release()
cv2.destroyAllWindows()