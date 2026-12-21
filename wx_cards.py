#!/usr/bin/env python3
"""按网站资料生成三张微信图片：头像、朋友圈推广图、竖版名片（深海蓝 · 金 · 绿风格）。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode

LOGO_SRC = '/workspace/.uploads/82cdfac4-d036-413f-aaf9-1a6c2deb3852_image.png'
OUT = '/workspace/wechat-images'
os.makedirs(OUT, exist_ok=True)

F_BOLD = '/usr/share/fonts/opentype/noto-cjk-otf/NotoSansCJKsc-Bold.otf'
F_REG = '/usr/share/fonts/opentype/noto-cjk-otf/NotoSansCJKsc-Regular.otf'

# 高贵紫底 + 金 + 绿（无红）
DEEP_1 = (48, 30, 66)
DEEP_2 = (20, 12, 30)
CARD = (56, 36, 76)
WHITE = (255, 255, 255)
TXT = (247, 243, 250)
TX2 = (198, 182, 213)
TX3 = (159, 142, 177)
GOLD = (217, 178, 74)
GOLD_L = (233, 203, 124)
GREEN = (134, 198, 168)
AQUA = (43, 127, 168)
AQUA_L = (185, 164, 222)
VIOLET = (124, 86, 186)
INK = (26, 20, 38)


def make_qr(data, target_px, color='#12303c'):
    probe = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=4)
    probe.add_data(data)
    probe.make(fit=True)
    total = probe.modules_count + 8
    k = max(4, target_px // total)
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=k, border=4)
    q.add_data(data)
    q.make(fit=True)
    return q.make_image(fill_color=color, back_color='white').convert('RGB')


def font(size, bold=True):
    return ImageFont.truetype(F_BOLD if bold else F_REG, size)


def tw(draw, s, f, tracking=0):
    if not s:
        return 0
    return draw.textlength(s, font=f) + tracking * (len(s) - 1)


def draw_main_text(draw, xy, s, f, fill, tracking=0, anchor='lt'):
    x, y = xy
    total = tw(draw, s, f, tracking)
    if anchor[0] == 'c':
        x -= total / 2
    elif anchor[0] == 'r':
        x -= total
    for ch in s:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking
    return total


def vgrad(size, top, bottom):
    w, h = size
    img = Image.new('RGB', (1, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.point((0, y), (int(top[0] + (bottom[0] - top[0]) * t),
                         int(top[1] + (bottom[1] - top[1]) * t),
                         int(top[2] + (bottom[2] - top[2]) * t)))
    return img.resize((w, h), Image.BILINEAR)


def glow(img, center, radius, color, strength=30):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([center[0] - radius, center[1] - radius,
               center[0] + radius, center[1] + radius], fill=color + (strength,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.55))
    return Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')


def tile(img, box, radius, fill, outline=None, width=2):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    return Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')


def soft_card(img, box, radius, fill, blur=30, offset=14):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([box[0] + 2, box[1] + offset, box[2] + 2, box[3] + offset],
                        radius=radius, fill=(4, 20, 28, 120))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base = Image.alpha_composite(img.convert('RGBA'), layer)
    ImageDraw.Draw(base).rounded_rectangle(box, radius=radius, fill=fill + (255,))
    return base.convert('RGB')


def paste_center(img, im, center, width=None, height=None):
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    elif height:
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    img.paste(im, (int(center[0] - im.width / 2), int(center[1] - im.height / 2)), im)


def load_logo():
    """去掉与画布边缘连通的白色背景，保留标志内部的白字（如心形里的“华”）。"""
    from collections import deque

    logo = Image.open(LOGO_SRC).convert('RGBA')
    px = logo.load()
    w, h = logo.size

    def is_white(x, y):
        r, g, b, _ = px[x, y]
        return r > 236 and g > 236 and b > 236

    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_white(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if is_white(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        r, g, b, _ = px[x, y]
        px[x, y] = (r, g, b, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and is_white(nx, ny):
                seen[ny * w + nx] = 1
                q.append((nx, ny))

    full = logo.crop(logo.split()[3].getbbox())
    mark = logo.crop((0, 0, w, int(h * 0.58))).copy()
    return full, mark.crop(mark.split()[3].getbbox())


FULL, MARK = load_logo()
CARD_URL = 'https://weihua-toys.traesite.cn/card.html'


# ---------------- 1. 微信头像 1080x1080 ----------------
def avatar():
    W = H = 1080
    img = vgrad((W, H), DEEP_1, DEEP_2)
    img = glow(img, (900, 130), 380, GOLD, 22)
    img = glow(img, (150, 950), 420, VIOLET, 34)
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([W / 2 - 60, 90, W / 2 + 60, 96], radius=3, fill=GOLD)

    paste_center(img, MARK, (W / 2, 400), width=430)
    d = ImageDraw.Draw(img)

    draw_main_text(d, (W / 2, 645), '伟华毛绒玩具', font(96), TXT, tracking=6, anchor='ct')
    d.rounded_rectangle([W / 2 - 34, 815, W / 2 + 34, 821], radius=3, fill=GOLD)
    draw_main_text(d, (W / 2, 845), '毛绒玩具打样定制', font(46, False), GOLD_L, tracking=4, anchor='ct')
    draw_main_text(d, (W / 2, 925), '东莞茶山 · 50 人自有工厂', font(30, False), TX2, tracking=2, anchor='ct')

    img.save(f'{OUT}/01-微信头像.png', optimize=True)


# ---------------- 2. 朋友圈推广图 1080x1080 ----------------
def promo():
    W = H = 1080
    img = vgrad((W, H), DEEP_1, DEEP_2)
    img = glow(img, (940, 120), 360, GOLD, 24)
    img = glow(img, (90, 980), 400, VIOLET, 32)
    d = ImageDraw.Draw(img)

    # 顶部品牌
    paste_center(img, MARK, (150, 150), height=152)
    d = ImageDraw.Draw(img)
    draw_main_text(d, (262, 94), '伟华毛绒玩具', font(54), TXT, tracking=4)
    d.rounded_rectangle([262, 172, 330, 178], radius=3, fill=GOLD)
    draw_main_text(d, (262, 188), 'WEIHUA PLUSH TOYS · 东莞茶山', font(23, False), TX3, tracking=3)

    # 主标题
    draw_main_text(d, (96, 268), '毛绒玩具', font(112), TXT, tracking=4)
    draw_main_text(d, (96, 400), '打样定制', font(112), GOLD_L, tracking=4)
    d.rounded_rectangle([64, 392, 72, 512], radius=4, fill=GOLD)
    draw_main_text(d, (130, 550), '东莞茶山 50 人自有工厂，25 年毛绒设计经验', font(34, False), TX2, tracking=1)

    # 三个数据卡
    chips = [('30 年', '行业经验'), ('25 年', '毛绒设计'), ('50 人', '自有工厂')]
    x = 96
    for big, small in chips:
        w = 250
        box = [x, 630, x + w, 768]
        img = tile(img, box, 22, (255, 255, 255, 20), (255, 255, 255, 52), 2)
        d = ImageDraw.Draw(img)
        draw_main_text(d, (x + w / 2, 654), big, font(48), GOLD_L, tracking=2, anchor='ct')
        draw_main_text(d, (x + w / 2, 720), small, font(26, False), TX2, tracking=2, anchor='ct')
        x += w + 26

    # 服务 / 理念
    draw_main_text(d, (96, 826), '来图打样 · 来样复刻 · 贴牌代工', font(34, False), TX2, tracking=1)
    draw_main_text(d, (96, 872), '五心缝制：用心 诚心 细心 耐心 爱心', font(28, False), GOLD, tracking=1)

    # 电话条
    bar = [96, 930, W - 96, 1018]
    d.rounded_rectangle(bar, radius=26, fill=GOLD)
    draw_main_text(d, (bar[0] + 42, 948), '15362096949', font(58), INK, tracking=3)
    draw_main_text(d, (bar[2] - 42, 962), '电话 / 微信同号', font(28, False), (74, 60, 22), tracking=1, anchor='rt')

    img.save(f'{OUT}/02-朋友圈推广图.png', optimize=True)


# ---------------- 3. 竖版名片卡 1080x1440 ----------------
def namecard():
    W, H = 1080, 1440
    img = vgrad((W, H), DEEP_1, DEEP_2)
    img = glow(img, (940, 150), 340, GOLD, 20)
    img = glow(img, (110, 1290), 360, VIOLET, 30)
    img = soft_card(img, [64, 64, W - 64, H - 64], 40, CARD, blur=34, offset=16)
    img = tile(img, [64, 64, W - 64, H - 64], 40, (0, 0, 0, 0), (255, 255, 255, 26), 2)
    d = ImageDraw.Draw(img)

    paste_center(img, MARK, (W / 2, 252), width=250)
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([W / 2 - 34, 400, W / 2 + 34, 406], radius=3, fill=GOLD)

    draw_main_text(d, (W / 2, 424), '伟华毛绒玩具', font(60), TXT, tracking=4, anchor='ct')
    draw_main_text(d, (W / 2, 524), '王先生', font(64), TXT, tracking=6, anchor='ct')
    draw_main_text(d, (W / 2, 626), '东莞市茶山伟华玩具商贸', font(26, False), TX3, tracking=3, anchor='ct')
    draw_main_text(d, (W / 2, 672), '毛绒玩具打样 · 定制 · 量产', font(28, False), GREEN, tracking=2, anchor='ct')

    # 信息行
    rows = [
        ('电话', '15362096949', 40, GOLD),
        ('微信', '18925568891', 40, GOLD),
        ('服务', '来图打样 / 来样复刻 / 贴牌代工', 30, GREEN),
        ('地址', '广东省东莞市茶山镇南社村筋蒲路五巷三号之三', 26, AQUA_L),
    ]
    y = 728
    for label, value, size, bar_color in rows:
        d.rounded_rectangle([112, y + 8, 120, y + 56], radius=4, fill=bar_color)
        draw_main_text(d, (142, y + 14), label, font(24, False), TX3, tracking=4)
        draw_main_text(d, (234, y), value, font(size), TXT, tracking=0)
        y += 86

    # 底部：左侧理念 + 右侧二维码
    band = [112, 1060, 640, 1324]
    img = tile(img, band, 24, (255, 255, 255, 16), (255, 255, 255, 34), 2)
    d = ImageDraw.Draw(img)
    draw_main_text(d, (band[0] + 34, band[1] + 46), '五心缝制', font(30), GOLD_L, tracking=6)
    d.rounded_rectangle([band[0] + 36, band[1] + 98, band[0] + 92, band[1] + 104], radius=3, fill=GOLD)
    draw_main_text(d, (band[0] + 34, band[1] + 124), '用心 诚心 细心 耐心 爱心', font(22, False), TX2, tracking=2)
    draw_main_text(d, (band[0] + 34, band[1] + 168), '父母放心、孩子开心的毛绒玩具', font(22, False), TX2, tracking=2)

    qbox = [668, 1060, W - 112, 1324]
    img = soft_card(img, qbox, 24, WHITE, blur=16, offset=6)
    d = ImageDraw.Draw(img)
    qr = make_qr(CARD_URL, 205)
    img.paste(qr, (int((qbox[0] + qbox[2]) / 2 - qr.width / 2), qbox[1] + 20))
    draw_main_text(d, ((qbox[0] + qbox[2]) / 2, qbox[3] - 42), '扫码看电子名片', font(20, False), (110, 138, 148), tracking=1, anchor='ct')

    img.save(f'{OUT}/03-竖版名片卡.png', optimize=True)


avatar()
promo()
namecard()
print('done', os.listdir(OUT))
