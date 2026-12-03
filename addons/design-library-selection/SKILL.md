---
name: design-library-selection
description: Choose tools and libraries for motion design, animation, interactive 3D, shaders, visual interfaces, typography, charts, maps, diagrams, creative coding, print, audio and video. Match the creative brief and delivery medium to project-local libraries, small examples and checks.
---

# Choose a design or animation library

Start with the medium, the recipient’s editing environment, the hardest visible behavior and the lowest-capability device that needs to work. Inspect the project manifest and lockfile. Prefer an existing renderer when it can meet those constraints. A CSS transform or SVG path can be the whole implementation. When the user asks only for a library choice, return the recommendation, rationale and acceptance check. Install dependencies only when the requested project work needs them. Use the current host’s file, browser and rendering tools with its existing grants.

When the brief asks for an original or substantially revised visual, settle its direction before choosing the renderer. Use the brief to identify what the audience should notice first and which concrete detail of the subject can carry that message. Look up an eligible art-direction method for the medium. For a page, a project-enabled `ui-art-direction` includes `references/critique.md` for reviewing renders. Apply its checks in proportion to the brief. If composition is still in doubt, compare different arrangements of the same content at delivery size. Check what draws the eye, which elements proximity groups together and whether contrast makes the next action clear. Revise the render where it misses the intended reading.

| What the finished work needs | First place to look | Decision that changes the choice |
|---|---|---|
| UI transitions, layout changes, gestures | CSS or the browser’s [View Transition API](https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API); [Motion for React](https://motion.dev/docs/react) for gesture or layout orchestration | Keep text, focus and buttons in the DOM. Verify keyboard operation and reduced motion. |
| Charts, linked selections, geographic layers or offline maps | [Data and maps](references/data-and-maps.md) | Identify who edits the result, where the data comes from and whether it must work offline. |
| Accessible controls, graph editors, whiteboards or state-driven vector motion | [Interactive design](references/interactive-design.md) | Test the deciding interaction in the recipient’s browser or native runtime. |
| Generative editions, pen plotting, synchronized sound, paginated print or installations | [Creative media](references/creative-media.md) | Check the physical output, timing, editable source or actual device as the brief requires. |
| Technical line illustration or adaptation of an existing SVG | [Hairline create and adopt](references/visual-design-sources.md) | Test whether the gesture reveals a useful property of the subject. For a static diagram, deliver a legible SVG. |
| A dense 2D scene with many moving sprites | [PixiJS](https://pixijs.com/) | Measure the target sprite count and frame time on a representative device. Keep essential text and controls accessible. |
| A lit or shaded 3D scene, model viewer, or material study | [Three.js](https://threejs.org/); [React Three Fiber](https://r3f.docs.pmnd.rs/getting-started/introduction) when React owns the scene state | Decide how the scene is authored before choosing its GPU backend. Verify the actual adapter and fallback in the [browser 3D guide](references/browser-3d.md). |
| A product interface with coherent typography, controls and states | The project’s own components first, then [Geist design and typography](references/visual-design-sources.md) | Typography assets, component behavior and layout are distinct. Test loaded fonts, reflow, contrast, focus and states in the real interface. |
| Kinetic typography, broadcast titles, animated data cards or overlays | [Motion graphics](references/motion-graphics.md) | Test entrance, readable hold, exit and transparency in the intended compositor. |
| An explanatory film, motion graphic, or editable 3D shot | [Animation production](references/animation-production.md) and [open video](references/open-video.md) | Choose by timeline, assets, editability and delivery codec. Decode the exported file and inspect representative beats. |

Prefer a free route through authoring, runtime, export and distribution. Check rights for fonts, assets and services independently. See [costs, rights and alternatives](references/cost-and-rights.md) when a hosted editor, watermark, commercial term or external data provider affects delivery. For a brief outside these examples, check the maintainer’s current docs and license against the same constraints.

When two plausible libraries remain, test the disputed feature in a small scene on the same inputs. Compare the parts that affect delivery, such as first frame, target-device frame time, text fidelity, accessibility, editing workflow, license or export. A measured constraint can justify another dependency. Keep optional engines project-local and record the tested version and backend. A library named here is a candidate to evaluate; its presence in this guide alone does not establish installation or compatibility.
