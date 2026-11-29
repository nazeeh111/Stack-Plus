# Higgsfield Video Engineer local starter

A small original scene sends an orange marker from one dock to another, then holds. The source produces sixteen frame descriptions for the upstream renderer. The encoded result is 384×216, 8 fps and two seconds.

Use this fixture to check the renderer when code-authored 3D is a good fit. It requires Node.js 22.12 or newer, a WebGPU-capable Chrome installation and FFmpeg. The working Mac test used Node 24.14.0, Chrome 158.0.8127.37 and FFmpeg 9.1. It rendered on an Apple Metal-3 adapter.

From a scratch project, with the two source dependencies already available or installation approved, use the tested upstream revision. The lockfile pins the renderer's Node dependencies. Store those in the scratch checkout.

```sh
git clone --no-checkout https://github.com/higgsfield-ai/higgsfield-video-engineer.git hve
git -C hve checkout --detach 082bfd7b7b0b863799fa9afcdfeb3e84ba72e015
engine=hve/skills/code-based-films/engine
npm ci --prefix "$engine" --ignore-scripts --no-audit --no-fund
```

Copy [marker-transfer.mjs](marker-transfer.mjs) into the scratch project. Generate descriptions in a fresh directory and render through an isolated headless Chrome instance. Set `PT_CHROME` to the browser executable if auto-detection needs help.

```sh
node marker-transfer.mjs scenes
mkdir frames
node "$engine/bin/render.mjs" 'scenes/frame-%04d.json' \
  --frames 0-15 --out 'frames/frame-%04d.png' --max-seconds 2 --json render.json
ffmpeg -framerate 8 -start_number 0 -i 'frames/frame-%04d.png' -frames:v 16 \
  -c:v libx264 -pix_fmt yuv420p -movflags +faststart marker-transfer.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=width,height,avg_frame_rate,duration,nb_read_frames \
  -of json marker-transfer.mp4
```

If Stack+ supplies the media tools, use `stack+ media ffmpeg` and `stack+ media ffprobe`. Inspect decoded frames 0, 5, 11 and 15. Expect rightward movement through frame 11 and the same endpoint at frame 15. The original Mac run decoded all 16 frames and measured a 155-pixel horizontal shift. The final hold showed zero changed pixels above the verification threshold. [Pinned MIT renderer source](https://github.com/higgsfield-ai/higgsfield-video-engineer/tree/082bfd7b7b0b863799fa9afcdfeb3e84ba72e015)
