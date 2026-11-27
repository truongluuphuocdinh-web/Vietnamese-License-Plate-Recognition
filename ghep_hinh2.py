from PIL import Image, ImageDraw, ImageFont

files = ['b1_goc.jpg', 'b2_khung.jpg', 'b3_crop.jpg', 'b4_deskew.jpg', 'b5_kytu.jpg']
labels = ['(a) Ảnh gốc', '(b) Phát hiện biển số', '(c) Cắt vùng biển',
          '(d) Chỉnh nghiêng', '(e) Nhận diện ký tự']

CELL_W, CELL_H, GAP, LABEL_H = 420, 300, 30, 70
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 26)

n = len(files)
W = n * CELL_W + (n + 1) * GAP
H = CELL_H + LABEL_H + 2 * GAP
canvas = Image.new('RGB', (W, H), 'white')
draw = ImageDraw.Draw(canvas)

for i, (f, lb) in enumerate(zip(files, labels)):
    im = Image.open(f).convert('RGB')
    im.thumbnail((CELL_W, CELL_H))                    # co ảnh vừa ô, giữ tỉ lệ
    x0 = GAP + i * (CELL_W + GAP)
    x = x0 + (CELL_W - im.width) // 2                 # căn giữa ô
    y = GAP + (CELL_H - im.height) // 2
    canvas.paste(im, (x, y))
    draw.rectangle([x0, GAP, x0 + CELL_W, GAP + CELL_H], outline='#BBBBBB', width=2)
    tw = draw.textlength(lb, font=font)
    draw.text((x0 + (CELL_W - tw) / 2, GAP + CELL_H + 15), lb, fill='black', font=font)

canvas.save('hinh2_ghep.png')
print('Đã lưu hinh2_ghep.png', canvas.size)