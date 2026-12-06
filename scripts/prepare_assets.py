#!/usr/bin/env python3
"""Prepare cute NFT card images from the original lobster PNG/JPG files.

The originals in F:/NFT交易市场/龙虾图片 are never modified. This script
writes web-ready square cards and thumbnails plus a metadata JSON file used
by the ClawBay frontend in demo mode.
"""
from pathlib import Path
from collections import deque
import json
import random
import shutil

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("F:/NFT交易市场/龙虾图片")
OUT = ROOT / "web" / "assets" / "lobsters"
OUT.mkdir(parents=True, exist_ok=True)

# Curated, visually distinct lobsters from the source folder.
PICKS = [
    ("L202", "帝国考古学家", "史诗", "lobster", "考古学家", "力量 4 · 幸运 7", 1.5),
    ("L1", "摇滚钳手", "传说", "lobster", "摇滚乐手", "力量 6 · 魅力 9", 2.6),
    ("L203", "深海骑士", "稀有", "lobster", "骑士", "防御 8 · 忠诚 10", 0.9),
    ("L207", "泡泡魔法师", "稀有", "lobster", "法师", "魔力 8 · 可爱 10", 0.8),
    ("L205", "钳子快递员", "普通", "game-item", "快递员", "速度 6 · 耐久 3", 0.3),
    ("L208", "珊瑚王冠", "传说", "game-item", "装备", "防御 5 · 威望 10", 2.2),
    ("L209", "珍珠守卫", "稀有", "game-item", "宠物", "忠诚 9 · 防御 4", 0.7),
    ("L210", "海底建筑师", "史诗", "lobster", "建筑师", "建造 8 · 创意 9", 1.2),
    ("L211", "熔岩钳王", "传说", "lobster", "战士", "力量 10 · 怒气 8", 3.0),
    ("L212", "糖果调配师", "稀有", "lobster", "厨师", "魔力 6 · 可爱 9", 0.6),
    ("L2", "拳击冠军", "史诗", "lobster", "拳击手", "力量 9 · 体力 8", 1.4),
    ("L3", "戴帽探险家", "普通", "lobster", "探险家", "幸运 5 · 速度 4", 0.25),
    ("L100", "机甲龙虾", "史诗", "game-item", "机甲", "防御 9 · 能量 7", 1.8),
    ("L101", "太空旅人", "传说", "lobster", "宇航员", "探索 10 · 智慧 8", 2.8),
    ("L102", "花店老板", "普通", "lobster", "花店老板", "魅力 6 · 可爱 8", 0.3),
    ("L103", "小海盗", "稀有", "lobster", "海盗", "敏捷 7 · 胆量 8", 0.75),
    ("L104", "咖啡大师", "稀有", "lobster", "咖啡师", "幸运 6 · 魅力 7", 0.65),
    ("L105", "图书管理员", "史诗", "lobster", "学者", "智慧 10 · 魔力 6", 1.6),
    ("L106", "冲浪高手", "稀有", "lobster", "冲浪手", "速度 9 · 平衡 8", 0.85),
    ("L107", "生日派对王", "史诗", "lobster", "派对王", "魅力 10 · 可爱 9", 1.3),
    ("L108", "矿工船长", "稀有", "game-item", "矿工", "力量 7 · 幸运 6", 0.9),
    ("L109", "功夫大师", "史诗", "lobster", "武术家", "敏捷 10 · 力量 8", 1.7),
    ("L110", " royal 侍卫", "普通", "lobster", "侍卫", "防御 6 · 忠诚 7", 0.35),
    ("L111", "深海侦探", "稀有", "lobster", "侦探", "智慧 8 · 观察 9", 0.95),
]

PALETTES = [
    ((255, 240, 230), (255, 224, 236)),
    ((232, 250, 255), (224, 240, 255)),
    ((240, 255, 236), (220, 250, 232)),
    ((255, 250, 222), (255, 236, 205)),
    ((246, 236, 255), (232, 224, 255)),
]

RARITY_COLORS = {
    "普通": (139, 169, 152),
    "稀有": (68, 156, 214),
    "史诗": (165, 105, 225),
    "传说": (244, 156, 60),
}


def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def gradient(size, top, bottom):
    img = Image.new("RGB", size)
    px = img.load()
    w, h = size
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return img


def remove_checkerboard(src_path):
    """Remove the baked-in gray/white checkerboard from source images.

    Only background-classified pixels connected to the image border are
    removed, so white highlights inside the lobster are preserved.
    """
    im = Image.open(src_path).convert("RGB")
    im.thumbnail((1100, 1100), Image.LANCZOS)
    w, h = im.size
    pixels = list(im.getdata())
    bg = bytearray(w * h)
    for i, (r, g, b) in enumerate(pixels):
        mn, mx = min(r, g, b), max(r, g, b)
        if mn >= 222 and mx - mn <= 28:
            bg[i] = 1  # white checker square + its soft edge
        elif mx - mn <= 38 and 78 <= (r + g + b) // 3 <= 215:
            bg[i] = 1  # gray checker square + its soft edge

    queue = deque()
    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if bg[idx] == 1:
                bg[idx] = 2
                queue.append(idx)
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if bg[idx] == 1:
                bg[idx] = 2
                queue.append(idx)
    while queue:
        idx = queue.popleft()
        x, y = idx % w, idx // w
        if x > 0:
            n = idx - 1
            if bg[n] == 1:
                bg[n] = 2
                queue.append(n)
        if x < w - 1:
            n = idx + 1
            if bg[n] == 1:
                bg[n] = 2
                queue.append(n)
        if y > 0:
            n = idx - w
            if bg[n] == 1:
                bg[n] = 2
                queue.append(n)
        if y < h - 1:
            n = idx + w
            if bg[n] == 1:
                bg[n] = 2
                queue.append(n)
        # Diagonal neighbours close the thin anti-aliased checkerboard seams.
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h:
                n = ny * w + nx
                if bg[n] == 1:
                    bg[n] = 2
                    queue.append(n)

    # Remove enclosed checkerboard patches too (between legs / under props),
    # while keeping tiny white highlights such as eye glints.
    seen = bytearray(w * h)
    for start in range(w * h):
        if bg[start] != 1 or seen[start]:
            continue
        members = []
        stack = [start]
        seen[start] = 1
        while stack:
            idx = stack.pop()
            members.append(idx)
            x, y = idx % w, idx // w
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        n = ny * w + nx
                        if bg[n] == 1 and not seen[n]:
                            seen[n] = 1
                            stack.append(n)
        value = 2 if len(members) > 150 else 0
        for idx in members:
            bg[idx] = value

    alpha = Image.new("L", (w, h))
    alpha.putdata([0 if v == 2 else 255 for v in bg])
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.1))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    return out


def card_for(src_path, name, rarity, index, palette):
    size = 800
    canvas = gradient((size, size), palette[0], palette[1])
    d = ImageDraw.Draw(canvas, "RGBA")

    # Cute polka dots and sparkles.
    rng = random.Random(index)
    for _ in range(26):
        x, y = rng.randint(20, 780), rng.randint(20, 780)
        r = rng.randint(3, 9)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 55))
    for _ in range(8):
        x, y = rng.randint(40, 760), rng.randint(40, 700)
        s = rng.randint(7, 16)
        d.polygon([(x, y - s), (x + s // 3, y - s // 3), (x + s, y),
                   (x + s // 3, y + s // 3), (x, y + s), (x - s // 3, y + s // 3),
                   (x - s, y), (x - s // 3, y - s // 3)], fill=(255, 255, 255, 90))

    # Rounded inner panel with a soft shadow.
    panel = (46, 46, 754, 720)
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow, "RGBA")
    sd.rounded_rectangle((panel[0] + 6, panel[1] + 10, panel[2] + 6, panel[3] + 10),
                         radius=46, fill=(120, 70, 50, 45))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    canvas.paste(shadow, (0, 0), shadow)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rounded_rectangle(panel, radius=46, fill=(255, 255, 255, 235))
    d.rounded_rectangle(panel, radius=46, outline=(255, 168, 150, 255), width=8)

    # Lobster art: trim transparent padding, then fit into the panel.
    art = remove_checkerboard(src_path)
    bbox = art.getbbox()
    if bbox:
        art = art.crop(bbox)
    max_box = (620, 560)
    art.thumbnail(max_box, Image.LANCZOS)
    ax = (size - art.width) // 2
    ay = 90 + (560 - art.height) // 2
    canvas.paste(art, (ax, ay), art)

    # Rarity badge.
    badge = RARITY_COLORS.get(rarity, (150, 150, 150))
    d.rounded_rectangle((66, 60, 66 + 118, 60 + 46), radius=23, fill=badge + (255,))
    d.text((125, 83), rarity, font=font(26, True), anchor="mm", fill=(255, 255, 255))

    # Bottom ribbon.
    d.rounded_rectangle((46, 700, 754, 782), radius=28, fill=(255, 143, 128, 255))
    d.text((96, 741), f"LOBSTER #{index + 1:03d}", font=font(25, True), anchor="lm", fill=(255, 255, 255))
    d.text((704, 741), "CLAWBAY", font=font(24, True), anchor="rm", fill=(255, 255, 255))

    # Name plate on the card.
    d.rounded_rectangle((110, 620, 690, 686), radius=30, fill=(255, 250, 245, 240))
    d.text((400, 653), name, font=font(38, True), anchor="mm", fill=(92, 58, 42))

    thumb = canvas.copy()
    thumb.thumbnail((400, 400), Image.LANCZOS)
    return canvas, thumb


def main():
    meta = []
    for i, (code, name, rarity, category, role, attrs, price) in enumerate(PICKS):
        candidates = [SOURCE / f"{code}.png", SOURCE / f"{code}.jpg"]
        src = next((p for p in candidates if p.exists()), None)
        if src is None:
            print("skip missing", code)
            continue
        palette = PALETTES[i % len(PALETTES)]
        card, thumb = card_for(src, name, rarity, i, palette)
        image_name = f"L{i + 1:03d}.jpg"
        thumb_name = f"L{i + 1:03d}_thumb.jpg"
        card.save(OUT / image_name, quality=88, optimize=True)
        thumb.save(OUT / thumb_name, quality=82, optimize=True)
        meta.append({
            "id": str(i + 1),
            "code": code,
            "name": name,
            "description": f"来自龙虾帝国的{rarity}收藏品，职业：{role}。{attrs}。",
            "image": f"assets/lobsters/{image_name}",
            "thumb": f"assets/lobsters/{thumb_name}",
            "category": category,
            "rarity": rarity,
            "attributes": attrs,
            "role": role,
            "price": int(price * 1_000_000),
            "creator": "ClawBay Studio",
        })
    payload = json.dumps(meta, ensure_ascii=False, indent=2)
    # Aliases matching the six curated items seeded in the on-chain realm.
    aliases = {
        "L001": "L202", "L002": "L1", "L003": "L203",
        "L004": "L207", "L005": "L205", "L006": "L208",
    }
    for src_code, chain_code in aliases.items():
        src_file = OUT / f"{src_code}.jpg"
        if src_file.exists():
            shutil.copyfile(src_file, OUT / f"{chain_code}.jpg")

    (OUT / "meta.json").write_text(payload, encoding="utf-8")
    (OUT / "meta.js").write_text("window.CLAWBAY_SEED = " + payload + ";\n", encoding="utf-8")
    print(f"generated {len(meta)} cards in {OUT}")


if __name__ == "__main__":
    main()
