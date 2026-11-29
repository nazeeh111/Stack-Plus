import React from "react";
import { Canvas } from "@react-three/fiber";
import { WebGPURenderer } from "three/webgpu";
import { parts } from "./parts.js";

function Marker({ id, selected, select }) {
  const part = parts[id];
  const color = selected ? part.color : "#6b7988";
  return (
    <group position={[part.x, 0.12, 0]}>
      <mesh position={[0, -0.32, 0]}>
        <cylinderGeometry args={[0.4, 0.47, 0.2, 32]} />
        <meshStandardMaterial color="#475364" metalness={0.35} roughness={0.65} />
      </mesh>
      <mesh
        rotation={[-0.2, 0.3, 0.02]}
        onPointerDown={event => {
          event.stopPropagation();
          select(id);
        }}
      >
        {id === "emitter"
          ? <torusGeometry args={[0.38, 0.14, 20, 64]} />
          : <icosahedronGeometry args={[0.49, 2]} />}
        <meshStandardMaterial color={color} metalness={0.36} roughness={0.32} />
      </mesh>
    </group>
  );
}

function Scene({ selection, select }) {
  return (
    <>
      <color attach="background" args={["#111a28"]} />
      <hemisphereLight args={["#fff4e0", "#4e7381", 2.2]} />
      <directionalLight position={[3, 6, 5]} intensity={2.8} />
      <directionalLight position={[-4, -1, -2]} color="#78b8ce" intensity={1.2} />
      <mesh position={[0, -0.52, 0]}>
        <boxGeometry args={[3.3, 0.18, 1.4]} />
        <meshStandardMaterial color="#374658" roughness={0.75} />
      </mesh>
      <gridHelper args={[12, 24, "#344355", "#273446"]} position={[0, -0.65, 0]} />
      {Object.keys(parts).map(id => (
        <Marker key={id} id={id} selected={id === selection} select={select} />
      ))}
    </>
  );
}

export default function Viewer({ selection, select, forceWebGL, setBackend }) {
  async function createRenderer(options) {
    const renderer = new WebGPURenderer({ ...options, antialias: true, forceWebGL });
    await renderer.init();
    // Verify these renderer flags when updating the pinned Three release.
    setBackend(renderer.backend.isWebGPUBackend ? "WebGPU" : "WebGL 2");
    return renderer;
  }

  return (
    <Canvas
      gl={createRenderer}
      camera={{ position: [1.05, 1.6, 5.3], fov: 38 }}
      frameloop="demand"
      dpr={[1, 1.75]}
    >
      <Scene selection={selection} select={select} />
    </Canvas>
  );
}
