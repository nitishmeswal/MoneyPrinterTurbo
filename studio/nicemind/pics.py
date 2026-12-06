"""Cut the pictures that go inside the mind map (real outputs of the intime pipeline)."""
import subprocess, os, imageio_ffmpeg
from PIL import Image
OUT = os.path.join(os.path.dirname(__file__), "pics"); os.makedirs(OUT, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
FIN = r"c:\Users\nitis\Desktop\MoneyPrinterTurbo\realdrama\out\intime"
RAW = r"D:\intime-raw\rd"

def frame(src, t, name):
    p = os.path.join(OUT, name + ".png")
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return p

def small(p, name, w):
    im = Image.open(p).convert("RGB")
    h = round(im.height * w / im.width)
    im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name + ".jpg"), quality=88)
    print(name, w, h)

small(os.path.join(RAW, r"intime-e01\contact.jpg"), "contact", 520)
Image.open(os.path.join(OUT, "contact.jpg")).crop((0, 0, 520, 640)).save(os.path.join(OUT, "contact_top.jpg"), quality=88)
small(os.path.join(RAW, r"intime-e08\stills\s001_a.png"), "still", 300)
for t in (6, 20, 34):
    small(frame(os.path.join(FIN, "intime-e08-maa.mp4"), t, f"fin{t}"), f"final{t}", 240)
small(frame(os.path.join(RAW, r"intime-e08\clips\s001.mp4"), 1.5, "raw1"), "rawclip", 300)
