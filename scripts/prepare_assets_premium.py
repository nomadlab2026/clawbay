#!/usr/bin/env python3
"""Build the ClawBay marketplace cards from the pre-cutout lobster PNGs.

Source: F:/NFT交易市场/龙虾图片/优选龙虾/去背景 (52 transparent 500x500 PNGs).
All visible card text and all metadata are English. The originals are never
modified; this script only writes into web/assets/lobsters.
"""
from pathlib import Path
import json
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("F:/NFT交易市场/龙虾图片/优选龙虾/去背景")
OUT = ROOT / "web" / "assets" / "lobsters"
OUT.mkdir(parents=True, exist_ok=True)

NAMES = [
    "Coral Sentinel", "Abyss Diver", "Pearl Keeper", "Reef Guardian",
    "Ember Claw", "Tidal Knight", "Bubble Mage", "Shell Courier",
    "Crown of Coral", "Pearl Warden", "Deep Architect", "Lava Monarch",
    "Candy Alchemist", "Boxing Champion", "Hat Explorer", "Mecha Lobster",
    "Space Voyager", "Coral Florist", "Little Pirate", "Coffee Master",
    "Lunar Librarian", "Reef Surfer", "Party King", "Miner Captain",
    "Kung Fu Master", "Royal Guard", "Deep Detective", "Treasure Hunter",
    "Ice Fisher", "Storm Sailor", "Golden Advisor", "Jade Collector",
    "Twilight Runner", "Coral Bard", "Ancient Diver", "Shell Smith",
    "Frost Sentinel", "Moon Trawler", "Reef Healer", "Anchor Keeper",
    "Star Navigator", "Kelp Farmer", "Wave Rider", "Cupid Claw",
    "Ruby Knight", "Silent Scout", "Harbor Master", "Deep Blacksmith",
    "Lantern Guide", "Tide Caller", "Crystal Diver", "Ocean Sovereign",
]

ROLES = [
    "Guard", "Explorer", "Keeper", "Guardian", "Warrior", "Knight", "Mage",
    "Courier", "Royalty", "Warden", "Builder", "Monarch", "Alchemist",
    "Fighter", "Explorer", "Machine", "Astronaut", "Florist", "Pirate",
    "Barista", "Scholar", "Surfer", "Host", "Miner", "Fighter", "Guard",
    "Detective", "Hunter", "Fisher", "Sailor", "Advisor", "Collector",
    "Runner", "Bard", "Diver", "Smith", "Guard", "Sailor", "Healer",
    "Keeper", "Navigator", "Farmer", "Rider", "Matchmaker", "Knight",
    "Scout", "Master", "Smith", "Guide", "Caller", "Diver", "Sovereign",
]

PALETTES = [
    ((255, 240, 230), (255, 224, 236)),
    ((232, 250, 255), (224, 240, 255)),
    ((240, 255, 236), (220, 250, 232)),
    ((255, 250, 222), (255, 236, 205)),
    ((246, 236, 255), (232, 224, 255)),
]

RARITY_COLORS = {
    "Common": (139, 169, 152),
    "Rare": (68, 156, 214),
    "Epic": (165, 105, 225),
    "Legendary": (244, 156, 60),
}
RARITY_PRICE = {
    "Common": 300_000,
    "Rare": 800_000,
    "Epic": 1_500_000,
    "Legendary": 2_600_000,
}


def rarity_for(i):
    """Deterministic, descending rarity mix across the collection."""
    if i in {5, 11, 22, 41, 51}:
        return "Legendary"
    if i % 4 in {0, 2}:
        return "Epic"
    if i % 3 != 0:
        return "Rare"
    return "Common"


def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/simhei.ttf",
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


def card_for(src_path, name, rarity, index, palette):
    size = 800
    canvas = gradient((size, size), palette[0], palette[1])
    d = ImageDraw.Draw(canvas, "RGBA")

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

    art = Image.open(src_path).convert("RGBA")
    bbox = art.getbbox()
    if bbox:
        art = art.crop(bbox)
    art.thumbnail((620, 550), Image.LANCZOS)
    ax = (size - art.width) // 2
    ay = 90 + (550 - art.height) // 2
    canvas.paste(art, (ax, ay), art)

    badge = RARITY_COLORS[rarity]
    d.rounded_rectangle((66, 60, 216, 106), radius=23, fill=badge + (255,))
    d.text((141, 83), rarity, font=font(26, True), anchor="mm", fill=(255, 255, 255))

    d.rounded_rectangle((46, 700, 754, 782), radius=28, fill=(255, 143, 128, 255))
    d.text((96, 741), f"LOBSTER #{index + 1:03d}", font=font(25, True), anchor="lm", fill=(255, 255, 255))
    d.text((704, 741), "CLAWBAY", font=font(24, True), anchor="rm", fill=(255, 255, 255))

    d.rounded_rectangle((92, 618, 708, 688), radius=30, fill=(255, 250, 245, 240))
    d.text((400, 653), name, font=font(32, True), anchor="mm", fill=(92, 58, 42))

    thumb = canvas.copy()
    thumb.thumbnail((400, 400), Image.LANCZOS)
    return canvas, thumb


def main():
    sources = sorted(
        [p for p in SOURCE.glob("*.png") if p.is_file()],
        key=lambda p: p.name.lower(),
    )
    if len(sources) != len(NAMES):
        raise SystemExit(f"expected {len(NAMES)} source images, found {len(sources)}")

    meta = []
    mint_list = []
    for i, src in enumerate(sources):
        name = NAMES[i]
        role = ROLES[i]
        rarity = rarity_for(i)
        image_name = f"L{i + 1:03d}.jpg"
        thumb_name = f"L{i + 1:03d}_thumb.jpg"
        card, thumb = card_for(src, name, rarity, i, PALETTES[i % len(PALETTES)])
        card.save(OUT / image_name, quality=88, optimize=True)
        thumb.save(OUT / thumb_name, quality=82, optimize=True)

        rng = random.Random(1000 + i)
        attrs = f"Role:{role};Power:{rng.randint(3, 10)};Luck:{rng.randint(3, 10)}"
        description = f"A {rarity.lower()} lobster collectible from the Lobster Empire. Role: {role}."
        price = RARITY_PRICE[rarity]
        # Public image URL used by the GRC721 TokenURI so wallets like Adena
        # can render the artwork. Keep the share code: the static host requires
        # it for direct asset requests.
        uri = ("https://clawbay-market.app.workbuddy.host/assets/lobsters/"
               f"{image_name}?sharecode=N7JC5AOXR5")
        # The GRC721 realm mints this collection at IDs 1-52. Keep seed IDs
        # aligned with the chain IDs so a Buy call always targets the right
        # NFT even when chain data is unavailable (local file:// preview).
        meta.append({
            "id": str(i + 1),
            "code": src.stem,
            "name": name,
            "description": description,
            "image": f"assets/lobsters/{image_name}",
            "thumb": f"assets/lobsters/{thumb_name}",
            "category": "game-item" if role in {"Machine", "Guide", "Keeper", "Smith"} else "lobster",
            "rarity": rarity,
            "attributes": attrs,
            "role": role,
            "price": 1_500_000,
            "creator": "ClawBay Studio",
        })
        mint_list.append({
            "id": str(i + 1),
            "name": name,
            "description": description,
            "imageURI": uri,
            "category": meta[-1]["category"],
            "rarity": rarity,
            "attributes": attrs,
            "price": price,
        })

    # Remove stale cards from the previous 24-image collection.
    keep = {m["image"].split("/")[-1] for m in meta}
    keep |= {m["thumb"].split("/")[-1] for m in meta}
    for old in OUT.glob("*.jpg"):
        if old.name not in keep:
            old.unlink()

    payload = json.dumps(meta, ensure_ascii=False, indent=2)
    (OUT / "meta.json").write_text(payload, encoding="utf-8")
    (OUT / "meta.js").write_text("window.CLAWBAY_SEED = " + payload + ";\n", encoding="utf-8")
    (ROOT / "scripts" / "mint_list.json").write_text(
        json.dumps(mint_list, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"generated {len(meta)} English cards and mint list in {OUT}")


if __name__ == "__main__":
    main()
