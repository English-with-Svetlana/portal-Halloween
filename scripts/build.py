#!/usr/bin/env python3
"""Rebuild local, content-hashed web assets without changing video timing."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'Portal-Halloween.mp4'
ASSETS = ROOT / 'assets'

def run(*args):
    subprocess.run(args, check=True)

def publish(path, stem):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    dest = ASSETS / f'{stem}.{digest}{path.suffix}'
    dest.write_bytes(path.read_bytes())
    return dest.relative_to(ROOT).as_posix()

def main():
    ASSETS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        video = Path(directory) / 'portal.mp4'
        poster = Path(directory) / 'poster.jpg'
        run('ffmpeg', '-hide_banner', '-y', '-i', str(SOURCE),
            '-map', '0:v:0', '-an', '-map_metadata', '-1',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '30',
            '-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough',
            '-g', '60', '-keyint_min', '60', '-sc_threshold', '0',
            '-movflags', '+faststart', str(video))
        run('ffmpeg', '-hide_banner', '-y', '-i', str(video),
            '-frames:v', '1', '-q:v', '6', '-update', '1', str(poster))
        media = {'video': publish(video, 'portal'), 'poster': publish(poster, 'poster')}
    template = (ROOT / 'scripts/index.template.html').read_text()
    for name, path in media.items():
        template = template.replace('{{' + name + '}}', path)
    (ROOT / 'index.html').write_text(template)
    (ASSETS / 'manifest.json').write_text(json.dumps(media, indent=2) + '\n')
    # Remove only assets owned by this workflow, after references are updated.
    keep = {Path(path).name for path in media.values()}
    for pattern in ('portal.*.mp4', 'poster.*.jpg'):
        for path in ASSETS.glob(pattern):
            if path.name not in keep:
                path.unlink()
    print(json.dumps(media, indent=2))

if __name__ == '__main__':
    main()
