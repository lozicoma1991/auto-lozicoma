import os, colorsys, hashlib
from PIL import Image, ImageDraw, ImageFont
FONT = '/tmp/claude-0/s/108547347349/scratchpad/relmap/node_modules/pretendard/dist/public/static/Pretendard-Bold.otf'
FONT_R = '/tmp/claude-0/s/108547347349/scratchpad/relmap/node_modules/pretendard/dist/public/static/Pretendard-Medium.otf'
OUT = '/home/user/auto-lozicoma/aether-chronicle/image-prompts/design/빌더시험_임시그림'
COLS = ['기본','웃음','화남','삐짐','슬픔','놀람','당황','각오','애정','지휘','교섭','휴식','전투','술식','부상','등장']
EXTRA = ['미소','냉소','진지','공중전','지상전','해전','수줍음']
ALLC = COLS + EXTRA
def col_color(c):
    i = ALLC.index(c)
    h = (i * 0.61803398875) % 1.0
    r, g, b = colorsys.hls_to_rgb(h, 0.34, 0.55)
    return (int(r*255), int(g*255), int(b*255))
def fit(draw, text, maxw, start):
    s = start
    while s > 20:
        f = ImageFont.truetype(FONT, s)
        if draw.textlength(text, font=f) <= maxw: return f
        s -= 6
    return ImageFont.truetype(FONT, 20)
def make(folder, row, col, size=(832, 1216), note=''):
    W, H = size
    im = Image.new('RGB', size, col_color(col))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, int(H*0.16)], fill=(20, 22, 28))
    fr = fit(d, row, W*0.86, int(H*0.11))
    d.text((W/2, H*0.08), row, font=fr, fill=(255, 255, 255), anchor='mm')
    fc = fit(d, col, W*0.86, int(min(W, H)*0.40))
    d.text((W/2, H*0.52), col, font=fc, fill=(255, 255, 255), anchor='mm')
    fs = ImageFont.truetype(FONT_R, max(22, int(min(W, H)*0.034)))
    d.text((W/2, H*0.90), f'빌더 시험용 임시 그림 · {W}×{H}' + (f' · {note}' if note else ''), font=fs, fill=(235, 235, 235), anchor='mm')
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    path = os.path.join(OUT, folder, f'{row}_{col}.png')
    im.save(path, optimize=True)
    return path
made = []
F1, F2, F3 = '1_인물_둘_32장', '2_무대와_줄_이름_7장', '3_프롤로그_옛_이름_17장'
SPECIAL = {('렌', '전투'): ((832, 1216), '크기 시험: 세로'), ('코넬리아', '지휘'): ((1024, 1024), '크기 시험: 정사각')}
for row in ['렌', '코넬리아']:
    for c in COLS:
        size, note = SPECIAL.get((row, c), ((832, 1216), ''))
        made.append(make(F1, row, c, size, note))
for row in ['지상전', '공중전', '해전', '야전', '공중', '해협']:
    made.append(make(F2, row, '기본', (1216, 832)))
made.append(make(F2, '렌 아스카', '기본'))
OLD = ['전장_공중전','슈나이젤_미소','제리에_냉소','유페미아_미소','전장_지상전','세베루스_진지','우르키오라_지휘','타츠야_전투','미유키_기본','전장_해전','아서_지휘','가웨인_전투','프론탈_기본','랜슬롯_전투','히자쿠라_미소','엘멜로이_기본','시즈카_기본']
SP3 = {'전장_공중전': ((1216, 832), '크기 시험: 가로'), '슈나이젤_미소': ((1208, 1520), '크기 시험: PC 크기')}
for n in OLD:
    row, c = n.split('_')
    size, note = SP3.get(n, ((1216, 832) if row == '전장' else (832, 1216), ''))
    made.append(make(F3, row, c, size, note))
print(len(made), 'files')
tot = sum(os.path.getsize(p) for p in made)
print('total KB', tot // 1024, 'max KB', max(os.path.getsize(p) for p in made) // 1024)
rows = sorted({os.path.basename(p)[:-4].rsplit('_', 1)[0] for p in made}); cols = sorted({os.path.basename(p)[:-4].rsplit('_', 1)[1] for p in made})
print('rows', len(rows), 'cols', len(cols), 'sum', len(rows) + len(cols))

# 넷째 폴더: 이름은 렌_웃음, 그림 속 글자는 화남 (시험 2번)
def make_mismatch():
    W, H = 832, 1216
    im = Image.new('RGB', (W, H), col_color('화남'))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, int(H*0.16)], fill=(20, 22, 28))
    d.text((W/2, H*0.08), '렌', font=fit(d, '렌', W*0.86, int(H*0.11)), fill=(255, 255, 255), anchor='mm')
    d.text((W/2, H*0.50), '화남', font=fit(d, '화남', W*0.86, int(W*0.40)), fill=(255, 255, 255), anchor='mm')
    f2 = ImageFont.truetype(FONT, 44)
    d.text((W/2, H*0.76), '파일 이름은 렌_웃음', font=f2, fill=(255, 230, 120), anchor='mm')
    fs = ImageFont.truetype(FONT_R, 28)
    d.text((W/2, H*0.90), f'빌더 시험용 임시 그림 · {W}×{H} · 이름과 속이 다름', font=fs, fill=(235, 235, 235), anchor='mm')
    folder = os.path.join(OUT, '4_이름과_속이_다른_것_1장'); os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, '렌_웃음.png'); im.save(p, optimize=True); return p
print(make_mismatch())

# 다섯째 폴더: 칸 이름을 '수줍음'으로 바꿔 볼 때 (시험 1번, 당황이 안 뽑혔을 때만)
for row in ['렌', '코넬리아']:
    print(make('5_칸_이름_바꿔_보기_2장', row, '수줍음'))
