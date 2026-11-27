# Hệ thống nhận diện biển số xe Việt Nam

Đồ án môn **Computational Thinking** — Trường Cao đẳng Kỹ thuật Cao Thắng
**Sinh viên:** Trương Lưu Phước Định — MSSV 0306241023 — Lớp CĐ CNTT 24AI
**GVHD:** Đinh Nguyễn Bá Tài

Hệ thống phát hiện vị trí biển số, đọc ký tự, suy ra **Tỉnh/Thành phố** từ 2 số đầu, và (qua Webcam) mô phỏng **quản lý bãi giữ xe**: tự nhận Vào/Ra, theo dõi thời gian giữ xe, tính phí.

> Phạm vi: đồ án minh hoạ cho bài toán bãi xe nội bộ (Trường/Khoa/Lớp), không dùng cho giám sát giao thông thực tế.

---

## 1. Tính năng

| Thành phần | File chạy | Chức năng |
|---|---|---|
| **Web (upload ảnh)** | `main.py` | Tải ảnh lên → khoanh vùng biển số, đọc ký tự, hiển thị Tỉnh/Thành + thời gian xử lý |
| **Webcam thời gian thực** | `webcam.py` | Quét liên tục từ webcam/camera IP → tự ghi **VÀO/RA**, gán ô đậu, tính thời gian & phí |
| **Trang quản lý bãi xe** | `localhost:4000/parking` | Xem xe đang trong bãi, lịch sử ra/vào, tổng doanh thu (dữ liệu do Webcam ghi) |
| **Script dòng lệnh** | `lp_image.py` | Nhận diện 1 ảnh qua terminal (bản gốc của repo) |

Web và Webcam dùng **chung** 1 cơ sở dữ liệu SQLite (`parking.db`, tự tạo khi chạy lần đầu).

## 2. Kiến trúc xử lý

```
Ảnh/khung hình → YOLOv5 (detect biển số) → cắt + chỉnh nghiêng (deskew)
              → YOLOv5 (detect từng ký tự) → ghép chuỗi biển số
              → tra 2 số đầu → Tỉnh/Thành → (Webcam) Vào/Ra + tính phí
```

## 3. Cấu trúc thư mục

```
VNPlateRec-main/
├── main.py                  # Web Flask (upload ảnh)
├── webcam.py                # Webcam real-time + quản lý bãi xe
├── lp_image.py              # Chạy 1 ảnh qua terminal
├── requirement.txt
├── parking.db               # (tự tạo) dữ liệu ra/vào
├── function/
│   ├── helper.py            # Đọc ký tự trên biển (1 dòng / 2 dòng)
│   ├── utils_rotate.py      # Chỉnh góc nghiêng (deskew)
│   ├── province_map.py      # Bảng mã 63 tỉnh/thành
│   └── parking.py           # Logic Vào/Ra, tính phí, SQLite
├── model/
│   ├── LP_detector.pt       # Model detect biển số
│   ├── LP_ocr.pt            # Model đọc ký tự
│   ├── LP_detector_nano_61.pt / LP_ocr_nano_62.pt   # Bản nhẹ dùng cho webcam
├── templates/               # index.html, parking.html
├── static/                  # CSS, logo, ảnh upload/kết quả
├── test_image/              # Ảnh mẫu để thử
└── yolov5/                  # Mã nguồn YOLOv5 (bản mới)
```

## 4. Cài đặt (Windows)

Yêu cầu: Python 3.10+ (nhớ tích **Add Python to PATH** khi cài).

```bash
# 1. Tạo và kích hoạt môi trường ảo
python -m venv venv
.\venv\Scripts\activate

# 2. Cài thư viện
pip install -r requirement.txt
pip install flask ipython ultralytics "setuptools<81"
```

Thư mục `yolov5/` cần là **bản mới nhất** của Ultralytics (tải zip từ `github.com/ultralytics/yolov5`, đổi tên thư mục thành `yolov5` và đặt cùng cấp với `main.py`).

> Nên đặt project ở ổ `C:\` (ví dụ `C:\VNPlateRec`), không để trong `Downloads` — một số máy bị chính sách Application Control chặn file DLL của torch.

## 5. Chạy

**Web:**
```bash
python main.py
```
Mở trình duyệt: `http://localhost:4000` — chọn ảnh → *Upload and Recognize*.
Điện thoại cùng Wi-Fi có thể mở `http://<IP máy tính>:4000`.

**Webcam + quản lý bãi xe:**
```bash
python webcam.py
```
Bấm phím `q` để thoát. Xem dữ liệu tại `http://localhost:4000/parking` (cần đang chạy `main.py`).

Nguồn camera đổi ở dòng `vid = cv2.VideoCapture(0)` trong `webcam.py`:
- `0`, `1`... : webcam máy tính / USB
- `'http://192.168.x.x:8080/video'` : điện thoại dùng app **IP Webcam** (cùng Wi-Fi)

### Cách Webcam tính Vào/Ra
- Biển số **chưa có trong bãi** → ghi **VÀO**, gán ô A1, A2...
- Biển số **đang có trong bãi** → ghi **RA**, tính thời gian giữ và phí (làm tròn lên theo giờ).
- Sau mỗi lần ghi nhận, biển số đó bị **bỏ qua trong 30 giây** để tránh đếm trùng khi xe đứng yên trước camera.

### Tuỳ chỉnh (file `function/parking.py`)
```python
TOTAL_SLOTS = 20        # số ô đậu xe
RATE_PER_HOUR = 5000    # đơn giá đồng/giờ
COOLDOWN_SECONDS = 30   # thời gian chờ giữa 2 lần ghi cùng 1 biển (đặt 5-10 khi test cho nhanh)
```

## 6. Huấn luyện lại model (tự train)

Train trên Google Colab (GPU miễn phí). Dataset lấy từ Roboflow Universe, export định dạng **YOLOv5**:

```python
!git clone https://github.com/ultralytics/yolov5
%cd yolov5
%pip install -qr requirements.txt
%pip install -q roboflow

from roboflow import Roboflow
rf = Roboflow(api_key="API_KEY_CUA_BAN")
project = rf.workspace("<workspace>").project("<project>")
dataset = project.version(1).download("yolov5")

!python train.py --img 640 --batch 16 --epochs 50 --data {dataset.location}/data.yaml --weights yolov5s.pt --cache
```

Lấy `runs/train/exp/weights/best.pt`, đổi tên (ví dụ `LP_detector_8k.pt`), bỏ vào `model/` và sửa đường dẫn trong `main.py`.

**Kết quả đã đo (detect biển số, 50 epoch):**

| Chỉ số | ~1.000 ảnh | ~8.300 ảnh |
|---|---|---|
| Precision | 0.994 | 0.990 |
| Recall | 1.000 | 0.999 |
| mAP@0.5 | 0.995 | 0.994 |
| mAP@0.5:0.95 | 0.781 | 0.742 |

Nhận xét: dữ liệu nhiều hơn không đồng nghĩa chính xác hơn — phụ thuộc chất lượng nhãn và độ đa dạng ảnh.

## 7. Lỗi thường gặp trên Windows

| Lỗi | Cách xử lý |
|---|---|
| `Python was not found` | Cài Python từ python.org, tích *Add to PATH*, mở lại terminal |
| Không chạy được `Activate.ps1` | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `No module named 'pkg_resources'` | `pip install "setuptools<81"` |
| `cannot instantiate 'PosixPath'` (model train trên Colab) | Đã vá bằng `pathlib.PosixPath = pathlib.WindowsPath` ở đầu `main.py`/`webcam.py` |
| `models.yolo has no attribute 'DetectionModel'` | Thư mục `yolov5` quá cũ → thay bằng bản mới nhất |
| `TypeError: cannot unpack non-iterable numpy.int32` (`utils_rotate.py`) | Thêm `lines = lines.reshape(-1, 1, 4)` sau dòng `cv2.HoughLinesP(...)` |
| `Application Control policy has blocked this file` | Chuyển project ra khỏi `Downloads`, tạo lại `venv` |
| Webcam giật | Giảm độ phân giải camera, dùng `size=320`, bỏ bớt khung hình (đã có sẵn trong `webcam.py`) |

## 8. Hạn chế

- Kém hơn với ảnh **mờ, ngược sáng, biển cũ/bẩn, góc nghiêng lớn** (dữ liệu train thiếu đa dạng điều kiện).
- Chạy CPU nên webcam không mượt như GPU.
- Bảng mã tỉnh theo quy định **trước** đợt sáp nhập tỉnh 2025; cần cập nhật `province_map.py` nếu áp dụng mã mới.
- Chưa tích hợp phân loại ô tô / xe máy vào bản demo.

## 9. Nguồn tham khảo

- Mã nguồn nền tảng: [cnmeow/VNPlateRec](https://github.com/cnmeow/Vietnamese-License-Plate-Recognition) (nhóm SV UIT, môn CS117.O21.KHTN) — dự án này tùy biến và mở rộng từ repo đó. Xem giấy phép của repo gốc trước khi tái sử dụng.
- [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5)
- Dataset: *Vietnam license-plate* và *Vietnamese Car License Plate* trên [Roboflow Universe](https://universe.roboflow.com)
- PyTorch, OpenCV, Flask
