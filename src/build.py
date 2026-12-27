#!/usr/bin/env python3
"""Fit the water-only clip to the screen and bleed it into the seal like wet ink."""
import subprocess
import numpy as np

W, H, FPS = 2256, 1504, 24
BLEED, SPREAD, HOLD = 8.3, 2.9, 1.0        # seconds: start, length, seal at rest
FIT = f"crop=960:640:0:40,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5"


def noise(seed, first, octaves):
    r = np.random.default_rng(seed)
    out, amp = np.zeros((H, W), np.float32), 1.0
    for o in range(octaves):
        gw, gh = first * 3 * 2 ** o, first * 2 * 2 ** o
        g = r.random((gh + 2, gw + 2)).astype(np.float32)
        y, x = np.linspace(0, gh, H, False), np.linspace(0, gw, W, False)
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = (y - yi).astype(np.float32), (x - xi).astype(np.float32)
        fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
        top = g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx
        low = g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx
        out += amp * (top * (1 - fy) + low * fy)
        amp *= .55
    return (out - out.min()) / np.ptp(out)


def raw(args):
    return subprocess.Popen(["ffmpeg", "-loglevel", "error", *args, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)


seal = np.frombuffer(raw(["-i", "ink-end.webp", "-vf",
    f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"]).communicate()[0],
    np.uint8).reshape(H, W, 3).astype(np.float32)
paper = 1 + (noise(5, 90, 3) - .5)[..., None] * .13
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# Sink the bare paper around the seal into indigo, leaving the seal the brightest thing on screen.
lum = seal.mean(-1, keepdims=True)
dim = 6 + .27 * (.7 * lum * np.array([.70, .98, 1.32], np.float32) + .3 * seal)
edge = np.clip((np.hypot(xx - W * .5, yy - H * .47) / W - .23) / .15, 0, 1)[..., None]
seal = seal * (1 - edge) + dim * edge
reach = np.hypot(xx - W * .30, yy - H * .18) / np.hypot(W * .70, H * .82)     # spreads from the whirlpool
field = .5 * reach + .5 * noise(11, 3, 7)
field = (field - field.min()) / np.ptp(field)

# The last seconds play at half speed, so the whirlpool is still turning as it dissolves.
src = raw(["-i", "ink-motion.mp4", "-an", "-filter_complex",
    f"[0:v]split[a][b];[a]trim=1.2:8.2,setpts=PTS-STARTPTS,fps={FPS}[x];"
    f"[b]trim=8.2,setpts=2*(PTS-STARTPTS),minterpolate=fps={FPS}:mi_mode=mci[y];"
    f"[x][y]concat=n=2:v=1,{FIT}"])
out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709",
    "-color_trc", "bt709", "-movflags", "+faststart", "tideseal.mp4"], stdin=subprocess.PIPE)
frame = None
for n in range(int((BLEED + SPREAD + HOLD) * FPS)):
    data = src.stdout.read(W * H * 3)
    if len(data) == W * H * 3:
        frame = np.frombuffer(data, np.uint8).reshape(H, W, 3).astype(np.float32) * paper
    k = (n / FPS - BLEED) / SPREAD
    if k <= 0:
        img = frame
    elif k >= 1:
        img = seal
    else:
        k = k * k * (3 - 2 * k)
        front = k * 1.5 - field
        ink = np.clip(front / .10, 0, 1)[..., None]                 # wet ink arrives first
        show = np.clip((front - .10) / .32, 0, 1)[..., None]        # then the seal surfaces in it
        show = show * show * (3 - 2 * show)
        wet = np.array([9, 14, 30], np.float32)
        img = frame * (1 - ink) + wet * ink
        img = img * (1 - show) + seal * show
    out.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
src.kill()
out.stdin.close()
assert out.wait() == 0
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
    "-i", "-", "-frames:v", "1", "tideseal.png"], stdin=subprocess.PIPE)
p.communicate(np.clip(seal, 0, 255).astype(np.uint8).tobytes())
