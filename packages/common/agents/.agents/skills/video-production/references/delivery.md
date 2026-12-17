# Formats and FFmpeg

## Targets

Platform limits change, so check the current ones when a limit matters. Dependable defaults:

| Use | Size | Notes |
| --- | --- | --- |
| YouTube, web, presentations | 1920x1080 or 3840x2160 | |
| Reels, TikTok, Shorts | 1080x1920 | keep text out of the top 15%, bottom 25% and right 15% |
| Feed posts | 1080x1350 | 1080x1080 is also accepted |
| Website background | 1920x1080, no audio | 5 to 10 s loop, under about 5 MB, with a poster image |
| Editing software | ProRes 422 HQ `.mov` | |
| Transparent overlay | ProRes 4444 `.mov` | WebM VP9 with alpha for browsers; Safari needs HEVC with alpha |

Default file: H.264 High, `yuv420p`, BT.709, constant frame rate, AAC 48 kHz at 192 to 320 kb/s, `+faststart`. Loudness: -14 LUFS online, -16 for podcasts. Broadcast has its own specification, so ask for it.

## Recipes

Final encode:

```bash
ffmpeg -i in.mov -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart out.mp4
```

Exact trim (re-encodes). Adding `-c copy` is instant and lossless but starts on the nearest keyframe:

```bash
ffmpeg -ss 12.4 -to 31.0 -i in.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k out.mp4
```

Conform a clip to the project before joining:

```bash
ffmpeg -i in.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=30,format=yuv420p" \
  -c:v libx264 -crf 16 -c:a aac -b:a 320k -ar 48000 -ac 2 clip.mp4
```

Landscape to vertical by cropping, with `X` from 0 (left) to 1 (right) set by where the subject is. Check several frames. If the subject moves across the frame or the content needs the full width (a screen recording), don't crop: place the whole picture in the vertical frame with a designed background or captions in the space, and tell the user. A 1080p source cropped this way is enlarged about 1.8 times, so use the highest-resolution source:

```bash
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih:(iw-ow)*X:0,scale=1080:1920,setsar=1" -c:a copy out.mp4
```

Burn in subtitles (needs the `subtitles` filter, which `capabilities.py` reports on):

```bash
ffmpeg -i in.mp4 -vf "subtitles=captions.srt:force_style='Fontname=Inter,Fontsize=18,Outline=2,MarginV=40'" -c:a copy out.mp4
```

Loudness, in two passes. Measure first, then apply the measured values:

```bash
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -
ffmpeg -i mix.wav -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true" -ar 48000 out.wav
```

HDR phone footage to SDR (needs `zscale`):

```bash
ffmpeg -i hdr.mov -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 18 -c:a copy sdr.mp4
```

## Cautions

- Hardware encoders (NVENC, VideoToolbox) are for drafts. `libx264` looks better at the same size. A listed encoder can still fail if the driver doesn't support it.
- Chain steps in one command or through lossless or ProRes files. Each lossy generation shows.
- For several aspect ratios, lay the graphics out again for each. Cropping a finished landscape video cuts off its text.
- Variable frame rate sources (phones, screen recorders) drift out of sync. Convert with `-fps_mode cfr -r 30`.
- Write to a new file and check it before replacing anything.
