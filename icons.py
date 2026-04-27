from PIL import Image, ImageDraw
import math
import os

OUT_DIR = "frames"
os.makedirs(OUT_DIR, exist_ok=True)

SIZE = 64          # исходный размер кадра
N_FRAMES = 8       # сколько кадров пульса
BG = (0, 0, 0, 0)  # прозрачный фон

def heart_points(cx, cy, s, steps=200):
    """
    Генерим контур сердца параметрически:
    классическая формула "heart curve".
    Возвращает список (x,y).
    """
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        # нормализация и инверсия y (в изображении y вниз)
        px = cx + x * s
        py = cy - y * s
        pts.append((px, py))
    return pts

for k in range(N_FRAMES):
    # пульс: делаем scale по синусу (плавно увеличивается/уменьшается)
    phase = 2 * math.pi * k / N_FRAMES
    pulse = 1.0 + 0.12 * math.sin(phase)  # амплитуда 12%

    img = Image.new("RGBA", (SIZE, SIZE), BG)
    draw = ImageDraw.Draw(img)

    # сердце по центру
    pts = heart_points(cx=SIZE/2, cy=SIZE/2 + 2, s=1.2 * pulse)

    # заливка и небольшая обводка
    draw.polygon(pts, fill=(220, 40, 60, 255))
    draw.line(pts + [pts[0]], fill=(120, 10, 20, 200), width=2)

    path = os.path.join(OUT_DIR, f"heart_{k:02d}.png")
    img.save(path)

print(f"Generated {N_FRAMES} heart frames in ./{OUT_DIR}")