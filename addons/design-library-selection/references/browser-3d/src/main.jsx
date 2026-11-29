import React, { Component, lazy, Suspense, useState } from "react";
import { createRoot } from "react-dom/client";
import { parts } from "./parts.js";
import "./style.css";

const Viewer = lazy(() => import("./viewer.jsx"));

class SceneBoundary extends Component {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch() {
    this.props.onFailure();
  }

  render() {
    if (this.state.failed) return null;
    return this.props.children;
  }
}

function App() {
  const [selection, select] = useState("emitter");
  const [backend, setBackend] = useState("starting");
  const forceWebGL = new URLSearchParams(location.search).get("renderer") === "webgl2";
  const selected = parts[selection];

  return (
    <article className="bench">
      <header>
        <h1>Signal Bench</h1>
        <p>Inspect the source aperture and receiving lens.</p>
      </header>
      <div className="workbench" data-graphics={backend}>
        <div className="scene" aria-hidden="true" hidden={backend === "unavailable"}>
          <SceneBoundary onFailure={() => setBackend("unavailable")}>
            <Suspense fallback={null}>
              <Viewer selection={selection} select={select} forceWebGL={forceWebGL} setBackend={setBackend} />
            </Suspense>
          </SceneBoundary>
        </div>
        <section aria-labelledby="parts-title">
          <h2 id="parts-title">Optical assembly</h2>
          <div className="controls">
            {Object.entries(parts).map(([id, part]) => (
              <button key={id} type="button" aria-pressed={id === selection} onClick={() => select(id)}>
                {part.label}
              </button>
            ))}
          </div>
          <p role="status">{selected.description}</p>
          <p className="backend">
            {backend === "unavailable" ? "3D view unavailable. The parts remain selectable." : <>Renderer <output>{backend}</output></>}
          </p>
        </section>
      </div>
    </article>
  );
}

createRoot(document.getElementById("root")).render(<App />);
