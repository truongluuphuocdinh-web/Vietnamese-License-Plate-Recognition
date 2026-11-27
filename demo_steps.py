import pathlib
pathlib.PosixPath = pathlib.WindowsPath
import os, cv2, torch, numpy as np
from tkinter import Tk, filedialog
from function import utils_rotate, helper

# --- Kiểm tra tên model có trong thư mục không ---
print('Các model có sẵn:', [f for f in os.listdir('model') if f.endswith('.pt')])
DET_MODEL = 'model/LP_detector_8k_2.pt'   # sửa đúng tên theo dòng in ở trên
OCR_MODEL = 'model/LP_ocr.pt'

det = torch.hub.load('yolov5', 'custom', path=DET_MODEL, force_reload=False, source='local')
ocr = torch.hub.load('yolov5', 'custom', path=OCR_MODEL, force_reload=False, source='local')
det.conf = 0.25
ocr.conf = 0.60

# --- Chọn ảnh bằng hộp thoại ---
Tk().withdraw()
duong_dan = filedialog.askopenfilename(
    title='Chọn ảnh biển số',
    filetypes=[('Ảnh', '*.jpg *.jpeg *.png *.webp *.jfif *.bmp')])
print('Đã chọn:', duong_dan)
if not duong_dan:
    raise SystemExit('Bạn chưa chọn ảnh')

img = cv2.imdecode(np.fromfile(duong_dan, dtype=np.uint8), cv2.IMREAD_COLOR)
if img is None:
    raise SystemExit('File này không phải ảnh hợp lệ, mở bằng Paint rồi Save as JPEG')
print('Kích thước ảnh:', img.shape)
cv2.imwrite('b1_goc.jpg', img)

# --- Bước 2: phát hiện biển số ---
plates = det(img, size=640).pandas().xyxy[0].values.tolist()
print('Số biển phát hiện:', len(plates))
if not plates:
    raise SystemExit('Không phát hiện biển số: thử ảnh khác hoặc hạ det.conf xuống 0.10')
x1, y1, x2, y2 = [int(v) for v in plates[0][:4]]

boxed = img.copy()
cv2.rectangle(boxed, (x1, y1), (x2, y2), (0, 0, 255), 3)
cv2.imwrite('b2_khung.jpg', boxed)

# --- Bước 3: cắt biển ---
crop = img[y1:y2, x1:x2]
cv2.imwrite('b3_crop.jpg', crop)

# --- Bước 4: chỉnh nghiêng ---
fixed = utils_rotate.deskew(crop, 0, 1)
cv2.imwrite('b4_deskew.jpg', fixed)

# --- Bước 5: nhận diện ký tự ---
kytu = fixed.copy()
res = ocr(fixed)
for r in res.pandas().xyxy[0].values.tolist():
    a, b, c, d = [int(v) for v in r[:4]]
    cv2.rectangle(kytu, (a, b), (c, d), (0, 255, 0), 1)
    cv2.putText(kytu, str(r[6]), (a, b - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
cv2.imwrite('b5_kytu.jpg', kytu)

print('Kết quả đọc:', helper.read_plate(ocr, fixed))
print('Đã lưu 5 ảnh b1..b5 tại:', os.getcwd())