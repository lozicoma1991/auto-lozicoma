#!/usr/bin/env python3
"""디자인 후보표 만들기 — 인물마다 20장을 번호 붙인 한 장(5열×4줄)으로 모은다.

사용: python make_sheets.py --output-dir "C:/ComfyUI/output"   (ComfyUI의 output 폴더)
결과: output/aether_design/_후보표/<이름>_후보표.jpg
고를 때는 "렌 7, 미유키 12"처럼 번호만 말하면 된다. 번호 = 파일 이름의 _디자인_NN.
Pillow가 필요하다(ComfyUI 환경에는 이미 있다).
"""
import argparse, re, sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow가 없습니다. ComfyUI의 python(python_embeded/python.exe)으로 실행해 주세요.")

NUM_RE = re.compile(r"_디자인_(\d+)")


def font(size):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def sheet(files, out, cols=5, thumb_w=300):
    ims = []
    for n, p in files:
        im = Image.open(p).convert("RGB")
        h = round(im.height * thumb_w / im.width)
        ims.append((n, im.resize((thumb_w, h))))
    th = max(im.height for _, im in ims)
    rows = (len(ims) + cols - 1) // cols
    pad, lab = 8, 44
    W = cols * thumb_w + (cols + 1) * pad
    H = rows * (th + lab) + (rows + 1) * pad
    canvas = Image.new("RGB", (W, H), (245, 245, 245))
    d, f = ImageDraw.Draw(canvas), font(30)
    for i, (n, im) in enumerate(ims):
        x = pad + (i % cols) * (thumb_w + pad)
        y = pad + (i // cols) * (th + lab + pad)
        canvas.paste(im, (x, y + lab))
        d.rectangle([x, y, x + 64, y + lab - 6], fill=(20, 20, 20))
        d.text((x + 10, y + 4), f"{n:02d}", fill=(255, 255, 255), font=f)
    canvas.save(out, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-dir", required=True, help="ComfyUI output 폴더")
    ap.add_argument("--root", default="aether_design")
    a = ap.parse_args()
    root = Path(a.output_dir) / a.root
    if not root.is_dir():
        sys.exit(f"{root} 폴더가 없습니다. --output-dir을 확인해 주세요.")
    dest = root / "_후보표"
    dest.mkdir(exist_ok=True)
    made = 0
    for char_dir in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")):
        best = {}
        for p in sorted(char_dir.glob("*.png")):
            m = NUM_RE.search(p.stem)
            if m:
                best.setdefault(int(m.group(1)), p)  # 같은 번호가 여러 장이면 첫 장
        if not best:
            continue
        out = dest / f"{char_dir.name}_후보표.jpg"
        sheet(sorted(best.items()), out)
        made += 1
        print(f"{char_dir.name}: {len(best)}장 → {out}")
    print(f"후보표 {made}장")


if __name__ == "__main__":
    main()
