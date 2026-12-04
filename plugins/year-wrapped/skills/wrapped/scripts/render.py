#!/usr/bin/env python3
"""Render a Claude Wrapped deck.

  render.py carousel --deck wrapped.json --out DIR [--theme ember]
  render.py stories  --deck wrapped.json --out DIR [--theme ember]
                     [--footage clip.mp4] [--seconds 6] [--fps 30]
                     [--intro photo.jpg --intro-text "My 2026|with Claude"
                      --intro-focus 0.5,0.5]

carousel: 1080x1350 PNGs, one per slide (Instagram 4:5 feed post).
stories : 1080x1920 MP4s, one per slide, plus wrapped-full.mp4 with all of them.
          With --footage the slides become cards laid over the clip.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import Theme  # noqa: E402
from graphics import bands_for  # noqa: E402
from intro import Intro  # noqa: E402
from slides import ANIM_END, SlideRenderer, surface_for  # noqa: E402

CAROUSEL = (1080, 1350)
STORY = (1080, 1920)


def load(args):
    with open(args.deck) as f:
        deck = json.load(f)
    theme = Theme(args.theme or deck.get("theme") or "bold")
    os.makedirs(args.out, exist_ok=True)
    return deck, theme


def make_bands(deck, theme, index, rects):
    if theme.graphics != "bands":
        return []
    return bands_for(index, rects, surface_for(theme, deck["slides"][index], index))


def carousel(args):
    deck, theme = load(args)
    w, h = CAROUSEL
    band_h = 210 if theme.graphics == "bands" else 0
    box = (84, 96, w - 84, h - 84 - band_h + (24 if band_h else 0))
    for i in range(len(deck["slides"])):
        img = SlideRenderer(deck, i, theme, CAROUSEL, box).frame(None)
        for band in make_bands(deck, theme, i, [((0, h - band_h, w, h), 1, "bottom")]):
            band.paste(img, None)
        path = os.path.join(args.out, "slide-%02d.png" % (i + 1))
        img.convert("RGB").save(path)
        print(path)


def story_box(theme, card):
    s = theme.safe
    x0, y0 = s["left"], s["top"]
    x1, y1 = STORY[0] - s["right"], STORY[1] - s["bottom"]
    if card:  # lower part of the safe area, so the face above stays clear
        y0 = y1 - 860
    return (x0, y0, x1, y1)


def is_hdr(path):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=color_transfer", "-of", "csv=p=0", path],
            capture_output=True, text=True).stdout.strip()
    except Exception:
        return False
    return out in ("arib-std-b67", "smpte2084")


def footage_seconds(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def ffmpeg_cmd(args, out_path, offset):
    w, h = STORY
    raw = ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", "%dx%d" % (w, h),
           "-r", str(args.fps), "-i", "-"]
    silent = ["-f", "lavfi", "-t", str(args.seconds), "-i",
              "anullsrc=channel_layout=stereo:sample_rate=44100"]
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
           "-r", str(args.fps), "-c:a", "aac", "-b:a", "128k", "-t", str(args.seconds),
           "-movflags", "+faststart", out_path]
    if args.footage:
        fc = ("[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,fps=%d[bg];"
              "[bg][1:v]overlay=0:0:format=auto[v]" % (w, h, w, h, args.fps))
        return (["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1",
                 "-ss", "%.2f" % offset, "-i", args.footage] + raw + silent +
                ["-filter_complex", fc, "-map", "[v]", "-map", "2:a"] + enc)
    return (["ffmpeg", "-y", "-loglevel", "error"] + raw + silent +
            ["-map", "0:v", "-map", "1:a"] + enc)


def render_intro(args, deck, theme):
    """story-00.mp4: the person's photo with a hook line, before the first slide."""
    lines = [l.strip() for l in (args.intro_text or "My %s|with Claude" % deck.get(
        "year", "year")).split("|") if l.strip()]
    fx, fy = [float(v) for v in args.intro_focus.split(",")]
    next_bg = surface_for(theme, deck["slides"][0], 0)["bg"]
    intro = Intro(args.intro, lines, theme, STORY, next_bg, args.intro_seconds, (fx, fy))
    out_path = os.path.join(args.out, "story-00.mp4")
    saved, args.seconds = args.seconds, args.intro_seconds
    footage, args.footage = args.footage, None
    proc = subprocess.Popen(ffmpeg_cmd(args, out_path, 0), stdin=subprocess.PIPE)
    args.seconds, args.footage = saved, footage
    for n in range(int(args.intro_seconds * args.fps)):
        proc.stdin.write(intro.frame(n / float(args.fps)).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed on the intro")
    print(out_path)
    return out_path


def stories(args):
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is not installed. Install it (brew install ffmpeg) and rerun.")
    deck, theme = load(args)
    card = bool(args.footage)
    clip_len = 0.0
    if card:
        if is_hdr(args.footage):
            print("WARNING: the footage is HDR (iPhone HLG/PQ). Convert it to SDR first or "
                  "faces will look washed out. See SKILL.md, 'Footage'.", file=sys.stderr)
        clip_len = footage_seconds(args.footage)
    box = story_box(theme, card)
    frames = int(args.seconds * args.fps)
    paths = []
    if args.intro:
        paths.append(render_intro(args, deck, theme))
    for i in range(len(deck["slides"])):
        r = SlideRenderer(deck, i, theme, STORY, box, card=card)
        out_path = os.path.join(args.out, "story-%02d.mp4" % (i + 1))
        offset = (i * args.seconds) % clip_len if clip_len > args.seconds else 0.0
        proc = subprocess.Popen(ffmpeg_cmd(args, out_path, offset), stdin=subprocess.PIPE)
        # The bands live outside the safe area, where the app's own buttons sit.
        s = theme.safe
        bands = [] if card else make_bands(deck, theme, i, [
            ((0, 0, STORY[0], s["top"] - 60), -1, "top"),
            ((0, STORY[1] - s["bottom"] + 60, STORY[0], STORY[1]), 1, "bottom")])
        held = held_bytes = None
        for n in range(frames):
            t = n / float(args.fps)
            if t <= ANIM_END or held is None:
                held = r.frame(t)
                held_bytes = None if bands else held.tobytes()
            if bands:
                img = held.copy()
                for band in bands:
                    band.paste(img, t)
                proc.stdin.write(img.tobytes())
            else:
                proc.stdin.write(held_bytes)
        proc.stdin.close()
        if proc.wait() != 0:
            raise SystemExit("ffmpeg failed on slide %d" % (i + 1))
        paths.append(out_path)
        print(out_path)
    listing = os.path.join(args.out, "concat.txt")
    with open(listing, "w") as f:
        for p in paths:
            f.write("file '%s'\n" % os.path.abspath(p).replace("'", "'\\''"))
    full = os.path.join(args.out, "wrapped-full.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", listing, "-c", "copy", "-movflags", "+faststart", full], check=True)
    os.remove(listing)
    print(full)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("carousel", "stories"):
        p = sub.add_parser(name)
        p.add_argument("--deck", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--theme")
        if name == "stories":
            p.add_argument("--footage")
            p.add_argument("--seconds", type=float, default=6.0)
            p.add_argument("--fps", type=int, default=30)
            p.add_argument("--intro", help="a photo to open on, full screen")
            p.add_argument("--intro-text", help="hook lines, split with |")
            p.add_argument("--intro-focus", default="0.5,0.5",
                           help="x,y of the face in the photo, 0..1 each")
            p.add_argument("--intro-seconds", type=float, default=2.6)
    args = ap.parse_args()
    (carousel if args.cmd == "carousel" else stories)(args)


if __name__ == "__main__":
    main()
