import asyncio
import os
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SECONDS = 6

ROOT = Path(__file__).parent
OUT = ROOT / "output"
WORK = ROOT / "work"

OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

LANG = os.getenv("VIDEO_LANGUAGE", "Arabic").lower()
IS_AR = LANG != "english"
TOPIC = os.getenv("STORY_TOPIC", "").strip()
VOICE_STYLE = os.getenv("VOICE_STYLE", "auto").lower()

AR_STORIES = [
    ("مشمش والبيتزا الطائرة", [
        ("في صباح جميل، شمشم مشمش رائحة بيتزا لذيذة!", "صباح البيتزا!"),
        ("وجد مشمش علبة بيتزا تتحرك وحدها فوق الطاولة.", "العلبة بتتحرك؟"),
        ("قال زيزو: ربما هي مركبة فضائية صغيرة!", "مركبة فضائية؟"),
        ("اقتربا واكتشفا أن مروحة صغيرة تدفع العلبة.", "عرفنا السر!"),
        ("ضحك الصديقان وقررا تقسيم البيتزا بالتساوي.", "نقسمها بالنص!"),
        ("وتعلما أن المشاركة تجعل اللحظات أجمل.", "المشاركة جميلة!"),
    ]),
    ("مشمش والكرة المفقودة", [
        ("كان مشمش يلعب بكرته الملونة في الحديقة.", "هيا نلعب!"),
        ("تدحرجت الكرة واختفت خلف شجيرة كبيرة.", "أين ذهبت؟"),
        ("بحث زيزو تحت المقعد وبحث مشمش قرب الشجرة.", "سنجدها معاً!"),
        ("سمعا صوتاً خفيفاً، فكانت الكرة داخل سلة الأوراق.", "وجدناها!"),
        ("ساعد الصديقان بعضهما في ترتيب الحديقة.", "فريق رائع!"),
        ("ثم عادا للعب وتعلما أن التعاون يجعل الأمور أسهل.", "التعاون قوة!"),
    ]),
    ("مشمش والظل الغريب", [
        ("رأى مشمش شكلاً غريباً يتحرك خلفه في الحديقة.", "من هناك؟"),
        ("تحرك مشمش، فتحرك الشكل معه في نفس اللحظة.", "إنه يتبعني!"),
        ("جاء زيزو ليساعد صديقه في اكتشاف السر.", "سأساعدك!"),
        ("وقفا قرب الضوء ولاحظا ظليهما على الأرض.", "إنه ظلنا!"),
        ("لوح مشمش بيده فتحرك الظل مثله تماماً.", "مرحباً يا ظلي!"),
        ("وتعلما أن الفضول يساعدنا على فهم الأشياء.", "لنتعلم دائماً!"),
    ]),
]

EN_STORIES = [
    ("Mimi and the Flying Pizza", [
        ("One sunny morning, Mimi smelled a delicious pizza.", "Pizza time!"),
        ("A tiny pizza box started moving across the table.", "Wait... what?"),
        ("Zizo whispered, Maybe it is a little spaceship!", "A spaceship?"),
        ("They looked closer and found a tiny fan pushing the box.", "Mystery solved!"),
        ("The two friends laughed and shared the pizza.", "Let's share!"),
        ("They learned that sharing makes good times even better.", "Sharing is fun!"),
    ]),
    ("The Missing Ball", [
        ("Mimi was playing with a colorful ball in the garden.", "Let's play!"),
        ("The ball rolled away and disappeared behind a bush.", "Where did it go?"),
        ("Zizo searched under a bench while Mimi checked the tree.", "We can find it!"),
        ("They heard a tiny sound. The ball was in a leaf basket.", "There it is!"),
        ("The friends helped tidy the garden together.", "Great team!"),
        ("They learned that teamwork makes things easier.", "Teamwork wins!"),
    ]),
    ("The Strange Shadow", [
        ("Mimi saw a strange shape following her in the garden.", "Who is there?"),
        ("She moved faster, and the shape moved faster too.", "It follows me!"),
        ("Zizo came over to help solve the mystery.", "I can help!"),
        ("They stood near the light and saw their shadows.", "It is our shadow!"),
        ("Mimi waved, and the shadow waved right back.", "Hello, shadow!"),
        ("They learned that curiosity can turn worry into discovery.", "Keep exploring!"),
    ]),
]

def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
        if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_background(n):
    palettes = [
        ((36, 50, 98), (120, 77, 150)),
        ((22, 91, 112), (92, 158, 146)),
        ((108, 61, 103), (212, 139, 118)),
        ((42, 82, 119), (108, 169, 177)),
        ((95, 78, 45), (207, 160, 85)),
        ((48, 93, 73), (139, 171, 105)),
    ]

    a, b = palettes[n % len(palettes)]
    im = Image.new("RGB", (W, H))
    px = im.load()

    for y in range(H):
        t = y / (H - 1)
        c = tuple(
            int(a[k] * (1 - t) + b[k] * t)
            for k in range(3)
        )
        for x in range(W):
            px[x, y] = c

    return im

def draw_cat(d, cx, cy, fur, inner, surprised=False):
    d.arc(
        (cx + 110, cy + 90, cx + 390, cy + 380),
        190, 510, fill=fur, width=55
    )

    d.ellipse(
        (cx - 185, cy + 45, cx + 185, cy + 360),
        fill=fur, outline="white", width=5
    )

    d.polygon(
        [(cx - 160, cy - 100),
         (cx - 190, cy - 330),
         (cx - 25, cy - 220)],
        fill=fur, outline="white"
    )

    d.polygon(
        [(cx + 160, cy - 100),
         (cx + 190, cy - 330),
         (cx + 25, cy - 220)],
        fill=fur, outline="white"
    )

    d.polygon(
        [(cx - 143, cy - 170),
         (cx - 160, cy - 280),
         (cx - 75, cy - 220)],
        fill=inner
    )

    d.polygon(
        [(cx + 143, cy - 170),
         (cx + 160, cy - 280),
         (cx + 75, cy - 220)],
        fill=inner
    )

    d.ellipse(
        (cx - 220, cy - 270, cx + 220, cy + 175),
        fill=fur, outline="white", width=5
    )

    ey = cy - 55

    for ex in (cx - 90, cx + 90):
        d.ellipse(
            (ex - 24, ey - 25, ex + 24, ey + 35),
            fill=(25, 32, 48)
        )
        d.ellipse(
            (ex - 12, ey - 17, ex - 2, ey - 5),
            fill="white"
        )

    d.polygon(
        [(cx - 23, cy + 5),
         (cx + 23, cy + 5),
         (cx, cy + 32)],
        fill=(245, 125, 145)
    )

    if surprised:
        d.ellipse(
            (cx - 23, cy + 48, cx + 23, cy + 105),
            fill=(65, 35, 48)
        )
    else:
        d.arc(
            (cx - 55, cy + 25, cx + 55, cy + 105),
            10, 170, fill=(55, 35, 45), width=7
        )

    for side in (-1, 1):
        for j in range(3):
            yy = cy + 25 + j * 27
            d.line(
                (cx + side * 115, yy,
                 cx + side * 200, yy - 15),
                fill=(255, 245, 230), width=4
            )

    d.arc(
        (cx - 135, cy + 125, cx + 135, cy + 245),
        15, 165, fill=(240, 111, 126), width=18
    )

def make_scene(i, title, caption):
    im = make_background(i)
    d = ImageDraw.Draw(im)

    for j in range(16):
        x = (j * 173 + i * 91) % W
        y = (j * 257 + 120) % 1050
        r = 8 + (j % 4) * 5

        d.ellipse(
            (x - r, y - r, x + r, y + r),
            fill=(255, 255, 255)
        )

    d.rounded_rectangle(
        (55, 80, W - 55, 340),
        radius=48, fill=(18, 28, 55),
        outline="white", width=4
    )

    d.text(
        (W // 2, 210),
        title,
        font=get_font(53, True),
        fill="white",
        anchor="mm",
        direction="rtl" if IS_AR else "ltr"
    )

    draw_cat(
        d, W // 2, 1030,
        (248, 178, 91),
        (240, 111, 126),
        i in (1, 2)
    )

    d.rounded_rectangle(
        (55, 1500, W - 55, 1835),
        radius=50, fill=(18, 28, 55),
        outline="white", width=4
    )

    d.text(
        (W // 2, 1665),
        caption,
        font=get_font(57, True),
        fill="white",
        anchor="mm",
        direction="rtl" if IS_AR else "ltr",
        align="center"
    )

    d.text(
        (W // 2, 1870),
        "MIMI & ZIZO  •  CAT STORIES",
        font=get_font(24, True),
        fill="white",
        anchor="mm"
    )

    return im

def voice_name():
    if IS_AR:
        if VOICE_STYLE == "male":
            return "ar-EG-ShakirNeural"
        return "ar-EG-SalmaNeural"

    if VOICE_STYLE == "male":
        return "en-US-GuyNeural"

    return "en-US-AnaNeural"

async def create_audio(text, path):
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-m", "edge_tts",
        "--voice", voice_name(),
        "--rate", "+8%",
        "--text", text,
        "--write-media", str(path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    _, err = await proc.communicate()

    if proc.returncode:
        raise RuntimeError(
            err.decode("utf-8", "ignore") or "TTS failed"
        )

def ffmpeg(args):
    subprocess.run(args, check=True)

def main():
    title, scenes = random.choice(
        AR_STORIES if IS_AR else EN_STORIES
    )

    if TOPIC:
        title = TOPIC[:65]

    parts = []

    for i, (narration, caption) in enumerate(scenes):
        png = WORK / f"scene{i+1}.png"
        mp3 = WORK / f"audio{i+1}.mp3"
        mp4 = WORK / f"part{i+1}.mp4"

        make_scene(i, title, caption).save(png)

        asyncio.run(create_audio(narration, mp3))

        ffmpeg([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-i", str(png),
            "-i", str(mp3),
            "-t", str(SECONDS),
            "-vf", "fps=30,format=yuv420p",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "24",
            "-c:a", "aac",
            "-b:a", "128k",
            "-af", "apad",
            "-movflags", "+faststart",
            str(mp4)
        ])

        parts.append(mp4)

    concat = WORK / "concat.txt"

    concat.write_text(
        "".join(
            f"file '{p.resolve()}'\n"
            for p in parts
        ),
        encoding="utf-8"
    )

    final = OUT / "cat-story.mp4"

    ffmpeg([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(concat),
        "-c", "copy",
        "-movflags", "+faststart",
        str(final)
    ])

    print(f"VIDEO_READY={final}")
    print(f"TITLE={title}")
    print(f"LANGUAGE={'Arabic' if IS_AR else 'English'}")
    print(f"DURATION_SECONDS={len(scenes) * SECONDS}")

if __name__ == "__main__":
    main()
