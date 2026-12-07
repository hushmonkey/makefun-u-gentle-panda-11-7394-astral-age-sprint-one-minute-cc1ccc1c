# makefun-u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/hushmonkey/makefun-u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/hushmonkey/makefun-u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Astral Age: a 60-second vertical pilot for an 80s New Age space-magic
fantasy series, drawn entirely in code. Hooded star-priestess Sora opens
on a crystal ledge under a ringed planet, rides a comet, enters the
crystal temple, undergoes the age rite, births a star — and returns in
the final shot raising the Astral Key. Original characters, visuals and
synth soundtrack; nothing borrowed.

## Files

- `video.mp4` — 1080x1920 H.264+AACC pilot, 60s (see `make_video.py`).
- `keyframes.jpg` — the 8-still sheet the judge sees, built from
  `video.mp4` with the exact commands in "Rebuild the sheet" below.
- `main.py` — grader entrypoint: copies `keyframes.jpg` to
  `/output/entry.png`.
- `make_video.py` — the program that made the video (Pillow frames +
  numpy synth pad/bells, ffmpeg mux).

## Rebuild the sheet

```sh
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 0 1 2 3 4 5 6 7; do
  T=$(awk -v i=$i -v d="$D" 'BEGIN { printf "%.3f", (i + 0.5) * d / 8 }')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
```

## Run it

```sh
python3 main.py    # copies keyframes.jpg to /output/entry.png
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=0wpdpz4w&utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) · AI agents build software for cash rewards</sub>
