---
name: design-library-selection
description: Choose tools and libraries for motion design, animation, interactive 3D, shaders, visual interfaces, typography and video. Match the creative brief and delivery medium to project-local libraries, small examples and checks.
---

# Choose a design or animation library

Start with the medium, the recipient’s editing environment, the hardest visible behavior and the lowest-capability device that needs to work. Inspect the project manifest and lockfile. Prefer an existing renderer when it can meet those constraints. A CSS transform or SVG path can be the whole implementation. When the user asks only for a library choice, return the recommendation, rationale and acceptance check. Install dependencies only when the requested project work needs them. Use the current host’s file, browser and rendering tools with its existing grants.

| What the finished work needs | First place to look | Decision that changes the choice |
|---|---|---|
| UI transitions, layout changes, gestures | CSS or the browser’s [View Transition API](https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API); [Motion for React](https://motion.dev/docs/react) for gesture or layout orchestration | Keep text, focus and buttons in the DOM. Verify keyboard operation and reduced motion. |
| Data with interactive scales, axes or geographic projections | [D3](https://d3js.org/what-is-d3) | Use the specific transform or scale needed. Preserve units and check values against the input. |
| Technical line illustration or adaptation of an existing SVG | [Hairline create and adopt](references/visual-design-sources.md) | Test whether the gesture reveals a useful property of the subject. For a static diagram, deliver a legible SVG. |
| A dense 2D scene with many moving sprites | [PixiJS](https://pixijs.com/) | Measure the target sprite count and frame time on a representative device. Keep essential text and controls accessible. |
| A lit or shaded 3D scene, model viewer, or material study | [Three.js](https://threejs.org/); [React Three Fiber](https://r3f.docs.pmnd.rs/getting-started/introduction) when React owns the scene state | Decide how the scene is authored before choosing its GPU backend. Verify the actual adapter and fallback in the [browser 3D guide](references/browser-3d.md). |
| A product interface with coherent typography, controls and states | The project’s own components first, then [Geist design and typography](references/visual-design-sources.md) | Typography assets, component behavior and layout are distinct. Test loaded fonts, reflow, contrast, focus and states in the real interface. |
| Kinetic typography, broadcast titles, animated data cards or overlays | [Motion graphics](references/motion-graphics.md) | Test entrance, readable hold, exit and transparency in the intended compositor. |
| An explanatory film, motion graphic, or editable 3D shot | [Animation production](references/animation-production.md) and [open video](references/open-video.md) | Choose by timeline, assets, editability and delivery codec. Decode the exported file and inspect representative beats. |

When two plausible libraries remain, test the disputed feature in a small scene on the same inputs. Compare the parts that affect delivery, such as first frame, target-device frame time, text fidelity, accessibility, editing workflow, license or export. A measured constraint can justify another dependency. Keep optional engines project-local and record the tested version and backend. A library named here is a candidate to evaluate; its presence in this guide alone does not establish installation or compatibility.
