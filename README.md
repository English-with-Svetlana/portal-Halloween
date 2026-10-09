# Halloween Portal Transition

A silent looping transition for a 16:9 Genially slide. Publish `index.html` and `assets/` together at this project's existing GitHub Pages location. All runtime assets are local and use relative paths. No repository settings, remotes, commits, pushes, or deployments were changed. The supplied directory contained only the original video, so no existing URL configuration was available to inspect.

## Media report

| Property | Original | Optimized |
| --- | --- | --- |
| File size | 7,815,302 bytes (7.82 MB) | 4,204,776 bytes (4.20 MB) |
| Duration | 5.133333 seconds | 5.133333 seconds |
| Resolution | 1920 × 1080 | 1920 × 1080 |
| Frame count | 154 | 154 |
| Frame rate | 30 fps | 30 fps |
| Video bitrate | 12.169 Mbps | 6.549 Mbps |
| Video codec | H.264 | H.264, yuv420p |
| Audio | One AAC stream | No audio streams |
| Keyframes | Frames 0, 29, 58, 87, 116, 145 | Frames 0, 60, 120 |

The video is **46.2% smaller**. The original is retained unchanged. Compression uses libx264, slow preset, CRF 30, a two-second keyframe interval, and MP4 faststart. All decoded frame timestamps and frame durations match the source. No frames were inserted or removed, and playback speed, scene composition, and aspect ratio are preserved. Lossy compression changes pixel values; the full-sequence SSIM score is 0.955978. Sample extracted frames were visually inspected, but actual moving playback could not be inspected.

The 187,655-byte JPEG poster comes from the optimized video's actual first frame and has identical 1920 × 1080 dimensions. The native video poster is used without an overlay.

## Playback and layout

The video has `autoplay`, `muted`, `playsinline`, `loop`, and `preload="auto"`. JavaScript explicitly sets autoplay, looping, both mute properties, zero volume, disabled controls, and inline playback. It attempts playback immediately and safely handles rejected promises. Readiness, page restoration, and visibility events can resume paused playback without seeking or resetting time.

Native looping runs continuously. There are no stop or disappearance timers, artificial delays, end handlers, play buttons, opacity gates, or loading overlays. Genially controls the iframe's lifetime.

The page has a transparent background, zero margins, and no scrolling. `object-fit: contain` preserves the entire source composition. Since the source and target are both 16:9, it fills a 1280 × 720 iframe exactly, without cropping, distortion, or letterboxing. Other aspect ratios leave transparent unused space to preserve the complete animation.

For the Genially embed, use this project's existing published URL with a 16:9 frame, border zero, and `allow="autoplay"`. Keep the Genially slide and iframe at matching proportions.

## Rebuild and verify

Requirements: Python 3, FFmpeg with libx264, and ffprobe on PATH.

```sh
python3 scripts/build.py
python3 scripts/verify.py
```

The build creates content-hashed filenames, updates `index.html` and `assets/manifest.json`, and removes obsolete generated media only after updating references. Re-run verification after each build. Rebuild bytes and hashes can vary between FFmpeg versions.

Verification checks file existence, codec and pixel format, size reduction, all 154 decoded frame timestamps and durations, resolution, frame rate, duration, no audio, first keyframe and keyframe spacing, faststart atom order, successful full decoding, poster dimensions, sequence SSIM, playback configuration, absence of stop/gate code, and local HTTP delivery of the page, iframe fixture, video, and poster. Results are written to `verification.json`. Local HTTP testing may require sandbox permission to bind a localhost port; the temporary server stops after verification.

## Test results and limitations

All automated checks passed for the final assets, including HTTP 200 responses and the correct MP4 MIME type. The page's responsive CSS and playback settings were checked statically.

**Actual browser playback and Genially embedding remain UNVERIFIED.** Browser discovery returned no connected browsers. Moving playback, multiple complete loops, refresh autoplay, runtime video properties, console errors, and seamless loop boundaries were not visually confirmed. Native looping is configured, but a seamless boundary also depends on the source's last/first frames and browser behavior; no source frames were edited to change that boundary. Autoplay ultimately depends on the embedding browser's policy.

No local reference projects were found, and the two supplied reference websites could not be reached, so their source implementations were not reused.

To complete manual verification:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/tests/iframe.html`. Observe for at least 20 seconds to cover multiple complete loops. Confirm moving video, no sound, no controls, no blank or frozen loop boundary, and playback after refresh. Check browser console and network errors. Also test the published project in the actual Genially slide.

## Added files

- `index.html`: ready-to-publish page.
- `assets/portal.915efc67fc2eab30.mp4`: silent optimized video.
- `assets/poster.58734085c88171d4.jpg`: first-frame poster.
- `assets/manifest.json`: current generated paths.
- `scripts/build.py`: repeatable optimization and reference update workflow.
- `scripts/index.template.html`: editable page template.
- `scripts/verify.py`: media, configuration, and HTTP checks.
- `tests/iframe.html`: exact 1280 × 720 iframe fixture.
- `verification.json`: final automated verification report.
- `README.md`: implementation, results, and manual testing instructions.

`Portal-Halloween.mp4` remains unchanged. No third-party runtime libraries or external media hosting are needed.
