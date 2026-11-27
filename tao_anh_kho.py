import cv2, numpy as np
from tkinter import Tk, filedialog

Tk().withdraw()
p = filedialog.askopenfilename(title='Chọn ảnh biển số rõ nét',
        filetypes=[('Ảnh', '*.jpg *.jpeg *.png *.webp')])
if not p: raise SystemExit('Chưa chọn ảnh')
img = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)
h, w = img.shape[:2]

# 1. Biển mờ (out of focus)
cv2.imwrite('kho_1_mo.jpg', cv2.GaussianBlur(img, (0, 0), 6))

# 2. Ngược sáng / thiếu sáng: tối đi, giảm tương phản
toi = cv2.convertScaleAbs(img, alpha=0.35, beta=-10)
cv2.imwrite('kho_2_toi.jpg', toi)

# 3. Góc nghiêng lớn: xoay 30 độ
M = cv2.getRotationMatrix2D((w / 2, h / 2), 30, 1.0)
cv2.imwrite('kho_3_nghieng.jpg',
            cv2.warpAffine(img, M, (w, h), borderValue=(200, 200, 200)))

# 4. Biển bẩn/trầy: thêm nhiễu và vài vệt
bẩn = img.copy()
noise = np.random.randint(0, 60, img.shape, dtype=np.uint8)
bẩn = cv2.subtract(bẩn, noise)
for _ in range(12):
    x1, y1 = np.random.randint(0, w), np.random.randint(0, h)
    cv2.line(bẩn, (x1, y1), (x1 + np.random.randint(-60, 60),
             y1 + np.random.randint(-60, 60)), (90, 90, 90), 2)
cv2.imwrite('kho_4_ban.jpg', bẩn)

print('Đã tạo 4 ảnh kho_1..4 trong', __import__('os').getcwd())