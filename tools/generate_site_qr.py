from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont
from qrcode.image.svg import SvgPathImage


SITE_URL = "https://campus-pulse-lac.vercel.app/"
OUTPUT_DIR = Path("static/img")


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=24,
        border=4,
    )
    qr.add_data(SITE_URL)
    qr.make(fit=True)

    qr_image = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    qr_image.save(OUTPUT_DIR / "campus-pulse-site-qr.png")

    svg_qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=4,
    )
    svg_qr.add_data(SITE_URL)
    svg_qr.make(fit=True)
    svg_qr.make_image(image_factory=SvgPathImage).save(OUTPUT_DIR / "campus-pulse-site-qr.svg")

    width, height = 1400, 1800
    card = Image.new("RGB", (width, height), (10, 9, 3))
    draw = ImageDraw.Draw(card)
    gold = (255, 211, 0)
    cream = (255, 246, 223)
    grey = (174, 174, 166)

    draw.rounded_rectangle((70, 70, width - 70, height - 70), radius=36, outline=gold, width=6, fill=(18, 16, 8))
    draw.text((130, 150), "CAMPUS PULSE", fill=cream, font=font("C:/Windows/Fonts/arialbd.ttf", 92))
    draw.text((130, 255), "SCAN TO VISIT THE SITE", fill=gold, font=font("C:/Windows/Fonts/arialbd.ttf", 38))

    qr_card = qr_image.resize((980, 980), Image.Resampling.NEAREST)
    draw.rounded_rectangle((210, 390, 1190, 1370), radius=28, fill=(255, 255, 255))
    card.paste(qr_card, (210, 390))

    draw.text((130, 1450), SITE_URL, fill=cream, font=font("C:/Windows/Fonts/arial.ttf", 42))
    draw.text((130, 1530), "Potter's Time - 1 Timothy 4:12", fill=grey, font=font("C:/Windows/Fonts/arial.ttf", 34))
    card.save(OUTPUT_DIR / "campus-pulse-site-qr-card.png", quality=95)

    print("Created Campus Pulse QR files in static/img/")


if __name__ == "__main__":
    main()
