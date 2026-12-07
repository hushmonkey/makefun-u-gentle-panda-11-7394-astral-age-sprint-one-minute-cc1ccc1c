#!/usr/bin/env python3
"""Astral Age Sprint — original 80s New Age space-magic pilot (60s, vertical).

Draws every frame procedurally with Pillow at 540x960 (scaled to 1080x1920
by ffmpeg), then muxes a soft synth-pad + bell arpeggio soundtrack generated
here with numpy (no borrowed music). Lead character SORA, the
star-priestess in a hooded violet cloak, opens the pilot and returns in the
final shot holding the Astral Key. Scenes: starfield dawn, comet ride,
crystal temple, age-rite ring, star birth, title return.

Run: python3 make_video.py   -> writes video.mp4 in this directory.
Then build keyframes.jpg with the exact ffmpeg commands in README.md.
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 540, 960
FPS = 24
DUR = 60.0
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(OUT_DIR, "frames_tmp")
os.makedirs(FRAMES, exist_ok=True)

rng = np.random.default_rng(7394)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 2.4), rng.uniform(0, 6.28)) for _ in range(260)]
DUST = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3)) for _ in range(120)]

SERIF = "/usr/share/fonts/opentype/urw-base35/P052-Italic.otf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def lerp(a, b, t):
    return a + (b - a) * t

def ease(t):
    return t * t * (3 - 2 * t)

def vgrad(top, bottom):
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        f = y / max(1, H - 1)
        arr[y, :] = [int(lerp(top[i], bottom[i], f)) for i in range(3)]
    return Image.fromarray(arr, "RGB")

def glow(base, cx, cy, r, color, alpha=120):
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(int(c * alpha / 255) for c in color))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.55))
    return Image.fromarray(np.clip(np.asarray(base).astype(int) + np.asarray(layer).astype(int), 0, 255).astype(np.uint8))

def starfield(img, t, drift=0.0):
    d = ImageDraw.Draw(img)
    for (x, y, r, ph) in STARS:
        tw = 0.55 + 0.45 * math.sin(ph + t * 2.2)
        yy = (y + drift) % H
        c = int(180 * tw) + 40
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(c, c, min(255, c + 30)))
        if r > 1.9:
            d.line([x - r * 4, yy, x + r * 4, yy], fill=(c // 2, c // 2, c // 2 + 20))
            d.line([x, yy - r * 4, x, yy + r * 4], fill=(c // 2, c // 2, c // 2 + 20))
    for (x, y, r) in DUST:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(90, 70, 140))

def planet(img, cx, cy, r, c1, c2, ring=False):
    d = ImageDraw.Draw(img)
    for i in range(r, 0, -1):
        f = i / r
        col = tuple(int(lerp(c2[j], c1[j], f)) for j in range(3))
        d.ellipse([cx - i, cy - i * 0.92, cx + i, cy + i * 0.92], fill=col)
    d.ellipse([cx - r * 0.45, cy - r * 0.55, cx - r * 0.1, cy - r * 0.25], fill=tuple(min(255, c + 35) for c in c1))
    if ring:
        d.arc([cx - r * 1.7, cy - r * 0.55, cx + r * 1.7, cy + r * 0.55], 0, 180, fill=(230, 200, 255), width=5)
        d.arc([cx - r * 1.7, cy - r * 0.55, cx + r * 1.7, cy + r * 0.55], 180, 360, fill=(170, 130, 220), width=3)

def sora(img, cx, cy, s, pose_t, staff=True):
    """Hooded star-priestess: violet cloak, gold circlet, glowing staff orb."""
    d = ImageDraw.Draw(img)
    bob = math.sin(pose_t * 1.6) * 4 * s
    cy += bob
    # cloak (tapered robe)
    d.polygon([(cx - 52*s, cy + 150*s), (cx - 30*s, cy - 30*s), (cx + 30*s, cy - 30*s), (cx + 52*s, cy + 150*s)], fill=(72, 44, 128))
    d.polygon([(cx - 52*s, cy + 150*s), (cx - 30*s, cy - 30*s), (cx, cy - 30*s), (cx, cy + 150*s)], fill=(96, 62, 166))
    # gold hem + belt
    d.rectangle([cx - 50*s, cy + 138*s, cx + 50*s, cy + 150*s], fill=(212, 175, 55))
    d.rectangle([cx - 32*s, cy + 38*s, cx + 32*s, cy + 50*s], fill=(212, 175, 55))
    # hood + face shadow with warm glow
    d.ellipse([cx - 34*s, cy - 78*s, cx + 34*s, cy - 8*s], fill=(52, 32, 96))
    d.ellipse([cx - 20*s, cy - 62*s, cx + 20*s, cy - 18*s], fill=(238, 196, 160))
    d.ellipse([cx - 20*s, cy - 62*s, cx + 20*s, cy - 30*s], fill=(72, 44, 128))  # hood shadow over brow
    # circlet gem
    d.ellipse([cx - 6*s, cy - 52*s, cx + 6*s, cy - 40*s], fill=(255, 210, 90))
    # eyes (soft, closed-serene to open)
    d.arc([cx - 12*s, cy - 36*s, cx - 4*s, cy - 28*s], 180, 360, fill=(40, 26, 60), width=max(1, int(2*s)))
    d.arc([cx + 4*s, cy - 36*s, cx + 12*s, cy - 28*s], 180, 360, fill=(40, 26, 60), width=max(1, int(2*s)))
    # staff with star orb
    if staff:
        sx, sy = cx + 62*s, cy + 120*s
        d.line([sx, sy, sx + 14*s, cy - 80*s], fill=(140, 100, 60), width=max(2, int(5*s)))
        d.ellipse([sx + 2*s, cy - 104*s, sx + 26*s, cy - 80*s], fill=(255, 220, 120))
        d.ellipse([sx + 8*s, cy - 98*s, sx + 20*s, cy - 86*s], fill=(255, 245, 200))

def crystal(img, cx, base_y, hgt, hue_shift=0):
    d = ImageDraw.Draw(img)
    cols = [(150, 110, 255), (110, 220, 255), (255, 160, 220)]
    c = cols[hue_shift % 3]
    d.polygon([(cx - hgt*0.22, base_y), (cx, base_y - hgt), (cx + hgt*0.22, base_y)], fill=c)
    d.polygon([(cx, base_y - hgt), (cx + hgt*0.22, base_y), (cx, base_y)], fill=tuple(max(0, v-50) for v in c))
    d.line([cx, base_y - hgt, cx, base_y], fill=(255, 255, 255), width=2)

def frame_at(t):
    # scene routing, 10s each: 0 dawn-open, 1 comet, 2 temple, 3 ring rite,
    # 4 star birth, 5 title return (same Sora as opening)
    scene = min(5, int(t // 10))
    lt = (t % 10) / 10.0
    tops = [(18, 10, 48), (10, 8, 40), (26, 14, 58), (14, 10, 44), (36, 16, 66), (18, 10, 48)]
    bots = [(88, 52, 132), (60, 36, 100), (110, 60, 140), (80, 48, 120), (150, 80, 150), (88, 52, 132)]
    img = vgrad(tops[scene], bots[scene])
    drift = t * (6 if scene == 1 else 1.2)
    starfield(img, t, drift)
    d = ImageDraw.Draw(img)
    if scene == 0:
        # A: opening — Sora on a crystal ledge, planet looming, title card beat
        planet(img, 400, 210, 110, (150, 110, 220), (60, 40, 110), ring=True)
        img = glow(img, 400, 210, 130, (160, 120, 255), 70)
        d = ImageDraw.Draw(img)
        for i, (cx, hh) in enumerate([(70, 180), (130, 260), (430, 220), (490, 150)]):
            crystal(img, cx, 880, hh, i)
        sora(img, 270, 560, 1.15, t)
        d.text((270, 150), "A S T R A L   A G E", font=font(SERIF, 34), fill=(255, 240, 200), anchor="mm")
        d.text((270, 812), "one minute of star magic", font=font(SERIF, 22), fill=(220, 200, 255), anchor="mm")
    elif scene == 1:
        # B: comet ride — Sora surfing a comet tail across the frame
        img = glow(img, 270, 430, 180, (120, 180, 255), 60)
        d = ImageDraw.Draw(img)
        prog = ease(lt)
        hx = lerp(60, 480, prog); hy = 430 - math.sin(lt * math.pi) * 130
        for k in range(46, 0, -1):
            tx = hx - k * 9; ty = hy + k * 2.2 + math.sin(k * 0.4 + t * 3) * 4
            r = max(1, 16 - k * 0.3)
            col = (int(lerp(120, 255, k/46)), int(lerp(180, 220, k/46)), 255)
            d.ellipse([tx-r, ty-r, tx+r, ty+r], fill=col)
        d.ellipse([hx-26, hy-26, hx+26, hy+26], fill=(200, 235, 255))
        sora(img, hx, hy - 120, 0.8, t, staff=False)
        d.text((270, 820), "ride the comet home", font=font(SERIF, 24), fill=(200, 230, 255), anchor="mm")
    elif scene == 2:
        # C: crystal temple interior
        planet(img, 270, 250, 64, (255, 170, 200), (140, 60, 110))
        img = glow(img, 270, 250, 110, (255, 170, 210), 80)
        d = ImageDraw.Draw(img)
        for i, cx in enumerate([60, 135, 210, 330, 405, 480]):
            crystal(img, cx, 900, 300 - abs(i - 2.5) * 40, i)
        for cx in (110, 270, 430):
            d.polygon([(cx-16, 700), (cx, 600), (cx+16, 700)], fill=(255, 215, 110))
        sora(img, 270, 540, 1.0, t)
        d.text((270, 830), "the temple of first light", font=font(SERIF, 24), fill=(255, 220, 180), anchor="mm")
    elif scene == 3:
        # D: age-rite — ring of seven standing stones, Sora center, light rising
        cx, cy, R = 270, 470, 190
        for k in range(7):
            a = 2 * math.pi * k / 7 - math.pi / 2
            sx, sy = cx + R * math.cos(a), cy + R * math.sin(a) * 0.62
            d.polygon([(sx-18, sy+58), (sx-8, sy-58), (sx+8, sy-58), (sx+18, sy+58)], fill=(120, 130, 170))
            d.ellipse([sx-6, sy-66, sx+6, sy-54], fill=(255, 225, 150))
        d.arc([cx-R-24, cy-R*0.62-24, cx+R+24, cy+R*0.62+24], 0, 360, fill=(212, 175, 55), width=4)
        img = glow(img, cx, cy, 150, (255, 210, 110), int(50 + 50 * lt))
        d = ImageDraw.Draw(img)
        sora(img, cx, cy - 30, 1.05, t)
        d.text((270, 850), "the age rite", font=font(SERIF, 26), fill=(255, 235, 190), anchor="mm")
    elif scene == 4:
        # E: star birth — new star flares above open hands, stardust rain
        img = glow(img, 270, 360, int(90 + 130 * ease(lt)), (255, 200, 255), 110)
        d = ImageDraw.Draw(img)
        sy = 360 - 40 * math.sin(lt * math.pi)
        for dx, dy, ln in [(0,-70,70),(0,70,70),(-70,0,70),(70,0,70)]:
            d.line([270+dx, sy+dy, 270+dx*0.25, sy+dy*0.25], fill=(255, 240, 200), width=4)
        d.ellipse([270-26, sy-26, 270+26, sy+26], fill=(255, 250, 225))
        for (x, y, r) in DUST[:60]:
            yy = (y + t * 60) % H
            d.ellipse([x-r, yy-r, x+r, yy+r], fill=(230, 190, 255))
        sora(img, 270, 620, 1.1, t)
        d.text((270, 860), "a star is born", font=font(SERIF, 26), fill=(255, 225, 255), anchor="mm")
    else:
        # F: return — same Sora, dawn, holding the Astral Key; series title
        planet(img, 130, 200, 74, (140, 200, 255), (52, 70, 130), ring=True)
        img2 = glow(img, 270, 520, 170, (255, 170, 220), 60)
        img = img2
        d = ImageDraw.Draw(img)
        # Astral Key: gold ring + star teeth, raised beside Sora
        kx, ky = 405, 430
        d.ellipse([kx-22, ky-34, kx+22, ky+10], outline=(255, 215, 110), width=7)
        d.line([kx, ky+10, kx, ky+84], fill=(255, 215, 110), width=8)
        d.line([kx, ky+52, kx+26, ky+52], fill=(255, 215, 110), width=7)
        d.line([kx, ky+74, kx+22, ky+74], fill=(255, 215, 110), width=7)
        img = glow(img, kx, ky + 20, 60, (255, 210, 110), 90)
        d = ImageDraw.Draw(img)
        sora(img, 240, 540, 1.2, t)
        d.text((270, 150), "A S T R A L   A G E", font=font(SERIF, 36), fill=(255, 240, 200), anchor="mm")
        d.text((270, 195), "S E R I E S   O N E", font=font(SANS, 17), fill=(190, 220, 255), anchor="mm")
        d.text((270, 860), "the key turns · to be continued", font=font(SERIF, 22), fill=(255, 220, 190), anchor="mm")
    # gentle 80s soft focus + vignette
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W*0.35, -H*0.25, W*1.35, H*1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90))
    dark = Image.new("RGB", (W, H), (8, 6, 20))
    img = Image.composite(img, dark, vig)
    return img

def synth_wav(path):
    sr = 44100
    n = int(DUR * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    # chord pads (Amaj7 – F#m7 – Dmaj7 – E7, soft detuned sines, slow swell)
    chords = [[110.0, 164.81, 207.65, 246.94], [92.5, 138.59, 164.81, 220.0],
              [73.42, 110.0, 146.83, 185.0], [82.41, 123.47, 164.81, 207.65]]
    seg = DUR / 4
    for i, ch in enumerate(chords):
        s0, s1 = int(i * seg * sr), int((i + 1) * seg * sr)
        env = np.sin(np.pi * np.linspace(0, 1, s1 - s0)) ** 1.5
        for f in ch:
            out[s0:s1] += (np.sin(2*np.pi*f*t[s0:s1]) + 0.5*np.sin(2*np.pi*f*1.003*t[s0:s1])
                           + 0.25*np.sin(2*np.pi*f*2*t[s0:s1])) * env * 0.06
    # bell arpeggio pentatonic sparkle every 2s, quieter under pads
    scale = [440.0, 523.25, 659.25, 783.99, 880.0, 1046.5]
    for k in range(30):
        f = scale[k % len(scale)]
        s0 = int(k * 2.0 * sr)
        s1 = min(n, s0 + int(1.8 * sr))
        tt = np.arange(s1 - s0) / sr
        out[s0:s1] += np.sin(2*np.pi*f*tt) * np.exp(-tt*2.2) * 0.10
        out[s0:s1] += np.sin(2*np.pi*f*2.76*tt) * np.exp(-tt*4.0) * 0.03
    out = np.clip(out, -1, 1)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

def main():
    total = int(DUR * FPS)
    for i in range(total):
        t = i / FPS
        frame_at(t).save(os.path.join(FRAMES, f"f{i:05d}.png"))
        if i % 120 == 0:
            print(f"frame {i}/{total}", flush=True)
    wav = os.path.join(OUT_DIR, "sound_tmp.wav")
    synth_wav(wav)
    video = os.path.join(OUT_DIR, "video.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
           "-f", "lavfi", "-i", f"anullsrc=channel_layout=mono:sample_rate=44100", "-i", wav,
           "-map", "0:v", "-map", "2:a", "-vf", "scale=1080:1920:flags=lanczos",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "19",
           "-c:a", "aac", "-b:a", "128k", "-shortest", video]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)
    print("wrote", video)

if __name__ == "__main__":
    main()
