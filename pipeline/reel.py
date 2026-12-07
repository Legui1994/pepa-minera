"""Turn a carousel into a vertical Reel (1080x1920), at 0 credits.

Each slide sits on a blurred copy of itself, a bit above center so Instagram's
caption and buttons don't cover it. Time per slide follows how much text it
has, so people can read it. No music: add a trending sound in Instagram.

Usage: python3 pipeline/reel.py posts/ID.json publish/ID/ [publish/ID/reel.mp4]
"""
import json
import subprocess
import sys
from pathlib import Path

W, H, FPS, FADE = 1080, 1920, 30, 0.35
SLIDE_H = 1350
TOP = (H - SLIDE_H) // 2 - 60  # leave more room at the bottom for the UI


def words(slide):
    parts = []
    for key in ("kicker", "title", "lead", "value", "sub", "bubble"):
        v = slide.get(key)
        parts += v if isinstance(v, list) else [v] if v else []
    for b in slide.get("bullets", []) + slide.get("events", []):
        parts += [b] if isinstance(b, str) else [str(x) for x in b.values() if isinstance(x, str)]
    return len(" ".join(parts).replace("*", "").split())


def duration(slide, first):
    if first:
        return 2.8  # the hook: short, the text is big
    return round(min(6.0, max(3.0, 1.0 + words(slide) / 5.5)), 2)


def main(post_path, img_dir, out=None):
    post = json.load(open(post_path, encoding="utf-8"))
    img_dir = Path(img_dir)
    out = Path(out or img_dir / "reel.mp4")
    durs = [duration(s, i == 0) for i, s in enumerate(post["slides"])]
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for i, d in enumerate(durs):
        cmd += ["-loop", "1", "-t", str(d + FADE), "-i", str(img_dir / f"{i + 1:02d}.jpg")]
    cmd += ["-f", "lavfi", "-t", "1", "-i", "anullsrc=r=44100:cl=stereo"]
    f = []
    for i in range(len(durs)):
        f.append(
            f"[{i}:v]split[a{i}][b{i}];"
            f"[a{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=40:4,eq=brightness=-0.18[bg{i}];"
            f"[b{i}]scale={W}:{SLIDE_H}[fg{i}];"
            f"[bg{i}][fg{i}]overlay=0:{TOP},fps={FPS},format=yuv420p,setsar=1[v{i}]"
        )
    last, t = "v0", durs[0]
    for i in range(1, len(durs)):
        f.append(f"[{last}][v{i}]xfade=transition=fade:duration={FADE}:offset={t - FADE:.2f}[x{i}]")
        last, t = f"x{i}", t + durs[i] - FADE
    total = t + FADE
    cmd += ["-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", f"{len(durs)}:a",
            "-af", "apad", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium",
            "-crf", "20", "-r", str(FPS), "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"{out}: {total:.1f} s, láminas {durs}")


if __name__ == "__main__":
    main(*sys.argv[1:])
