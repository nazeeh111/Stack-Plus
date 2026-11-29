# Data graphics and cartography

Ask what the recipient must change after delivery. A chart in a printed report, a linked dashboard and a map that works on a disconnected tablet have different acceptance checks.

| Deliverable | First choice | Smallest deciding test |
|---|---|---|
| One statistical chart with conventional marks and facets | Observable Plot in an existing JavaScript project. Export SVG for a handout. [Plot](https://observablehq.com/plot/what-is-plot) | Label the units. Include a real zero and a missing value. Read them back in the exported graphic. |
| An editable chart specification or linked views | Vega-Lite encodes marks and interaction as JSON. A selection parameter can filter another view. [Vega-Lite](https://vega.github.io/vega-lite/) · [Parameters](https://vega.github.io/vega-lite/docs/parameter.html) | Change one input, render the same spec again and check the changed label. For linked views select and clear one category in the consuming interface. |
| A bespoke projection, layout or gesture | Use the relevant D3 module with the existing SVG or Canvas renderer. [D3](https://d3js.org/) | Compare known input coordinates or values with the drawn marks. Provide a readable alternative for essential values. |
| An offline regional map | For a fixed image use local geographic data and SVG. For pan, zoom and styled vector tiles, use MapLibre GL JS with licensed local data, styles, glyphs and sprites. [MapLibre](https://maplibre.org/maplibre-gl-js/docs/) · [OSM tile policy](https://operations.osmfoundation.org/policies/tiles/) | Disable external networking, reload and inspect the required bounds at every promised zoom. Keep attribution visible. Public OSM standard tile servers prohibit offline bulk downloads. |
| Large interactive geographic overlays | Add deck.gl when the layer and interaction require it. MapLibre can supply a basemap when needed. [Layer integration](https://deck.gl/docs/developer-guide/base-maps/using-with-maplibre) | Measure picking and frame time using representative geometry on the lowest supported device. |

A free renderer and rights to distribute a basemap are separate requirements. Keep the editable source, input provenance and units with exported graphics.
