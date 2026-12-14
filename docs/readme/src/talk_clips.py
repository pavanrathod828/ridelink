"""Cut the trailer's clips and the poster's frame from the class presentation recording.

    python docs/readme/src/talk_clips.py RECORDING.mp4 TRAILER_ASSETS POSTER_ASSETS

Needs ffmpeg on PATH (or FFMPEG=/path). Called by scripts/render_readme_media.sh. Every cut sits in a real pause.
The original voices are kept; each clip only gets the same loudness (-16 LUFS) so nobody is louder than the next.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
SLIDE = "crop=1664:936:0:90"               # the recording is 1664x1080 with a black band above and below the slide
POSTER_AT = 1008

CLIPS = [                                  # start, end (seconds into the trimmed recording), speaker, topic
    (0.45, 10.55, "Aryan Lakhani", "Road network"),
    (395.05, 409.70, "An (James) Nguyen", "Matching algorithms"),
    (545.30, 555.12, "Varshal Shingala", "Stability and incentives"),
    (756.60, 766.66, "Fensi Aghera", "Live demo"),
    (1004.50, 1013.92, "Tejas Diyora", "Testing and results"),
    (1181.10, 1195.10, "Pavan Rathod", "Wrap-up"),
]


def ffmpeg(*args: str) -> str:
    return subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-y", *args], check=True, capture_output=True, text=True).stderr


def main() -> None:
    recording, trailer, poster = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    for i, (start, end, *_) in enumerate(CLIPS):
        cut = ["-ss", f"{start}", "-t", f"{end - start:.2f}", "-i", recording]
        ffmpeg(*cut, "-an", "-vf", SLIDE, "-c:v", "libx264", "-crf", "12", "-g", "25", "-pix_fmt", "yuv420p", str(trailer / f"clip{i}.mp4"))
        log = ffmpeg(*cut, "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-")
        m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
        ffmpeg(*cut, "-vn", "-ar", "48000", "-af",
               f"loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
               f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},"
               f"afade=t=in:d=0.12,afade=t=out:st={end - start - 0.2:.2f}:d=0.2", str(trailer / f"clip{i}.wav"))
    clips = [dict(length=round(end - start, 2), name=name, topic=topic) for start, end, name, topic in CLIPS]
    (trailer / "talk.js").write_text(f"window.TALK = {json.dumps(clips, ensure_ascii=False)};\n")
    ffmpeg("-ss", str(POSTER_AT), "-i", recording, "-frames:v", "1", "-vf", SLIDE, str(poster / "slide.png"))
    (poster / "talk.js").write_text((trailer / "talk.js").read_text())
    print(f"talk clips: {len(CLIPS)} clips, {sum(c['length'] for c in clips):.1f} s")


if __name__ == "__main__":
    main()
