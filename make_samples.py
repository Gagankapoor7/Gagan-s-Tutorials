"""Make placeholder posters and short clips with ffmpeg. Replace them with your own videos."""
import subprocess
from app import BASE, SAMPLES

for title, category, _desc, slug, colour in SAMPLES:
    video = BASE / "static" / "videos" / f"{slug}.mp4"
    poster = BASE / "static" / "posters" / f"{slug}.jpg"
    text = title.replace("?", "\\?").replace(":", "\\:")
    draw = (f"drawtext=text='{text}':fontcolor=white:fontsize=58:x=(w-tw)/2:y=(h-th)/2,"
            f"drawtext=text='{category}':fontcolor=white@0.7:fontsize=32:x=(w-tw)/2:y=h/2+70")
    source = f"color=c={colour}:s=1280x720:d=8"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", source,
                    "-vf", draw, "-pix_fmt", "yuv420p", str(video)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
                    "-frames:v", "1", str(poster)], check=True)
print("Done.")
