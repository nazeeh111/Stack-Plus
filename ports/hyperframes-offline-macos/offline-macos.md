# Local rendering with external connections denied

Use this route for private scenes with locally available assets on macOS. HyperFrames 0.9.13 can query Google Fonts during compilation and include a distinct glyph inventory derived from the scene. This can happen during render even when the scene uses generic CSS font families and telemetry is disabled.

Use the existing locked HyperFrames, Chrome, Node and FFmpeg. Keep owned work files in the project, with a fresh process home and temp directory. Use local fonts with an explicit local font face when the result depends on exact lettering. If a font fallback changes the look, inspect the output and resolve the font locally under the same boundary.

## Run under the caller’s current grants

Use the supplied [Seatbelt profile](offline-macos.sb) to constrain the entire process tree. It denies external connections and allows loopback IP for local capture. The local Unix socket bind lets Chrome create its profile singleton. Use a clean project session with no loopback forwarding or proxy service. The profile addresses network containment. The caller's existing access controls continue to govern file and process access.

Before opening the scene, run the supplied [synthetic probe](offline-macos-probe.py) using the same profile and approved interpreter. The two reserved external destinations must fail with a permission error and loopback must work. If the probe or renderer fails under the current grant, stop this route with the captured error. Keep the existing boundary in place.

From the project directory, use the recorded executable or wrapper, an allowlisted PATH and fresh project-owned directories. Resolve these variables using the selected runtime before calling the probe or processing the scene.

```sh
/usr/bin/sandbox-exec -f "$profile" "$approved_python" -I -B "$probe" || exit 1

hyperframes_local() {
  /usr/bin/sandbox-exec -f "$profile" /usr/bin/env -i \
    "PATH=$approved_path" "HOME=$run_home" "TMPDIR=$run_temp" \
    LANG=en_US.UTF-8 HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 \
    HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1 \
    HYPERFRAMES_SKIP_SKILLS=1 "$hyperframes_executable" "$@"
}
```

For the installed `stackplus-leaf` wrapper, put `hyperframes` immediately before `"$@"` in the helper. Run `check --json`, review `snapshot` frames, and use local `render` when a video file is needed. Confirm a real browser pass and sample count, decode the finished video with the recorded FFprobe/FFmpeg and compare its typography and motion to the brief. The qualification covered local `check`, `snapshot` and `render` for a synthetic 4.2-second composition on Apple Silicon. Recheck with the actual project assets and runtime version.
