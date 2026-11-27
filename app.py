import os
import random
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# =========================
# SETTINGS
# =========================

W, H = 1080, 1920
SCENE_SECONDS = 7

ROOT = Path(__file__).parent
WORK = ROOT / "work"
OUT = ROOT / "output"

WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

LANG = os.getenv("VIDEO_LANGUAGE", "Arabic").lower()
IS_AR = LANG != "english"
TOPIC = os.getenv("STORY_TOPIC", "").strip()
VOICE = os.getenv("VOICE_STYLE", "female").lower()

# =========================
# STORIES
# =========================

AR_STORIES = [
    {
        "title": "مشمش ومهمة الكعكة",
        "scenes": [
            ("دخل مشمش المطبخ بحثاً عن وجبة لذيذة.", "مهمة البحث بدأت!"),
            ("وجد كعكة صغيرة فوق رف مرتفع.", "يا لها من كعكة!"),
            ("حاول الوصول إليها لكنه لم يستطع.", "ماذا أفعل؟"),
            ("أحضر زيزو صندوقاً صغيراً ليساعده.", "فكرة رائعة!"),
            ("وصلا إلى الكعكة وقسماها بينهما.", "نشاركها معاً!"),
            ("تعلم الصديقان أن التعاون أفضل من العمل وحدنا.", "التعاون رائع!"),
        ],
    },
    {
        "title": "مشمش والكرة العجيبة",
        "scenes": [
            ("لعب مشمش بالكرة في الحديقة.", "وقت اللعب!"),
            ("قفزت الكرة فوق سياج صغير.", "أين ذهبت؟"),
            ("بحث مشمش في كل مكان.", "سأبحث عنها!"),
            ("ساعده زيزو حتى وجدا الكرة قرب شجرة.", "وجدناها!"),
            ("عاد الصديقان للعب معاً.", "هيا نلعب!"),
            ("تعلم مشمش أن طلب المساعدة أمر جيد.", "الأصدقاء يساعدون!"),
        ],
    },
    {
        "title": "مشمش والفقاعات",
        "scenes": [
            ("وجد مشمش آلة تصنع فقاعات كبيرة.", "فقاعات جميلة!"),
            ("امتلأت الحديقة بالفقاعات اللامعة.", "واو!"),
            ("حاول مشمش الإمساك بفقاعة كبيرة.", "سأمسك بها!"),
            ("جاء زيزو وبدأ يضحك معه.", "هذا ممتع!"),
            ("صنعا فقاعات صغيرة وكبيرة.", "فقاعات كثيرة!"),
            ("تعلم الصديقان أن المتعة في المشاركة.", "المرح معاً!"),
        ],
    },
    {
        "title": "مشمش والقبعة",
        "scenes": [
            ("وجد مشمش قبعة ملونة في الحديقة.", "قبعة جديدة!"),
            ("وضعها على رأسه وكانت كبيرة جداً.", "إنها ضخمة!"),
            ("تحركت القبعة مع الهواء.", "تمهل يا هواء!"),
            ("ساعد زيزو في تثبيت القبعة.", "أمسكها!"),
            ("ضحك مشمش وارتدى القبعة بطريقة مضحكة.", "شكل مضحك!"),
            ("تعلم أن الأشياء تصبح أجمل عندما نساعد بعضنا.", "شكراً يا صديقي!"),
        ],
    },
]

EN_STORIES = [
    {
        "title": "Mimi and the Cake",
        "scenes": [
            ("Mimi entered the kitchen looking for a tasty treat.", "Mission begins!"),
            ("She spotted a little cake on a high shelf.", "A lovely cake!"),
            ("She tried to reach it but could not.", "What can I do?"),
            ("Zizo brought a small box to help.", "Great idea!"),
            ("They reached the cake and shared it.", "Let's share!"),
            ("They learned that teamwork makes things easier.", "Teamwork!"),
        ],
    },
    {
        "title": "The Missing Ball",
        "scenes": [
            ("Mimi played with her ball in the garden.", "Play time!"),
            ("The ball bounced over a small fence.", "Where did it go?"),
            ("Mimi searched all around.", "I will find it!"),
            ("Zizo helped, and they found it near a tree.", "We found it!"),
            ("The friends started playing again.", "Let's play!"),
            ("Mimi learned that asking for help is okay.", "Friends help!"),
        ],
    },
    {
        "title": "The Bubble Machine",
        "scenes": [
            ("Mimi found a machine that made giant bubbles.", "Pretty bubbles!"),
            ("The garden filled with shiny bubbles.", "Wow!"),
            ("Mimi tried to catch a giant bubble.", "Catch it!"),
            ("Zizo joined in and laughed.", "So fun!"),
            ("They made tiny and giant bubbles.", "More bubbles!"),
            ("They learned that fun is even better together.", "Together!"),
        ],
    },
]

# =========================
# FONTS
# =========================

def get_font(size, bold=False):
    files = [
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
        if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]

    for f in files:
        if Path(f).exists():
            return ImageFont.truetype(f, size)

    return ImageFont.load_default()

# =========================
# DRAWING
# =========================

def background(scene):
    colors = [
        ((36, 50, 98), (120, 77, 150)),
        ((22, 91, 112), (92, 158, 146)),
        ((108, 61, 103), (212, 139, 118)),
        ((42, 82, 119), (108, 169, 177)),
        ((95, 78, 45), (207, 160, 85)),
        ((48, 93, 73), (139, 171, 105)),
    ]

    a, b = colors[scene % len(colors)]
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)

    for y in range(H):
        t = y / (H - 1)
        c = tuple(
            int(a[k] * (1-t) + b[k] * t)
            for k in range(3)
        )
        d.line((0, y, W, y), fill=c)

    return img

def draw_cat(d, cx, cy, scale=1):
    fur = (248, 178, 91)
    inner = (240, 111, 126)

    def box(x1, y1, x2, y2):
        return (
            int(cx + x1 * scale),
            int(cy + y1 * scale),
            int(cx + x2 * scale),
            int(cy + y2 * scale),
        )

    # Tail
    d.arc(box(100, 100, 350, 400), 180, 500,
          fill=fur, width=int(50*scale))

    # Body
    d.ellipse(box(-180, 40, 180, 370),
              fill=fur, outline="white", width=int(4*scale))

    # Ears
    d.polygon([
        (int(cx-155*scale), int(cy-120*scale)),
        (int(cx-190*scale), int(cy-320*scale)),
        (int(cx-25*scale), int(cy-215*scale))
    ], fill=fur)

    d.polygon([
        (int(cx+155*scale), int(cy-120*scale)),
        (int(cx+190*scale), int(cy-320*scale)),
        (int(cx+25*scale), int(cy-215*scale))
    ], fill=fur)

    d.polygon([
        (int(cx-140*scale), int(cy-170*scale)),
        (int(cx-160*scale), int(cy-270*scale)),
        (int(cx-75*scale), int(cy-220*scale))
    ], fill=inner)

    d.polygon([
        (int(cx+140*scale), int(cy-170*scale)),
        (int(cx+160*scale), int(cy-270*scale)),
        (int(cx+75*scale), int(cy-220*scale))
    ], fill=inner)

    # Head
    d.ellipse(box(-220, -270, 220, 175),
              fill=fur, outline="white", width=int(4*scale))

    # Eyes
    ey = cy - 55*scale

    for ex in (cx-90*scale, cx+90*scale):
        d.ellipse(
            (int(ex-24*scale), int(ey-25*scale),
             int(ex+24*scale), int(ey+35*scale)),
            fill=(25, 32, 48)
        )

    # Nose
    d.polygon([
        (int(cx-23*scale), int(cy+5*scale)),
        (int(cx+23*scale), int(cy+5*scale)),
        (int(cx), int(cy+32*scale))
    ], fill=(245, 125, 145))

    # Smile
    d.arc(box(-55, 25, 55, 105), 10, 170,
          fill=(55, 35, 45), width=int(7*scale))

    # Whiskers
    for side in (-1, 1):
        for j in range(3):
            yy = cy + 25*scale + j*27*scale
            d.line(
                (int(cx+side*115*scale), int(yy),
                 int(cx+side*200*scale), int(yy-15*scale)),
                fill="white", width=int(4*scale)
            )

    # Collar
    d.arc(box(-135, 125, 135, 245), 15, 165,
          fill=(240, 111, 126), width=int(18*scale))

def centered_text(d, text, y, font, color="white"):
    try:
        d.text(
            (W//2, y), text,
            font=font, fill=color,
            anchor="mm",
            direction="rtl" if IS_AR else "ltr"
        )
    except Exception:
        d.text(
            (W//2, y), text,
            font=font, fill=color,
            anchor="mm"
        )

def make_scene(index, title, caption):
    img = background(index)
    d = ImageDraw.Draw(img)

    # Decorations
    for j in range(18):
        x = (j*173 + index*91) % W
        y = (j*257 + 150) % 1100
        r = 8 + (j % 4)*5
        d.ellipse(
            (x-r, y-r, x+r, y+r),
            fill=(255, 255, 255)
        )

    # Title card
    d.rounded_rectangle(
        (55, 80, W-55, 340),
        radius=48,
        fill=(18, 28, 55),
        outline="white",
        width=4
    )

    centered_text(d, title, 210, get_font(52, True))

    # Character
    draw_cat(d, W//2, 1030, 1.35)

    # Caption panel
    d.rounded_rectangle(
        (55, 1500, W-55, 1835),
        radius=50,
        fill=(18, 28, 55),
        outline="white",
        width=4
    )

    centered_text(d, caption, 1665, get_font(58, True))

    centered_text(
        d, "MIMI & ZIZO • CAT STORIES",
        1870, get_font(24, True)
    )

    return img

# =========================
# VOICE
# =========================

def voice_settings():
    if IS_AR:
        voice = "ar"
    else:
        voice = "en-us"

    speed = "155"

    if VOICE == "male":
        speed = "145"

    return voice, speed

def make_audio(text, path):
    voice, speed = voice_settings()

    subprocess.run(
        [
            "espeak-ng",
            "-v", voice,
            "-s", speed,
            "-w", str(path),
            text
        ],
        check=True
    )

# =========================
# VIDEO
# =========================

def run_ffmpeg(cmd):
    subprocess.run(cmd, check=True)

def main():
    stories = AR_STORIES if IS_AR else EN_STORIES
    story = random.choice(stories)

    title = TOPIC if TOPIC else story["title"]
    title = title[:90]

    parts = []

    print("Starting video...")
    print("Language:", LANG)
    print("Story:", title)

    for i, (narration, caption) in enumerate(story["scenes"]):
        print("Creating scene", i+1)

        png = WORK / f"scene_{i+1}.png"
        wav = WORK / f"audio_{i+1}.wav"
        mp4 = WORK / f"segment_{i+1}.mp4"

        make_scene(i, title, caption).save(png)

        make_audio(narration, wav)

        run_ffmpeg([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1",
            "-i", str(png),
            "-i", str(wav),
            "-t", str(SCENE_SECONDS),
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

    run_ffmpeg([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat),
        "-c", "copy",
        "-movflags", "+faststart",
        str(final)
    ])

    print("VIDEO_READY:", final)
    print("DURATION:", len(parts) * SCENE_SECONDS)
    print("SUCCESS")

if __name__ == "__main__":
    main()
