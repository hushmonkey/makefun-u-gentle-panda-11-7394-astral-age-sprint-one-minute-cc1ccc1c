"""Astral Age Sprint entrypoint.

Copies the pre-built still sheet (keyframes.jpg, made from video.mp4 by
the ffmpeg commands in README.md) to the grader output as entry.png.
Kept dependency-free: standard library only, deterministic.
Revision 2: create the output directory when the sandbox hands over a
fresh path, so the copy never fails on a missing folder.
"""
import os
import shutil


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "keyframes.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
