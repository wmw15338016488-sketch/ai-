#!/usr/bin/env python3
"""按网站资料生成三张微信图片：头像、朋友圈推广图、竖版名片。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode

LOGO_SRC = '/workspace/.uploads/82cdfac4-d036-413f-aaf9-1a6c2deb3852_image.png'
OUT = '/workspace/wechat-images'
os.makedirs(OUT, exist_ok=True)

F_BOLD = '/usr/share/fonts/opentype/noto-cjk-otf/NotoSansCJKsc-Bold.otf'
F_REG = '/usr/share/fonts/opentype/noto-cjk-otf/NotoSansCJKsc-Regular.otf'

AQUA = (43, 127, 168)
AQUA_D = (20, 92, 125)
AQUA_L = (226, 241, 247)
GREEN = (61, 138, 103)
GOLD = (200, 160, 44)
GOLD_D = (143, 111, 18)
INK = (22, 50, 58)
INK2 = (77, 104, 113)
INK3 = (124, 148, 156)
BG = (244, 250, 251)
WHITE = (255, 255, 255)
LINE = (214, 230, 234)


def make_qr(data, target_px):
    """生成整数倍模块尺寸的二维码，避免缩放模糊影响识别。"""
    probe = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=4)
    probe.add_data(data)
    probe.make(fit=True)
    total = probe.modules_count + 8
    k = max(4, target_px // total)
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=k, border=4)
    q.add_data(data)
    q.make(fit=True)
    return q.make_image(fill_color='#16323a', back_color='white').convert('RGB')


def font(size, bold=True):
    return ImageFont.truetype(F_BOLD if bold else F_REG, size)


def tw(draw, s, f, tracking=0):
    if not s:
        return 0
    w = draw.textlength(s, font=f)
    return w + tracking * (len(s) - 1)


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


def glow(img, center, radius, color, strength=70):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([center[0] - radius, center[1] - radius,
               center[0] + radius, center[1] + radius], fill=color + (strength,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.55))
    return Image.alpha_composite(img.convert('RGBA'), layer).convert('RGB')


def rounded_card(img, box, radius, fill=WHITE, shadow=True, blur=26, offset=12):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if shadow:
        d.rounded_rectangle([box[0] + 2, box[1] + offset, box[2] + 2, box[3] + offset],
                            radius=radius, fill=(20, 62, 82, 40))
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base = Image.alpha_composite(img.convert('RGBA'), layer)
    d2 = ImageDraw.Draw(base)
    d2.rounded_rectangle(box, radius=radius, fill=fill + (255,))
    return base.convert('RGB')


def load_logo():
    logo = Image.open(LOGO_SRC).convert('RGBA')
    px = logo.load()
    w, h = logo.size
    # 去白底
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if r > 238 and g > 238 and b > 238:
                px[x, y] = (r, g, b, 0)
    full = logo.crop(logo.split()[3].getbbox())
    # 图形部分（心形+双手）
    mark = logo.crop((0, 0, w, int(h * 0.58))).copy()
    mb = mark.split()[3].getbbox()
    return full, mark.crop(mb)


FULL, MARK = load_logo()


def paste_center(img, src, center, width=None, height=None):
    s = src.copy()
    if width:
        s = s.resize((width, round(s.height * width / s.width)), Image.LANCZOS)
    if height:
        s = s.resize((round(s.width * height / s.height), height), Image.LANCZOS)
    img.paste(s, (int(center[0] - s.width / 2), int(center[1] - s.height / 2)), s)
    return img


# ---------------- 1. 微信头像 1080x1080 ----------------
def avatar():
    W = H = 1080
    img = vgrad((W, H), (251, 253, 253), (228, 240, 243))
    img = glow(img, (880, 180), 300, GOLD, 40)
    img = glow(img, (180, 900), 320, AQUA, 45)
    d = ImageDraw.Draw(img)

    # 顶部金色细线
    d.rounded_rectangle([W / 2 - 60, 96, W / 2 + 60, 102], radius=3, fill=GOLD)

    paste_center(img, MARK, (W / 2, 410), width=500)
    d = ImageDraw.Draw(img)

    draw_main_text(d, (W / 2, 672), '伟华毛绒玩具', font(100), AQUA_D, tracking=4, anchor='ct')
    d.rounded_rectangle([W / 2 - 34, 862, W / 2 + 34, 868], radius=3, fill=GOLD)
    draw_main_text(d, (W / 2, 892), '毛绒玩具打样定制', font(54, False), GREEN, tracking=4, anchor='ct')
    draw_main_text(d, (W / 2, 972), '父母放心、孩子开心的毛绒玩具', font(30, False), INK3, tracking=2, anchor='ct')

    img.save(f'{OUT}/01-微信头像.png', optimize=True)


# ---------------- 2. 朋友圈推广图 1080x1080 ----------------
def promo():
    W = H = 1080
    img = vgrad((W, H), (252, 254, 254), (231, 242, 245))
    img = glow(img, (980, 120), 340, GOLD, 42)
    img = glow(img, (60, 1000), 360, AQUA, 40)
    d = ImageDraw.Draw(img)

    # 顶部品牌行（与头像同结构：标志 / 品牌名 / 金色分隔线 / 说明行）
    paste_center(img, MARK, (140, 152), height=150)
    d = ImageDraw.Draw(img)
    draw_main_text(d, (252, 94), '伟华毛绒玩具', font(54), AQUA_D, tracking=4)
    d.rounded_rectangle([252, 172, 320, 178], radius=3, fill=GOLD)
    draw_main_text(d, (252, 188), 'WEIHUA PLUSH TOYS · 东莞茶山', font(23, False), INK3, tracking=3)

    # 主标题
    draw_main_text(d, (96, 272), '毛绒玩具', font(112), INK, tracking=4)
    draw_main_text(d, (96, 404), '打样定制', font(112), AQUA_D, tracking=4)
    d.rounded_rectangle([64, 396, 72, 516], radius=4, fill=GOLD)
    draw_main_text(d, (130, 552), '从一张草图到批量出货，一个对接人跟到底', font(40, False), INK2, tracking=1)

    # 三个能力标签
    chips = [('30 年', '毛绒行业'), ('25 年', '毛绒设计'), ('50 人', '毛绒工厂')]
    x = 96
    for i, (big, small) in enumerate(chips):
        w = 250
        box = [x, 634, x + w, 772]
        img = rounded_card(img, box, 24, WHITE, shadow=True, blur=18, offset=8)
        d = ImageDraw.Draw(img)
        draw_main_text(d, (x + w / 2, 656), big, font(48), AQUA_D, tracking=2, anchor='ct')
        draw_main_text(d, (x + w / 2, 722), small, font(26, False), INK2, tracking=2, anchor='ct')
        x += w + 26

    # 服务 / 理念
    draw_main_text(d, (96, 830), '毛绒玩具来图打样 · 来样复刻 · 贴牌代工', font(34, False), INK2, tracking=1)
    draw_main_text(d, (96, 872), '五心缝制：毛绒玩具 用心 诚心 细心 耐心 爱心', font(30, False), GOLD_D, tracking=1)

    # 底部电话条
    bar = [96, 930, W - 96, 1018]
    d.rounded_rectangle(bar, radius=26, fill=AQUA)
    draw_main_text(d, (bar[0] + 44, 950), '15362096949', font(58), WHITE, tracking=3)
    draw_main_text(d, (bar[2] - 44, 962), '电话 / 微信同号', font(30, False), (226, 241, 247), tracking=1, anchor='rt')

    img.save(f'{OUT}/02-朋友圈推广图.png', optimize=True)


# ---------------- 3. 竖版名片卡 1080x1440 ----------------
def namecard():
    W, H = 1080, 1440
    img = vgrad((W, H), (252, 254, 254), (230, 241, 244))
    img = glow(img, (960, 140), 330, GOLD, 40)
    img = glow(img, (80, 1300), 330, AQUA, 38)

    # 主卡片
    img = rounded_card(img, [64, 64, W - 64, H - 64], 40, WHITE, shadow=True, blur=30, offset=14)
    d = ImageDraw.Draw(img)

    paste_center(img, MARK, (W / 2, 235), width=270)
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([W / 2 - 34, 404, W / 2 + 34, 410], radius=3, fill=GOLD)

    draw_main_text(d, (W / 2, 428), '伟华毛绒玩具', font(60), AQUA_D, tracking=4, anchor='ct')
    draw_main_text(d, (W / 2, 548), '王先生', font(64), INK, tracking=6, anchor='ct')
    draw_main_text(d, (W / 2, 652), '东莞市茶山伟华玩具商贸', font(26, False), INK3, tracking=3, anchor='ct')
    draw_main_text(d, (W / 2, 700), '专业毛绒玩具打样定制 · 25 年设计经验', font(28, False), INK2, tracking=2, anchor='ct')

    # 信息行
    rows = [
        ('电话', '15362096949', 40, AQUA),
        ('微信', '18925568891', 40, AQUA),
        ('服务', '毛绒玩具来图打样 / 来样复刻 / 贴牌代工', 30, GREEN),
        ('地址', '广东省东莞市茶山镇南社村筋蒲路五巷三号之三', 26, AQUA),
    ]
    y = 734
    for label, value, size, bar_color in rows:
        d.rounded_rectangle([112, y + 8, 120, y + 58], radius=4, fill=bar_color)
        draw_main_text(d, (142, y + 15), label, font(24, False), INK3, tracking=4)
        draw_main_text(d, (234, y), value, font(size), INK, tracking=0)
        y += 88

    # 底部：左侧理念 + 右侧电子名片二维码
    card_url = 'https://weihua-toys.traesite.cn/card.html'
    band = [112, 1056, 640, 1320]
    d.rounded_rectangle(band, radius=24, fill=(237, 246, 248))
    draw_main_text(d, (band[0] + 34, band[1] + 50), '五心缝制', font(30), GOLD_D, tracking=6)
    d.rounded_rectangle([band[0] + 36, band[1] + 102, band[0] + 92, band[1] + 108], radius=3, fill=GOLD)
    draw_main_text(d, (band[0] + 34, band[1] + 128), '毛绒玩具 用心 诚心 细心 耐心 爱心', font(22, False), INK2, tracking=2)
    draw_main_text(d, (band[0] + 34, band[1] + 172), '父母放心、孩子开心的毛绒玩具', font(22, False), INK2, tracking=2)

    qbox = [668, 1056, W - 112, 1320]
    d.rounded_rectangle(qbox, radius=24, outline=LINE, width=2, fill=WHITE)

    qr = make_qr(card_url, 215)
    img.paste(qr, (int((qbox[0] + qbox[2]) / 2 - qr.width / 2), qbox[1] + 18))
    draw_main_text(d, ((qbox[0] + qbox[2]) / 2, qbox[3] - 44), '扫码看电子名片', font(20, False), INK2, tracking=1, anchor='ct')

    img.save(f'{OUT}/03-竖版名片卡.png', optimize=True)


avatar()
promo()
namecard()
print('done', os.listdir(OUT))
