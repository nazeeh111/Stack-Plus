"""Render a minimal editable lower third to ProRes 4444 with alpha."""
import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("font", type=Path, help="Licensed font available in your environment")
    parser.add_argument("output", type=Path, help="Destination .mov")
    parser.add_argument("--title", default="Harbor Operations")
    parser.add_argument("--subtitle", default="SHIFT BRIEF")
    parser.add_argument("--stack", action="store_true", help="Use Stack+'s installed FFmpeg")
    args = parser.parse_args()
    destination = args.output.resolve()

    # Geometry is authored entirely in this filtergraph. Label files keep
    # editable text separate from FFmpeg filter escaping.
    filtergraph = (
        "[0:v]format=rgba,drawbox=x=0:y=0:w=8:h=94:color=0x41E4C0:t=fill:replace=1,"
        "drawtext=fontfile=title.ttf:textfile=title.txt:fontsize=34:fontcolor=white:x=25:y=13:expansion=none,"
        "drawtext=fontfile=title.ttf:textfile=subtitle.txt:fontsize=21:fontcolor=0xA6DCD4:x=25:y=57:expansion=none,"
        "fade=t=in:st=0.25:d=0.5:alpha=1,fade=t=out:st=2.25:d=0.5:alpha=1[plate];"
        "[1:v]format=rgba[canvas];"
        "[canvas][plate]overlay=x='66+24*min(max((0.75-t)/0.5,0),1)':y=236:format=rgb,"
        "format=yuva444p10le"
    )

    launcher = ["stack+", "media", "ffmpeg"] if args.stack else ["ffmpeg"]
    with TemporaryDirectory(prefix=".lower-third-", dir=destination.parent) as staging:
        staging = Path(staging)
        shutil.copyfile(args.font, staging / "title.ttf")
        (staging / "title.txt").write_text(args.title, encoding="utf-8")
        (staging / "subtitle.txt").write_text(args.subtitle, encoding="utf-8")
        subprocess.run([
            *launcher, "-hide_banner", "-v", "error", "-n", "-filter_complex_threads", "1",
            "-f", "lavfi", "-i", "color=c=0x102732:s=365x94:r=24:d=3,format=rgba",
            "-f", "lavfi", "-i", "color=c=black@0:s=640x360:r=24:d=3,format=rgba",
            "-filter_complex", filtergraph, "-an", "-c:v", "prores_ks", "-profile:v", "4444",
            "-pix_fmt", "yuva444p10le", str(destination),
        ], cwd=staging, check=True)


if __name__ == "__main__":
    main()
