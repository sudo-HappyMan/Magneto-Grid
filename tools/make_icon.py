from pathlib import Path
from PIL import Image, ImageDraw


out = Path(__file__).resolve().parents[1] / "assets" / "magneto_grid.ico"
out.parent.mkdir(exist_ok=True)

size = 1024
im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((28, 28, 996, 996), radius=190, fill="#101925")
d.line([(512, 140), (875, 512), (512, 884), (149, 512), (512, 140)],
       fill="#F3C64E", width=42, joint="curve")
d.line([(271, 690), (271, 344), (512, 550), (753, 344), (753, 690)],
       fill="#EAF2F5", width=78, joint="curve")
for x, y in [(271, 344), (512, 550), (753, 344)]:
    d.ellipse((x-48, y-48, x+48, y+48), fill="#F3C64E")

im.resize((256, 256), Image.Resampling.LANCZOS).save(
    out, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                              (64, 64), (128, 128), (256, 256)])
print(out)
