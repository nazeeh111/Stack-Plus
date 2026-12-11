# Stack+ selections

Select **01** once in a conversation and describe the finished outcome. The lead can use the host’s enabled skills and tools, look for a technique inside supporting files, and try an additional method when it could change the result. Elephant–Goldfish also works directly through `./stack+ review`. Existing grants and project-specific constraints apply throughout.

[The selection catalog](../registry/stackplus-selections.json) lists 225 methods and their intended scopes, plus 15 skill identities managed by their hosts. A source record gives the originating repository, commit and path. A checked-in adaptation identifies its directory in this checkout. Files shipped by a third party retain their own license and notices. Host-provided tools, account connections, large runtimes, project data and physical instruments have their own installation and access requirements.

## Run an X Factor investigation

X Factor is an autonomous research framework for algorithmic discovery, mathematical proof, and computational science. Start with a problem name or link. Choose when to receive explanations, practice a checked finding, or request a manuscript from the research record. The commands below stage the pinned skill and runtime and run a checked example. [X Factor source](https://github.com/nazeeh111/X-Factor)

```sh
tool="$PWD/stack+"
./stack+ selections x-factor --json
./stack+ selections --stage x-factor ../x-factor-workspace
cd ../x-factor-workspace/bundle/package
./research --native --run research-runs/smoke 'Represent 42 as a sum of three integer cubes.'
python3 xfactor.py report research-runs/smoke
```

The stage destination must be new. The Stack+ staging command uses Python 3.11 or newer. The staged X Factor workspace requires Python 3.10 or newer on macOS or Linux. The smoke test uses the shipped checker and should report `verified`.

To use an existing model CLI, run `./research "Your question" --model YOUR_COMMAND` inside the staged package. For a first checked run, the [model connection guide](https://github.com/nazeeh111/X-Factor/blob/2d34193d9d70540f62b7eb9ede65931778337a31/docs/connect.md) includes a working tool and verifier.

To install the staged engine in an existing research project, run its `research --setup --project /path/to/project`. Setup remembers when you want explanations and when you want to be consulted. You can connect an existing Obsidian vault, create a new one, or skip it. For a shared notebook with Stack+ starter notes, create it once with `./stack+ vault` in the Stack+ checkout, then select that folder in X Factor. After research, `research --save-note RUN` saves the checked result. Setup also offers three optional Stack+ skills for that project. Choose any, or skip to research. Use `--skills-dir DIR` when your host reads a different project skill directory. A host can run the staged skill on the original objective using the sibling engine. In the staged project, use the checkout path saved in `tool` above. Run both commands in the same shell with Codex on your PATH. For OpenCode include `--host opencode` on both.

```sh
"$tool" find --project "$PWD" --bundle x-factor --json "persistent X Factor investigation"
"$tool" find --project "$PWD" --bundle x-factor --method --read MATCH_ID
```

Replace `MATCH_ID` with the returned ID. Keep the skill with its sibling engine and save the research runs with that project.

If your installed `stack+ find --help` lists `--root`, you can open the staged skill from a different project while honoring that project's skill rules:

```sh
stack+ find --project /absolute/path/to/caller-project \
  --root /absolute/path/to/x-factor-workspace/bundle/package/.agents/skills \
  --bundle x-factor --json "persistent X Factor investigation"
```

Reuse those scope options with `--method --read MATCH_ID` to open the match. Give the host the matched skill path and the objective explicitly. Choose the run collection in the project where you want its evidence to live.

## Choose and stage one method

From the Stack+ checkout, search by native name, publisher, source path or scope:

```sh
./stack+ selections review-pcba --json
./stack+ selections google-drive --json
```

Use `--stage` with an exact name and a new directory to obtain a bundle without changing either host’s configuration. The destination’s parent must exist. To prepare an on-demand method in the local Stack+ library:

```sh
library="${XDG_DATA_HOME:-$HOME/.local/share}/stackplus/library"
mkdir -p "$library"
./stack+ selections --stage repo-presentation "$library/repo-presentation"
```

For a project-specific method, stage it inside the project. For example, run these commands from the checkout with `project` set to an existing project you own:

```sh
project=/absolute/path/to/your/project
mkdir -p "$project/.stackplus" "$project/.agents/skills"
./stack+ selections --stage review-pcba-package "$project/.stackplus/review-pcba-package"
ln -s ../../.stackplus/review-pcba-package/bundle/skills/review-pcba-package "$project/.agents/skills/review-pcba-package"
```

The explicit-only `reframe` method teaches source-verified vocabulary for a specific project and rewrites its brief. For native project selection, link the staged skill under `.agents/skills/reframe` for Codex or `.opencode/skills/reframe` for OpenCode. Select it by name in the host or use `./stack+ find --bundle reframe --explicit 'expert words'` for that request. Use `creative-reframing` when the intended result is an alternative approach.

The new link exposes that one method in the project. Use the host’s normal skill inventory to check eligibility there. The assembly method can open its publisher’s shared workflow and run the referenced project tool. Routine requests can use their direct project operations. To revert this opt-in, unlink the one project link you created. A staged bundle can remain available for inspection. A later stage requires a new destination and preserves existing files.

The staging routes use one normal source of truth per method:

- **122 base methods** use the public native builder, selecting the exact native ID in a temporary home. It applies the repository’s source-closure and naming adaptations.
- **28 methods** copy a complete checked-in bundle. The defensive review methods use static source inspection and conventional project tests.
- **75 publisher leaves** fetch an exact public Git commit and export the selected leaf, its declared shared support and available root notices. With a local Git object store, use `--source-checkout PATH` to select the pinned commit from it. Git may fetch missing objects in a partial clone. Reviewed links to unselected sibling methods and large publisher examples open their pinned source on GitHub.

The result has a `bundle/skills/NAME` entry, its `bundle/package/` material, and a `bundle/bundle.json` receipt with its source, scope and per-file digests. The instructions can be inspected without executing anything in the downloaded bundle. Selected methods have outcome-oriented descriptions that retain their existing native IDs. A publisher bundle can require an application, service or library for an actual operation. Check that operation against the project’s data in its consuming interface.

The catalog records the selected source and intended activation. Earlier broader profiles retain their original compatibility paths. The 225-method catalog is an on-demand library. Only deliberately chosen project or recurring entries belong in a host’s native list.

To check the installed UI polish package, open its staged `SKILL.md`, follow `references/refs.md`, and open an example image from that guide. The bundle receipt records the digest of each file. A representative assembly package also ran its shared command and produced a handoff whose placement CSV was reopened independently. The [late-method evaluation](../evals/01/late-method/README.md) exercises a separate question: what happens to the completed work when a skill becomes useful after the first turn?

The [acceptance handoff evaluation](../evals/01/acceptance-handoff/README.md) checks whether the desk can act on a calculated recommendation. Its controls cover signed, unsigned and subsequently altered evidence.
