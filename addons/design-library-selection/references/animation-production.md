# Select an animation method

Start with the deliverable the recipient needs and the source they must be able to edit. Continue in the project's existing renderer or editor when it can meet the motion, timing and delivery requirements. For a small UI transition, implement it in the application and verify it in the browser, including its reduced-motion behavior.

| Deliverable | Method to look up | What to preserve |
|---|---|---|
| A quantitative explainer with equations, geometry or a plotted trajectory | Manim | Scene, data, mathematical relationships and the distinction between presentation and scientific time. |
| A frame-based React composition, including footage, templated graphics or captions | Remotion | Composition entry, explicit frame range and frame rate, dependencies, source media and caption timings. |
| A vector explainer with editable TypeScript scenes and audio cues | Motion Canvas | Scene sources, editor metadata and measured cues. Check the actual editor export path. |
| An editable 3D shot, rig or hand-drawn timeline | Blender animation or Grease Pencil | Scene, assets, cameras, frame range and the original editable timeline. |
| A sprite or particle effect for a game | Pixel Art Effects or the project's native engine workflow | Frame order, atlas metadata, transparency, and behavior in the game. |

Search for the required contribution with the installed outcome lookup, such as `stack+ tools --work "mathematical animation"` or `stack+ tools --work "frame based JSX animation"`. Follow the returned method's project eligibility and the runtime route. A result for a project opt-in describes an available method. Use the project's actual authorization and native settings before enabling it. If the launcher is present, `stack+ media` lists available commands. Preview, export and decoder readiness are distinct. Use the actual project and dependency versions, output directory and source assets.

Fix the observable motion beats before rendering. Render with explicit dimensions, frame rate and duration when the receiving format depends on them. Inspect the delivered file or sequence in its intended player, editor or engine. For encoded video, probe the stream and decode frames around a transition, hold or boundary. Confirm that the intended elements moved in the correct order and direction, and that timing, audio or alpha survived export when these are required. Inspect at playback size for cut-off text and unreadable timing. If editability is required, reopen the source and verify an edit or rerender. Keep the editable source and the verified export together.
