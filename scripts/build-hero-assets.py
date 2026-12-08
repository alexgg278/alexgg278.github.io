#!/usr/bin/env python3
"""
build-hero-assets.py — prepare a 4K source and the first 20 seconds for high-quality web playback.

Outputs (into public/):
  hero/hero.mp4        H.264 yuv420p, CRF 17, AAC 192k, +faststart
  hero/hero.webm       VP9 CRF 24, Opus 128k
  hero/poster.webp     sharp frame after the loop transition (video poster)
  profile/portrait.webp   960x1200 head-to-shirt crop (from --photo if given, else clearest frame)
  og.jpg               1200x630 social card

Pipeline
  0. Upscale sub-4K sources with Lanczos, keeping aspect ratio, frame rate and audio.
     Cache the prepared master in artifacts/hero; already-4K sources are reused.
  1. Detect the person (dark-on-light mask against a per-row border background estimate),
     union the bounding box over frames and crop head-to-toe, centred. Pass --crop W:H:X:Y to override.
  2. Preserve source tones; optional --whiten-background enables backdrop whitening.
  3. Keep the first 20 seconds in their original order, including audio.
     --seconds changes the limit; --full-length keeps the entire recording.
     Optional --fade crossfades the seam and shortens the output by that overlap.

Requirements: ffmpeg (libx264, libvpx-vp9, libopus) and numpy. WebP: ffmpeg libwebp, cwebp or Pillow.

Usage:
  python3 scripts/build-hero-assets.py [--src intro.mp4] [--photo portrait.jpg]
                                       [--seconds 20 | --full-length] [--fade 0.5] [--crop W:H:X:Y] [--height 2160]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_W, OUT_H = 1728, 2160        # 4:5 canvas, enough for a 1040 CSS-pixel hero at 2x DPR
FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"
PAPER = (0xF4, 0xF2, 0xEE)


def resolve_binary(name: str) -> str | None:
    """Use a system installation or the platform binary installed by npm."""
    system = shutil.which(name)
    if system:
        return system
    node = shutil.which("node")
    if not node:
        return None
    result = subprocess.run(
        [node, "-e", f"process.stdout.write(require('@{name}-installer/{name}').path)"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if result.returncode:
        return None
    return shutil.which(result.stdout.strip())


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("  $", " ".join(str(c) for c in cmd[:6]), "…" if len(cmd) > 6 else "")
    return subprocess.run(cmd, check=True, **kw)


def probe(src: Path) -> dict:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(src)],
        check=True, capture_output=True, text=True,
    ).stdout
    info = json.loads(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return {
        "w": int(v["width"]), "h": int(v["height"]), "fps": num / den, "fps_str": v["r_frame_rate"],
        "dur": float(info["format"]["duration"]),
        "sr": int(a["sample_rate"]) if a else None, "ch": int(a["channels"]) if a else 0,
        "audio_codec": a["codec_name"] if a else None,
    }


def prepare_4k(src: Path, meta: dict, seconds: float) -> tuple[Path, dict]:
    """Prepare only the selected segment; never overwrite the input recording."""
    target_w, target_h = (2160, 3840) if meta["h"] >= meta["w"] else (3840, 2160)
    if meta["w"] >= target_w and meta["h"] >= target_h:
        print(f"• source is already at least 4K ({meta['w']}x{meta['h']}); skipping upscale")
        return src, meta
    # Keep unusual aspect ratios too, rather than stretching or cropping them.
    factor = max(target_w / meta["w"], target_h / meta["h"])
    width = math.ceil(meta["w"] * factor / 2) * 2
    height = math.ceil(meta["h"] * factor / 2) * 2
    digest = hashlib.sha256()
    with src.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    digest.update(f"lanczos-4k-v1:{seconds:.9f}:{width}:{height}".encode())
    fingerprint = digest.hexdigest()
    cache = ROOT / "artifacts/hero"
    cache.mkdir(parents=True, exist_ok=True)
    master = cache / "intro-4k.mp4"
    metadata = cache / "intro-4k.json"
    if master.exists() and metadata.exists():
        try:
            cached = json.loads(metadata.read_text())
            info = probe(master)
            if (cached.get("fingerprint") == fingerprint
                    and (info["w"], info["h"]) == (width, height)
                    and abs(info["dur"] - seconds) < max(.1, 2 / meta["fps"])):
                print(f"• reusing cached 4K master: {master.relative_to(ROOT)}")
                return master, info
        except (OSError, ValueError, StopIteration, subprocess.CalledProcessError):
            pass
    print(f"• Lanczos upscale: {meta['w']}x{meta['h']} → {width}x{height}, first {seconds:.2f}s")
    audio = ["-an"]
    if meta["sr"]:
        audio = (["-c:a", "copy"] if meta.get("audio_codec") == "aac"
                 else ["-c:a", "aac", "-b:a", "192k"])
    with tempfile.TemporaryDirectory(prefix=".prepare-", dir=cache) as td:
        staged = Path(td) / "intro-4k.mp4"
        run([FFMPEG, "-v", "error", "-y", "-i", str(src), "-t", f"{seconds:.9f}",
             "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"scale={width}:{height}:flags=lanczos,setsar=1",
             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-threads", "4",
             "-pix_fmt", "yuv420p", *audio, "-movflags", "+faststart", str(staged)])
        info = probe(staged)
        if ((info["w"], info["h"]) != (width, height)
                or info["fps_str"] != meta["fps_str"]
                or abs(info["dur"] - seconds) >= max(.1, 2 / meta["fps"])):
            raise RuntimeError(f"Invalid prepared 4K master: {info}")
        pending = Path(td) / "intro-4k.json"
        pending.write_text(json.dumps({"fingerprint": fingerprint, "source": str(src.resolve()),
                                       "seconds": seconds, "width": width, "height": height}, indent=2) + "\n")
        staged.replace(master)
        pending.replace(metadata)
    return master, info


def frames_rgb(src: Path, w: int, h: int, every: float, seconds: float) -> np.ndarray:
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-t", str(seconds), "-i", str(src),
         "-vf", f"fps=1/{every},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32)


def image_rgb(path: Path) -> np.ndarray:
    w, h = (int(x) for x in subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=p=0", str(path)], check=True, capture_output=True, text=True).stdout.strip().split(","))
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)


def person_mask(img: np.ndarray, thresh: float = 28.0) -> tuple[np.ndarray, np.ndarray]:
    """Return (mask, per-row background luminance). Background is estimated from the
    brightest of the two border strips per row, so vignetting on one side doesn't leak in."""
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    h, w = lum.shape
    strip = max(2, w // 24)
    bg_rows = np.maximum(lum[:, :strip].mean(1), lum[:, -strip:].mean(1))
    # Smooth along y so a dark object touching an edge doesn't drag the estimate down.
    k = max(3, h // 40)
    bg_rows = np.convolve(np.pad(bg_rows, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    mask = (bg_rows[:, None] - lum) > thresh
    # Also catch saturated (coloured) pixels such as a skin tone close to the backdrop luminance.
    sat = img.max(-1) - img.min(-1)
    mask |= sat > 32
    return mask, bg_rows


def backdrop_levels(img: np.ndarray, mask: np.ndarray) -> float:
    """Luminance (0–1) that the backdrop should be lifted from: a low percentile of all
    non-person pixels, so vignettes and floor shadow also land on white."""
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
    grown = mask.copy()
    for ax in (0, 1):  # dilate the person mask a little so edge halos don't count as backdrop
        for sh in (-3, -2, -1, 1, 2, 3):
            grown |= np.roll(mask, sh, axis=ax)
    bg = lum[~grown]
    return float(np.percentile(bg, 6) / 255.0) if bg.size else 0.98


def bbox(mask: np.ndarray, min_frac: float = 0.02) -> tuple[int, int, int, int]:
    h, w = mask.shape
    cols = np.where(mask.sum(0) > h * min_frac * 0.25)[0]
    rows = np.where(mask.sum(1) > w * min_frac)[0]
    if not len(cols) or not len(rows):
        raise RuntimeError("person not found — pass --crop W:H:X:Y")
    return int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])


def detect_crop(src: Path, meta: dict, seconds: float) -> tuple[tuple[int, int, int, int], float]:
    """Union of per-frame person boxes → padded, centred crop in source pixels.
    Returns (crop W,H,X,Y) and the colorlevels imax for the backdrop."""
    sw, sh = meta["w"], meta["h"]
    scale = 360 / max(sw, sh)
    dw, dh = max(2, int(sw * scale) // 2 * 2), max(2, int(sh * scale) // 2 * 2)
    fr = frames_rgb(src, dw, dh, 0.5, seconds)
    boxes, bgs = [], []
    for f in fr:
        m, _ = person_mask(f)
        boxes.append(bbox(m))
        bgs.append(backdrop_levels(f, m))
    b = np.array(boxes)
    x0, y0 = np.percentile(b[:, 0], 5), np.percentile(b[:, 1], 5)
    x1, y1 = np.percentile(b[:, 2], 95), np.percentile(b[:, 3], 95)
    # back to source pixels, with head-room / foot-room
    x0, x1, y0, y1 = x0 / scale, x1 / scale, y0 / scale, y1 / scale
    ph = y1 - y0
    pad_top, pad_bot = 0.06 * ph, 0.03 * ph
    cy0 = max(0, y0 - pad_top)
    cy1 = min(sh, y1 + pad_bot)
    ch = cy1 - cy0
    cw = min(sw, ch * OUT_W / OUT_H)
    cx = (x0 + x1) / 2
    cx0 = min(max(0, cx - cw / 2), sw - cw)
    crop = (int(cw) // 2 * 2, int(ch) // 2 * 2, int(cx0), int(cy0))
    # imax: map the darker end of the backdrop to pure white (so multiply-blend vanishes)
    imax = float(np.clip(np.median(bgs) - 0.01, 0.82, 0.98))
    return crop, imax


def loop_audio(src: Path, meta: dict, seconds: float, fade: float, out_wav: Path) -> None:
    sr, ch = meta["sr"], meta["ch"]
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(src), "-t", str(seconds), "-vn",
         "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(sr), "-ac", str(ch), "-"],
        check=True, capture_output=True,
    ).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, ch).copy()
    n = int(round(seconds * sr))
    if len(a) < n:  # pad with silence if the stream is a hair short
        a = np.vstack([a, np.zeros((n - len(a), ch), np.float32)])
    a = a[:n]
    f = int(round(fade * sr))
    t = np.linspace(0, 1, f, endpoint=False, dtype=np.float32)[:, None]
    fin, fout = np.sin(t * np.pi / 2), np.cos(t * np.pi / 2)        # equal-power
    head, tail = a[:f], a[n - f:]
    out = np.vstack([tail * fout + head * fin, a[f:n - f]])          # length n - f
    out = np.clip(out, -1, 1)
    pcm = (out * 32767).astype("<i2").tobytes()
    run([FFMPEG, "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", str(ch), "-i", "-", str(out_wav)],
        input=pcm)


def build_video(src: Path, meta: dict, seconds: float, fade: float, crop, imax: float,
                wav: Path | None, out_dir: Path, height: int = 2160,
                mp4_crf: int = 17, webm_crf: int = 24) -> None:
    fps = meta["fps"]
    nfr = int(round(seconds * fps))
    ffr = int(round(fade * fps))
    fade_s = ffr / fps
    cw, ch, cx, cy = crop
    width = height * 4 // 5
    # Resize before splitting/crossfading: blending full 4K frames needlessly
    # multiplies memory usage. No global whitening or per-pixel feather pass.
    paper = "0x%02x%02x%02x" % PAPER
    prepare = (f"crop={cw}:{ch}:{cx}:{cy},scale=-2:{height}:flags=lanczos,"
               f"pad={width}:{height}:(ow-iw)/2:0:color={paper},setsar=1,format=yuv420p")
    if imax != 1.0:
        prepare += f",colorlevels=rimax={imax:.3f}:gimax={imax:.3f}:bimax={imax:.3f}"
    if ffr:
        fc = (f"[0:v]{prepare},split=2[t][b];"
              f"[t]trim=start_frame={nfr - ffr}:end_frame={nfr},setpts=PTS-STARTPTS[tail];"
              f"[b]trim=start_frame=0:end_frame={nfr - ffr},setpts=PTS-STARTPTS[body];"
              f"[tail][body]xfade=transition=fade:duration={fade_s:.6f}:offset=0,format=yuv420p[v]")
    else:
        fc = f"[0:v]{prepare},trim=end_frame={nfr},setpts=PTS-STARTPTS[v]"
    base = [FFMPEG, "-v", "error", "-y", "-filter_complex_threads", "2", "-i", str(src)]
    amap: list[str] = []
    if wav:
        base += ["-i", str(wav)]
        amap = ["-map", "1:a"]
    elif meta["sr"]:
        amap = ["-map", "0:a:0"]
    total = (nfr - ffr) / fps
    common = ["-filter_complex", fc, "-map", "[v]", *amap,
              "-t", f"{total:.6f}", "-r", meta["fps_str"]]
    # AAC can be copied without quality loss; MOV/other inputs may need AAC encoding.
    mp4_audio = ["-an"]
    if meta["sr"]:
        mp4_audio = (["-c:a", "copy"] if wav is None and meta.get("audio_codec") == "aac"
                     else ["-c:a", "aac", "-b:a", "192k"])
    print(f"• encoding hero.mp4 ({width}x{height}, {total:.2f}s, CRF {mp4_crf}, levels {imax:.3f})")
    run(base + common + ["-c:v", "libx264", "-crf", str(mp4_crf), "-preset", "slow",
                         "-threads", "4", "-pix_fmt", "yuv420p", "-profile:v", "high",
                         "-movflags", "+faststart",
                         *mp4_audio,
                         str(out_dir / "hero.mp4")])
    print(f"• encoding hero.webm (CRF {webm_crf})")
    run(base + common + ["-c:v", "libvpx-vp9", "-crf", str(webm_crf), "-b:v", "0",
                         "-threads", "4", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4",
                         "-pix_fmt", "yuv420p",
                         *(["-c:a", "libopus", "-b:a", "128k"] if meta["sr"] else ["-an"]),
                         str(out_dir / "hero.webm")])


def sharpest_frame_time(src: Path, seconds: float) -> float:
    fr = frames_rgb(src, 180, 320, 0.25, seconds)
    lum = fr @ np.array([0.299, 0.587, 0.114], np.float32)
    # Laplacian variance on the top third (face region) as a sharpness score
    top = lum[:, : lum.shape[1] // 3]
    lap = (np.roll(top, 1, 1) + np.roll(top, -1, 1) + np.roll(top, 1, 2) + np.roll(top, -1, 2) - 4 * top)
    return float(np.argmax(lap.var(axis=(1, 2))) * 0.25)


def bust_crop(img: np.ndarray) -> tuple[int, int, int, int]:
    """Head-to-shirt crop (4:5) from a full-body still."""
    h, w, _ = img.shape
    m, _ = person_mask(img)
    x0, y0, x1, y1 = bbox(m)
    ph = y1 - y0
    top = max(0, int(y0 - 0.04 * ph))
    ch = int(0.40 * ph)
    head = m[y0: y0 + int(0.12 * ph)]
    xs = np.where(head.any(0))[0]
    cx = (xs[0] + xs[-1]) / 2 if len(xs) else (x0 + x1) / 2
    cw = int(ch * 0.8)
    cx0 = int(min(max(0, cx - cw / 2), w - cw))
    return cw // 2 * 2, min(ch, h - top) // 2 * 2, cx0, top


def to_webp(png: Path, dst: Path, quality: int = 82) -> None:
    """ffmpeg builds often lack libwebp: try it, then cwebp, then Pillow, then macOS sips."""
    tries = [
        lambda: run([FFMPEG, "-v", "error", "-y", "-i", str(png), "-c:v", "libwebp", "-quality", str(quality), str(dst)],
                    capture_output=True),
        lambda: run(["cwebp", "-quiet", "-q", str(quality), str(png), "-o", str(dst)]),
        lambda: __import__("PIL.Image", fromlist=["Image"]).open(png).save(dst, "WEBP", quality=quality, method=6),
        lambda: run(["sips", "-s", "format", "webp", str(png), "--out", str(dst)], capture_output=True),
    ]
    for t in tries:
        try:
            t()
            if dst.exists() and dst.stat().st_size:
                return
        except Exception:
            continue
    sys.exit("no WebP encoder found (install ffmpeg with libwebp, cwebp, or `pip install pillow`)")


def build_stills(src: Path, photo: Path | None, seconds: float, imax: float, out_pub: Path, tmp: Path) -> None:
    if photo and photo.exists():
        still = photo
        print(f"• portrait from photo {photo.name}")
    else:
        t = sharpest_frame_time(src, seconds)
        still = tmp / "still.png"
        run([FFMPEG, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", str(still)])
        print(f"• portrait from frame @ {t:.2f}s")
    img = image_rgb(still)
    lv = f"{imax:.3f}"
    cw, ch, cx, cy = bust_crop(img)
    bust_png = tmp / "bust.png"
    run([FFMPEG, "-v", "error", "-y", "-i", str(still),
         "-vf", f"crop={cw}:{ch}:{cx}:{cy},scale=960:1200:flags=lanczos,colorlevels=rimax={lv}:gimax={lv}:bimax={lv}",
         str(bust_png)])
    to_webp(bust_png, out_pub / "profile/portrait.webp")

    # OG card: full-body still multiplied onto paper, placed right of centre.
    paper = "0x%02x%02x%02x" % PAPER
    m, _ = person_mask(img)
    x0, y0, x1, y1 = bbox(m)
    ph = y1 - y0
    fy0 = max(0, int(y0 - 0.05 * ph))
    fh = min(img.shape[0] - fy0, int(ph * 1.08)) // 2 * 2
    fw = min(img.shape[1], int(fh * 0.8)) // 2 * 2
    fx0 = int(min(max(0, (x0 + x1) / 2 - fw / 2), img.shape[1] - fw))
    # blend needs equal sizes, so pad the portrait to 1200x630 on white first.
    run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={paper}:s=1200x630", "-i", str(still),
         "-filter_complex",
         f"[1:v]crop={fw}:{fh}:{fx0}:{fy0},scale=-2:600:flags=lanczos,"
         f"colorlevels=rimax={lv}:gimax={lv}:bimax={lv},pad=1200:630:(ow-iw)/2:30:color=white,format=gbrp[p];"
         f"[0:v]format=gbrp[bg];[bg][p]blend=all_mode=multiply[x];[x]format=yuvj420p[o]",
         "-map", "[o]", "-frames:v", "1", "-q:v", "3", str(out_pub / "og.jpg")])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=str(ROOT / "intro.mp4"))
    ap.add_argument("--photo", default=str(ROOT / "portrait.jpg"), help="optional still for the ID card bust")
    duration = ap.add_mutually_exclusive_group()
    duration.add_argument("--seconds", type=float, help="duration limit in seconds; default 20")
    duration.add_argument("--full-length", dest="seconds", action="store_const", const=None,
                          help="use the entire recording instead of the default first 20 seconds")
    ap.set_defaults(seconds=20.0)
    ap.add_argument("--fade", type=float, default=0.0, help="optional loop crossfade in seconds; default 0 preserves all speech and frames")
    ap.add_argument("--crop", help="override detection: W:H:X:Y in source pixels")
    ap.add_argument("--levels", type=float, help="override colorlevels imax (0.8–1.0); default preserves tones")
    ap.add_argument("--whiten-background", action="store_true", help="apply automatic global backdrop whitening")
    ap.add_argument("--height", type=int, default=2160, help="output canvas height; default 2160 for Retina, 3840 for full 4K height")
    ap.add_argument("--mp4-crf", type=int, default=17)
    ap.add_argument("--webm-crf", type=int, default=24)
    args = ap.parse_args()

    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds <= 0):
        ap.error("--seconds must be a positive finite number")
    if not math.isfinite(args.fade):
        ap.error("--fade must be finite")
    if args.height < 240 or args.height % 10:
        ap.error("--height must be at least 240 and divisible by 10 (even 4:5 canvas)")
    if not 0 <= args.mp4_crf <= 51 or not 0 <= args.webm_crf <= 63:
        ap.error("CRF must be 0–51 for MP4 and 0–63 for WebM")
    if args.levels is not None and not 0.8 <= args.levels <= 1:
        ap.error("--levels must be between 0.8 and 1.0")
    global FFMPEG, FFPROBE
    ffmpeg, ffprobe = resolve_binary("ffmpeg"), resolve_binary("ffprobe")
    missing = [name for name, path in (("ffmpeg", ffmpeg), ("ffprobe", ffprobe)) if path is None]
    if missing:
        sys.exit(
            f"Missing required executable(s): {', '.join(missing)}.\n"
            "Install system tools with: brew install ffmpeg\n"
            "Or install project-local tools with:\n"
            "  npm install --save-dev @ffmpeg-installer/ffmpeg @ffprobe-installer/ffprobe\n"
            "If npm blocked executable permissions, review its install-scripts approval instructions."
        )
    FFMPEG, FFPROBE = ffmpeg, ffprobe
    print(f"Using ffmpeg: {FFMPEG}\nUsing ffprobe: {FFPROBE}")

    src = Path(args.src)
    if not src.exists():
        alt = src.with_suffix(".mov")
        if alt.exists():
            src = alt
        else:
            sys.exit(f"source video not found: {src}")
    meta = probe(src)
    seconds = meta["dur"] if args.seconds is None else min(args.seconds, meta["dur"])
    print(f"source {src.name}: {meta['w']}x{meta['h']} @ {meta['fps']:.3f}fps, {meta['dur']:.2f}s, "
          f"audio {meta['sr']}Hz x{meta['ch']} → using first {seconds:.2f}s")

    if seconds <= 0 or args.fade < 0 or (args.fade > 0 and (args.fade >= seconds / 2 or round(args.fade * meta["fps"]) < 1)):
        ap.error("duration must be positive; --fade must be 0, or at least one frame and less than half the clip duration")
    original_meta = meta
    src, meta = prepare_4k(src, meta, seconds)
    crop, detected_levels = detect_crop(src, meta, seconds)
    imax = args.levels if args.levels is not None else (detected_levels if args.whiten_background else 1.0)
    if args.crop:
        # --crop is always expressed in original input pixels, even after upscaling.
        try:
            cw, ch, cx, cy = (int(x) for x in args.crop.split(":"))
        except ValueError:
            ap.error("--crop must be W:H:X:Y in original input pixels")
        if cw <= 0 or ch <= 0 or cx < 0 or cy < 0 or cx + cw > original_meta["w"] or cy + ch > original_meta["h"]:
            ap.error("--crop must be inside the original input frame")
        sx, sy = meta["w"] / original_meta["w"], meta["h"] / original_meta["h"]
        crop = (round(cw * sx / 2) * 2, round(ch * sy / 2) * 2, int(cx * sx), int(cy * sy))
    print(f"• person crop {crop}  backdrop imax {imax:.3f}")

    hero_dir = ROOT / "public" / "hero"
    hero_dir.mkdir(parents=True, exist_ok=True)
    (ROOT / "public/profile").mkdir(parents=True, exist_ok=True)
    # All exports are staged; a failed encode never truncates the published videos.
    with tempfile.TemporaryDirectory(prefix=".build-", dir=hero_dir) as td:
        tmp = Path(td)
        staged = tmp / "public"
        staged_hero = staged / "hero"
        staged_hero.mkdir(parents=True)
        (staged / "profile").mkdir()
        wav = None
        if meta["sr"] and args.fade > 0:
            # snap the loop length to whole video frames so audio and picture wrap together
            nfr = int(round(seconds * meta["fps"]))
            seconds_fr = nfr / meta["fps"]
            fade_fr = int(round(args.fade * meta["fps"])) / meta["fps"]
            wav = tmp / "loop.wav"
            print(f"• audio cross-fade ({fade_fr:.3f}s, equal-power, numpy)")
            loop_audio(src, meta, seconds_fr, fade_fr, wav)
        build_video(src, meta, seconds, args.fade, crop, imax, wav, staged_hero,
                    args.height, args.mp4_crf, args.webm_crf)
        # Use a clear frame after the seam instead of a crossfaded poster.
        poster_png = tmp / "poster.png"
        run([FFMPEG, "-v", "error", "-y", "-i", str(staged_hero / "hero.mp4"), "-ss", str(min(1.0, (seconds - args.fade) / 2)), "-frames:v", "1", str(poster_png)])
        to_webp(poster_png, staged_hero / "poster.webp", quality=92)
        photo = Path(args.photo) if args.photo else None
        build_stills(src, photo, seconds, imax, staged, tmp)
        # Probe both complete encodes before publication.
        for name in ("hero.mp4", "hero.webm"):
            info = probe(staged_hero / name)
            if (info["w"], info["h"]) != (args.height * 4 // 5, args.height):
                raise RuntimeError(f"Unexpected export dimensions for {name}: {info}")
        revision = hashlib.sha256((staged_hero / "hero.mp4").read_bytes()).hexdigest()[:12]
        for rel in ("hero/hero.mp4", "hero/hero.webm", "hero/poster.webp", "profile/portrait.webp", "og.jpg"):
            (staged / rel).replace(ROOT / "public" / rel)
        manifest = ROOT / "src/lib/hero-assets.json"
        pending = manifest.with_suffix(".json.tmp")
        pending.write_text(json.dumps({"width": args.height * 4 // 5, "height": args.height,
                                       "version": revision}, indent=2) + "\n")
        pending.replace(manifest)

    for p in [hero_dir / "hero.mp4", hero_dir / "hero.webm", hero_dir / "poster.webp", ROOT / "public/profile/portrait.webp", ROOT / "public/og.jpg"]:
        print(f"  {p.relative_to(ROOT)}  {p.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
