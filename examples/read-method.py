"""Exercise Stack+ against the current Codex CLI without installing a shared skill."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
NAME = "design-specification-workflow"
SUPPORT = "upstream/skills/egm-review/METHOD.md"


def main():
    with TemporaryDirectory(prefix="stackplus-example-") as temp:
        project = Path(temp).resolve()
        data = project / "data"
        library = data / "stackplus/library"
        library.mkdir(parents=True)
        env = dict(os.environ, XDG_DATA_HOME=str(data))

        def run(*args):
            return subprocess.check_output(
                [sys.executable, "-B", ROOT / "stack+", *args],
                env=env, cwd=project, timeout=90,
            )

        stage = library / NAME
        run("selections", "--stage", NAME, stage)
        lookup = ("find", "--project", project, "--bundle", NAME)
        hits = json.loads(run(*lookup, "--json", SUPPORT))
        if len(hits) != 1:
            raise SystemExit("Expected one eligible review method. Check your Codex skill settings.")
        hit = hits[0]
        package = stage / "bundle/package"
        if Path(hit["path"]) != package / SUPPORT:
            raise SystemExit("The search returned a different document.")
        result = run(*lookup, "--method", "--read", hit["match_id"])
        for name in ("SKILL.md", SUPPORT):
            original = (ROOT / "addons" / NAME / name).read_bytes()
            if not original or original not in result:
                raise SystemExit(f"Incomplete read of {name}")
            print(f"Verified {name} ({len(original):,} bytes)")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Stack+ {exc.cmd[3]} failed. Check the error above and your Codex CLI access.") from None
    except subprocess.TimeoutExpired:
        raise SystemExit("Codex did not respond in time. Check the CLI and retry.") from None
