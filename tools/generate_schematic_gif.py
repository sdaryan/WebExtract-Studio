"""Run with Python 3.11 + Pillow; no browser, fonts, input files or network needed."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().parents[1] / 'docs/assets'
BG, PANEL, TEXT, MINT, BLUE = '#081629', '#14314b', '#f1f6fc', '#4de4ba', '#7fbaff'


def render(step, badge=False):
    im = Image.new('RGB', (116, 22) if badge else (800, 182), BG)
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(size=14)
    if badge:
        d.text((8, 3), 'Flow', fill=TEXT, font=font)
        for i in range(5):
            x = 52 + 13*i
            d.ellipse((x, 8, x+6, 14), fill=MINT if i == step//6 else PANEL)
        return im
    d.text((24, 18), 'WEBEXTRACT   /   LOCAL PIPELINE', font=font, fill=MINT)
    d.text((776, 18), '01   -   05', anchor='ra', font=font, fill=BLUE)
    d.line((92, 84, 708, 84), fill=BLUE, width=2)
    for i, label in enumerate(['Check access', 'Parse HTML', 'Apply rules', 'Commit page', 'Export files']):
        x = 92 + i*154
        active = i == step//6
        d.rounded_rectangle((x-63, 60, x+63, 108), 10, fill=MINT if active else PANEL)
        d.text((x, 84), label, anchor='mm', font=font, fill=BG if active else TEXT)
    x = 24 + int(752 * step/29)
    d.line((24, 128, 776, 128), fill=PANEL, width=3)
    d.line((24, 128, x, 128), fill=MINT, width=3)
    d.text((24, 146), 'JSONL    +    Optional AI labels in a separate file', font=font, fill=BLUE)
    return im


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for badge, filename in [(False, 'schematic-demo.gif'), (True, 'flow.gif')]:
        frames = [render(i, badge) for i in range(30)]
        frames[0].save(DEST/filename, save_all=True, append_images=frames[1:],
                       optimize=True, duration=120, loop=0)


if __name__ == '__main__':
    main()
