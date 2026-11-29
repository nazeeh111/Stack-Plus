# Choose a motion graphics workflow

Choose the destination and editing surface first. Define each beat as an entrance, readable hold, transition or exit. Use a concise editorial script to match visual emphasis with the intended reading or listening order. Allow holds for real copy, including longer names, translations and values.

| Deliverable | Route | Evidence to inspect |
|---|---|---|
| Kinetic typography, a lyric or quote sequence, or a designed title sting | Use the project's existing motion editor. For an editable HTML video, HyperFrames can render seekable HTML/CSS with GSAP or other adapters. Give each text group a reading order and a stable hold. Keep fonts and assets available across renders, and use frame-seekable animation. | Scrub the longest lines, boundary frames and the reading holds. Export and compare the captured frames with the intended look. [HyperFrames frame model](https://github.com/heygen-com/hyperframes/blob/main/docs/concepts/compositions.mdx) |
| Lower thirds, scoreboards and broadcast overlays | Match the live graphics or editing system's input. Use keyed alpha files for pre-rendered graphics, or use the receiving system's native template for live text changes. Use FFmpeg for a small fixed treatment with a verified filtergraph. | Confirm the requested title-safe inset, actual text bounds, cue timing, transparency and the longest names against representative footage. [Tested FFmpeg lower-third source](motion-graphics/lower-third.py) |
| Data-driven titles, credits, charts or repeatable variants | Use Remotion when the existing or required source is React. Validate versioned props before render. Frame-lock timing, handle empty and long data, and carry the input snapshot with the composition. | Compare the rendered labels and values with the source before checking timing. Render minimum, typical and longest variants. [Remotion props and metadata](https://www.remotion.dev/docs/parameterized-rendering) |
| Audio-synced vector explainers and music graphics | Use Motion Canvas when TypeScript scenes and editor-adjusted audio events are the right source. Keep cue metadata together with the scene and use the delivery track or a timing-locked proxy. | Verify phrase and beat alignment against the final audio decode. Change one cue in the editable timeline and check the downstream sequence. [Motion Canvas time events](https://motioncanvas.io/docs/time-events/) |
| Motion viewed directly in a browser | Author accessible HTML with CSS or WAAPI for focused transitions. Keep meaningful text in the DOM. Apply `prefers-reduced-motion` for a static or less animated presentation with the same content and focus order. | Test both system preferences, keyboard interaction and the static state in the real browser. A reduced-motion website and a separately encoded video are separate delivery surfaces. [W3C reduced-motion technique](https://www.w3.org/WAI/WCAG22/Techniques/css/C39) |

Keep source, fonts and rights, design tokens, timing markers, assets, and renderer versions with the editable deliverable. Confirm who is expected to edit titles and timing, then hand over a native template or timeline when that is what they can use. See [animation production](animation-production.md) for explanatory motion, UI animation, sprites and 3D.

For transparency, use the destination's documented codec and alpha convention. ProRes 4444 or a transparent PNG sequence can serve an editing pipeline that accepts them. Decode the exported alpha and composite over contrasting footage to expose halos, premultiplication mismatches and accidental opaque bars. Verify actual dimensions, frame rate, read duration and start/stop cues. [Remotion transparency formats](https://www.remotion.dev/docs/transparent-videos) · [Motion Canvas image sequence](https://motioncanvas.io/docs/rendering/image-sequence/)

## Lower-third fixture

The linked Python source uses FFmpeg with the `drawtext` filter and a locally available font. Run it from your project with an output directory that exists.

```sh
python3 lower-third.py path/to/font.ttf lower-third.mov \
  --title "Harbor Operations" --subtitle "SHIFT BRIEF"
```

Add `--stack` when using Stack+'s installed FFmpeg. The fixture exports a 640×360, 24 fps, three-second ProRes 4444 overlay. At 0.25 s the entrance begins. The plate is fully visible from 0.75 s through 2.25 s and fades out by 2.75 s. Inspect the first, middle and last frames over source footage. When changing the wording or font, check the title fits the plate at the delivery size.
