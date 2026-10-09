#!/usr/bin/env python3
"""Inspect media, decode it, compare every timestamp/frame, and test HTTP paths."""
import functools
import http.server
import json
from pathlib import Path
import re
import struct
import subprocess
import threading
import urllib.request

ROOT = Path(__file__).resolve().parents[1]

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames',
        '-show_streams', '-show_format', '-of', 'json', str(path)]))

def frames(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_frames', '-show_entries', 'frame=best_effort_timestamp_time,duration_time,key_frame',
        '-of', 'json', str(path)]))['frames']

def atoms(path):
    result = []
    with path.open('rb') as media:
        while header := media.read(8):
            size, kind = struct.unpack('>I4s', header)
            if size == 1:
                size = struct.unpack('>Q', media.read(8))[0]
                header_size = 16
            else:
                header_size = 8
            result.append(kind.decode('ascii'))
            if size == 0:
                break
            media.seek(size - header_size, 1)
    return result

def main():
    manifest = json.loads((ROOT / 'assets/manifest.json').read_text())
    source = ROOT / 'Portal-Halloween.mp4'
    video = ROOT / manifest['video']
    poster = ROOT / manifest['poster']
    original, final = probe(source), probe(video)
    a = next(s for s in original['streams'] if s['codec_type'] == 'video')
    b = final['streams'][0]
    assert video.stat().st_size < source.stat().st_size
    assert len(final['streams']) == 1 and b['codec_type'] == 'video'
    assert b['codec_name'] == 'h264' and b['pix_fmt'] == 'yuv420p'
    for field in ('width', 'height', 'nb_read_frames', 'avg_frame_rate'):
        assert a[field] == b[field], field
    assert abs(float(a['duration']) - float(b['duration'])) < 0.00001
    af, bf = frames(source), frames(video)
    assert len(af) == len(bf) == 154
    for first, second in zip(af, bf):
        for key in ('best_effort_timestamp_time', 'duration_time'):
            assert abs(float(first[key]) - float(second[key])) < 0.00001, key
    keyframes = [i for i, frame in enumerate(bf) if frame['key_frame']]
    assert keyframes[0] == 0 and max(y-x for x,y in zip(keyframes,keyframes[1:])) <= 60
    boxes = atoms(video)
    assert boxes.index('moov') < boxes.index('mdat')
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(video), '-f', 'null', '-'], check=True)
    pp = probe(poster)['streams'][0]
    assert (pp['width'], pp['height']) == (b['width'], b['height'])
    # Corresponding frames are compared in order, with no frame rate conversion.
    quality = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(source), '-i', str(video),
        '-lavfi', '[0:v:0][1:v:0]ssim', '-an', '-f', 'null', '-'],
        capture_output=True, text=True, check=True).stderr
    ssim = float(re.search(r'All:([\d.]+)', quality).group(1))
    assert ssim > 0.95, ssim
    html = (ROOT / 'index.html').read_text()
    assert '{{' not in html
    for path in manifest.values():
        assert path in html and (ROOT / path).is_file()
    for setting in ('autoplay', 'loop', 'muted', 'defaultMuted', 'playsInline'):
        assert f'video.{setting} = true;' in html
    assert 'video.volume = 0;' in html and 'video.controls = false;' in html
    assert 'preload="auto"' in html and 'object-fit: contain' in html and 'background: transparent' in html
    for unwanted in ('setTimeout', 'setInterval', 'currentTime', '.pause(', 'opacity:', 'requestVideoFrameCallback'):
        assert unwanted not in html
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        for path in ('index.html', 'tests/iframe.html', *manifest.values()):
            with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}/{path}') as response:
                assert response.status == 200
                assert response.read() == (ROOT / path).read_bytes()
                if path.endswith('.mp4'):
                    assert response.headers.get_content_type() == 'video/mp4'
    finally:
        server.shutdown()
        server.server_close()
    report = {
        'original_bytes': source.stat().st_size, 'optimized_bytes': video.stat().st_size,
        'original_keyframe_indices': [i for i, frame in enumerate(af) if frame['key_frame']],
        'reduction_percent': round(100 * (1 - video.stat().st_size/source.stat().st_size), 2),
        'original_duration_seconds': float(a['duration']), 'final_duration_seconds': float(b['duration']),
        'original_resolution': [a['width'], a['height']], 'final_resolution': [b['width'], b['height']],
        'original_frames': len(af), 'final_frames': len(bf), 'fps': b['avg_frame_rate'],
        'original_bitrate': a['bit_rate'], 'final_bitrate': b['bit_rate'],
        'original_audio_streams': sum(s['codec_type'] == 'audio' for s in original['streams']),
        'audio_streams': 0, 'keyframe_indices': keyframes, 'mp4_atoms': boxes,
        'poster_bytes': poster.stat().st_size, 'ssim': ssim,
        'timestamps_and_frame_durations': 'all match', 'decode': 'passed', 'local_http': 'passed',
        'html_checks': 'passed', 'browser_playback': 'UNVERIFIED: no connected browser',
        'genially_embedding': 'UNVERIFIED', 'assets': manifest,
    }
    (ROOT / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
