"""Build a local-only TLC companion from pinned, already-downloaded inputs."""
from __future__ import annotations

import argparse
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

STABLE = "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"
COMMIT = "6fde5a9ea3967191118ce18b27878a9b4b24f77f"
SOURCES = {
    "FPSet.java": "c560bfa51dc4e4f891dc4b1158c36161f8225e97b2c2024519217ef4ff5bacf7",
    "MultiFPSet.java": "036198ca26e30a4667fb308b8e6f5193e694113d453bdff6808c53fd0947ea5b",
}
PACKAGE = "tlc2/tool/fp"
OUTPUT = "tlc-local-6fde5a9.jar"


def verified(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file at {path}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {path}")
    return data


def build(folder, sources, javac):
    target = folder / OUTPUT
    if os.path.lexists(target):
        raise FileExistsError(f"Keep or move the existing {target} before rebuilding")
    stable = verified(folder / "tla2tools.jar", STABLE)
    inputs = {name: verified(sources / name, pin) for name, pin in SOURCES.items()}
    # Use the exact verified bytes as compiler inputs. The helper requires no
    # dependency resolver or annotation processors.
    with tempfile.TemporaryDirectory(prefix="tlc-local-") as tmp:
        root = Path(tmp)
        (root / "stable.jar").write_bytes(stable)
        for name, data in inputs.items():
            (root / name).write_bytes(data)
        subprocess.run([javac, "-proc:none", "--release", "11", "-cp", "stable.jar",
                        "-d", ".", *inputs], cwd=root, check=True, timeout=60)
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as jar:
            # The stable distribution stays intact beside this two-class JAR.
            jar.writestr(zipfile.ZipInfo("META-INF/MANIFEST.MF"),
                         "Manifest-Version: 1.0\r\nClass-Path: tla2tools.jar\r\n\r\n")
            with zipfile.ZipFile(io.BytesIO(stable)) as original:
                jar.writestr(zipfile.ZipInfo("License.txt"), original.read("License.txt"))
            for name in inputs:
                item = PACKAGE + "/" + name.removesuffix(".java") + ".class"
                jar.writestr(zipfile.ZipInfo(item), (root / item).read_bytes())
    verified(folder / "tla2tools.jar", STABLE)
    # Link publication is exclusive even when two builds finish together.
    with tempfile.NamedTemporaryFile(dir=folder) as handle:
        handle.write(out.getvalue())
        handle.flush()
        os.fsync(handle.fileno())
        os.link(handle.name, target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory containing the original 1.7.4 tla2tools.jar")
    parser.add_argument("sources", type=Path, help=f"directory with the two Java sources from {COMMIT}")
    parser.add_argument("--javac", default="javac", help="JDK compiler command or absolute path")
    args = parser.parse_args()
    try:
        result = build(args.folder, args.sources, args.javac)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")
    print(hashlib.sha256(result.read_bytes()).hexdigest(), result)


if __name__ == "__main__":
    main()
