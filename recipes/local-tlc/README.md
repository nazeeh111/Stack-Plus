# Full local TLC checks without an RMI listener

When the pinned TLC 1.7.4 checker reports `java.rmi.server.ExportException: Listen failed on port: 0`, a local model can stop before any state is checked. This optional recipe enables a single JVM to run the normal breadth-first search. It leaves the original JAR and host permissions intact. Use the original distribution for distributed checking.

The builder compiles two fingerprint classes from [the upstream TLA+ fix](https://github.com/tlaplus/tlaplus/commit/6fde5a9ea3967191118ce18b27878a9b4b24f77f). Its companion JAR loads the rest of TLC from the adjacent `tla2tools.jar`. It changes neither the model nor the search depth. Nothing runs on startup. No JDK, JAR or upstream source is bundled.

## Build once

Use Python 3.10 or newer, JDK 11 or newer with `javac` and the unmodified [1.7.4 release JAR](https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar). The example uses HTTPS to stage public files in a new private directory. For an offline build, set `kit` to the absolute path of the folder with those three files and start at the Python command. The builder checks all three SHA-256 values and refuses to replace an existing companion.

From the Stack+ checkout on macOS or Linux, run these commands in the same shell.

```sh
kit=$(mktemp -d)
rev=6fde5a9ea3967191118ce18b27878a9b4b24f77f
src="https://raw.githubusercontent.com/tlaplus/tlaplus/$rev/tlatools/org.lamport.tlatools/src/tlc2/tool/fp"
curl -fLsS https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar -o "$kit/tla2tools.jar"
curl -fLsS "$src/FPSet.java" -o "$kit/FPSet.java"
curl -fLsS "$src/MultiFPSet.java" -o "$kit/MultiFPSet.java"
python3 -IB recipes/local-tlc/build.py "$kit" "$kit"
```

Keep both JARs together. Record the printed digest outside the kit. Compiler versions can change the compiled bytes. Before reuse, compare the companion with that record and the original with the pinned digest in `build.py`. The direct Java and Node invocations below do not verify the files for you. The companion carries the upstream notice.

## Check both outcomes

The example models an editor changing a note between review and replacement. It checks whether the competing edit survives and whether a conflict can be misreported as a success. It omits filesystem behavior and crashes. Test the real writer separately.

```sh
cp recipes/local-tlc/CheckEdit.tla recipes/local-tlc/*.cfg "$kit/"
(
    cd "$kit" || exit 1
    java -cp tlc-local-6fde5a9.jar tlc2.TLC -workers 1 -fp 0 CheckEdit.tla
    java -cp tlc-local-6fde5a9.jar tlc2.TLC -workers 1 -fp 0 -config LoseEdit.cfg CheckEdit.tla
)
```

The first run should exit 0 with six distinct states and an empty queue. The second deliberately exits 12. Its counterexample shows an edit followed by a replacement that discards it.

For a labeled report, use the existing [statechart method](../../addons/pstack-create-formal-verification/support/statechart/METHOD.md) with a TypeScript-capable Node. Set the companion path for just this invocation. The output needs a filesystem that supports directory renames.

```sh
TLA2TOOLS="$kit/tlc-local-6fde5a9.jar" \
  node addons/pstack-create-formal-verification/support/statechart/scripts/statechart.ts \
  "$kit/CheckEdit.tla" --config "$kit/LoseEdit.cfg" --out "$kit/negative"
```

An exit of 1 means the chart caught a violation. Inspect `negative/report.md`, `negative/chart.mmd` and `negative/tlc.out`. The shortest path should be **Edit → Replace**. Exit 2 indicates an incomplete check. Keep any prior report separate when retrying.
