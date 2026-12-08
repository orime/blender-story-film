"""Validate a storyboard, invoke Blender, then mux an actual video."""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILTINS = {"snow-river", "snow-forest", "hut-storm"}


def finite(x):
    return type(x) in {int, float} and math.isfinite(x)


def prepare(data, opts):
    fps = data.get("fps", 24)
    width = data.get("width", 1920)
    height = data.get("height", 1080)
    if type(fps) is not int or not 1 <= fps <= 60:
        raise ValueError("fps must be an integer from 1 to 60")
    if any(type(v) is not int or v % 2 or not 64 <= v <= 4096 for v in (width, height)):
        raise ValueError("width and height must be even integers between 64 and 4096")
    original_end = 0.0
    start_f = 1
    captions = []
    shots = []
    if not isinstance(data.get("shots"), list) or not data["shots"]:
        raise ValueError("shots must be a nonempty array")
    for row in data["shots"]:
        sid = row["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", sid) or any(sid == s["id"] for s in shots):
            raise ValueError(f"invalid or duplicate shot ID: {sid!r}")
        if row["preset"] not in BUILTINS and not opts.builder:
            raise ValueError(f"unknown preset {row['preset']!r}; use --builder for a new preset")
        for field in ("camera", "target"):
            v = row[field]
            if len(v) != 2 or any(len(t) != 3 or not all(map(finite, t)) for t in v):
                raise ValueError(f"{sid}: {field} needs two 3D coordinates")
        if any(a == b for a, b in zip(row["camera"], row["target"])):
            raise ValueError(f"{sid}: camera cannot coincide with target")
        lens = row.get("lens", 38)
        if not finite(lens) or not 10 <= lens <= 250:
            raise ValueError(f"{sid}: lens must be 10 to 250 mm")
        seconds = row["duration"]
        if not finite(seconds) or seconds < 1 / fps:
            raise ValueError(f"{sid}: shot too short")
        old_start = original_end
        original_end += seconds
        length = max(1, round(original_end * fps) - round(old_start * fps))
        if opts.smoke:
            length = min(4, length)
        for cue in row.get("captions", []):
            if len(cue) != 3 or not finite(cue[0]) or not finite(cue[1]) or not isinstance(cue[2], str):
                raise ValueError(f"{sid}: caption needs [start, end, text]")
            a, b, text = cue
            if not old_start - 1e-6 <= a < original_end or not b > a or not text.strip() or '\n\n' in text:
                raise ValueError(f"{sid}: invalid or misplaced caption")
            if not opts.smoke:
                a, b = round(a * fps) / fps, round(b * fps) / fps
                if b <= a:
                    raise ValueError(f"{sid}: caption shorter than one output frame")
                captions.append((a, b, text.strip()))
        if opts.smoke and row.get("captions"):
            # A smoke render demonstrates assets and framing; one short cue tests SRT mux.
            captions.append(((start_f - 1) / fps, (start_f + length - 1) / fps, row["captions"][0][2]))
        shots.append(dict(row, frame_start=start_f, frame_end=start_f + length - 1))
        start_f += length
    if opts.preview or opts.smoke:
        limit = 320 if opts.smoke else 640
        scale = min(1.0, limit / width)
        width, height = max(2, round(width * scale / 2) * 2), max(2, round(height * scale / 2) * 2)
    result = dict(title=data.get("title", ""), shots=shots, fps=fps, width=width, height=height,
                  engine=opts.engine, preview=bool(opts.preview or opts.smoke), frames=start_f - 1)
    end = result["frames"] / fps
    for i, (a, b, _) in enumerate(captions):
        if a < 0 or b > end + 1e-8 or (i and a < captions[i - 1][1] - 1e-8):
            raise ValueError("captions must be ordered, non-overlapping and within the film")
    return result, captions


def write_srt(path, cues):
    def stamp(t):
        t = round(t * 1000)
        seconds, ms = divmod(t, 1000)
        minutes, sec = divmod(seconds, 60)
        hours, minute = divmod(minutes, 60)
        return f"{hours:02}:{minute:02}:{sec:02},{ms:03}"
    path.write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n\n" for i, (a,b,text) in enumerate(cues, 1)),
                    encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storyboard", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--blender", default="blender")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--builder", type=Path, help="local Python callback module, trusted code only")
    parser.add_argument("--engine", choices=["eevee", "cycles"], default="eevee")
    parser.add_argument("--subtitles", choices=["soft", "burn", "separate"], default="soft")
    p = parser.add_mutually_exclusive_group()
    p.add_argument("--preview", action="store_true")
    p.add_argument("--smoke", action="store_true")
    opts = parser.parse_args()
    try:
        data = json.loads(opts.storyboard.read_text(encoding="utf-8-sig"))
        project, captions = prepare(data, opts)
        for path in (opts.builder, opts.audio):
            if path is not None and not path.is_file():
                raise ValueError(f"file not found: {path}")
    except (TypeError, KeyError, ValueError, OSError) as error:
        parser.error(str(error))
    for name in ("blender", "ffmpeg"):
        tool = shutil.which(getattr(opts, name))
        if not tool:
            parser.error(f"{name} not found; locate executable with --{name}")
        setattr(opts, name, str(Path(tool).resolve()))
    out = opts.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("--out must be a new or empty directory; refusing to overwrite anything")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(opts.storyboard, out / "storyboard.json")
    (out / "render-plan.json").write_text(json.dumps(project, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_srt(out / "story.srt", captions)
    cmd = [opts.blender, "-b", "--factory-startup", "--python-exit-code", "2",
           "-P", str(HERE / "build_blend.py"), "--", str(out)]
    if opts.builder:
        shutil.copyfile(opts.builder, out / "custom_scene.py")
        cmd.append(str(opts.builder.resolve()))
    subprocess.run(cmd, check=True)
    for f in range(1, project["frames"] + 1):
        if not (out / "frames" / f"{f:06}.png").is_file():
            raise RuntimeError(f"Blender did not produce frame {f}")
    f = [opts.ffmpeg, "-v", "error", "-n", "-framerate", str(project["fps"]),
         "-start_number", "1", "-i", "frames/%06d.png"]
    if opts.audio and not opts.smoke:
        f += ["-i", str(opts.audio.resolve()), "-af", "apad"]
    else:
        f += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    soft = bool(captions and opts.subtitles == "soft")
    if soft:
        f += ["-i", "story.srt"]
    f += ["-map", "0:v:0", "-map", "1:a:0"]
    if soft:
        f += ["-map", "2:s:0", "-c:s", "mov_text"]
    if captions and opts.subtitles == "burn":
        f += ["-vf", "subtitles=story.srt"]
    f += ["-t", f"{project['frames']/project['fps']:.9f}", "-c:v", "libx264", "-crf", "18",
          "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-ar", "48000",
          "-b:a", "192k", "-movflags", "+faststart", "story.mp4"]
    subprocess.run(f, check=True, cwd=out)
    subprocess.run([opts.ffmpeg, "-v", "error", "-xerror", "-i", "story.mp4", "-f", "null", "-"],
                   check=True, cwd=out)
    print(f"Verified full decode: {out / 'story.mp4'}")


if __name__ == "__main__":
    main()
