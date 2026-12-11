# Install Stack+ on a Mac

Run these commands from the Stack+ checkout in Bash or zsh, using Git, Python 3.11 or newer, and an existing Codex or OpenCode installation. The portable default described here exposes one skill called 01. The 225 selected methods have their own discovery and activation scopes. [Browse selections](stackplus-selections.md)

<a name="1-rehearse-the-one-skill-selection"></a><a name="2-try-one-skill-in-a-separate-home"></a>

## Try the installation and its rollback

```sh
preview=$(mktemp -d)
preview=$(cd "$preview" && pwd -P)
python3 native_setup.py install --only 01 --skip-vault \
  --home "$preview/home" --codex-home "$preview/home/.codex" --state "$preview/state"
python3 -m json.tool "$preview/state/native-profile.json"
"$preview/state/rollback.sh"
```

The profile should show `"names": ["01"]`. Running the printed rollback helper restores this disposable home. To rehearse another selection, use a new preview directory and the exact flags you plan to apply.

<a name="3-choose-the-permanent-selection"></a>

## Use it in your project

For a new shared root, run `python3 native_setup.py install --only 01`. Keep the rollback path it prints. Codex and OpenCode can discover the same shared skill under `~/.agents/skills`. Start an ordinary chat in your project and explicitly pick `$01` in Codex or `@01` in OpenCode. Ask for the outcome. You can change the requirement in the same conversation or say “turn 01 off.” [OpenCode adapter and Codex harness](OPENCODE.md) · [Two-turn skill discovery exercise](../evals/01/late-method/README.md)

The one-skill installer leaves your shell commands alone. Use `./stack+` inside the checkout, or its absolute path elsewhere. Codex discovery requires the signed-in Codex CLI on your PATH.

To try a specialist from a clean installation, stage it in the portable library and search from the checkout. Set `project` to the existing project where you’ll use it.

```sh
project=/absolute/path/to/your/project
library="${XDG_DATA_HOME:-$HOME/.local/share}/stackplus/library"
mkdir -p "$library"
./stack+ selections --stage conjecture-research "$library/conjecture-research"
./stack+ find --project "$project" --bundle conjecture-research --json "CaDiCaL"
```

For OpenCode, add `--host opencode` to the find command and its subsequent readback. Reopen a result with the same project, host and bundle, replacing the query and `--json` with `--method --read MATCH_ID`. The shared skill root still exposes only 01. Specialist dependencies belong in the project that needs them.

For an existing collection, inspect your shared and personal skill roots and retain a backup before replacing anything. Replacing a managed selection can retire omitted entries. Rehearse all additions you intend to retain together. The native installer accepts a custom `--codex-home` or the current `CODEX_HOME`. Keep project-specific skills and connectors in their owning project. [Selection and staging](stackplus-selections.md) · [Existing native profiles and optional bootstrap](REGISTRY.md) · [Recovery](RESTORE.md)

## Optional Obsidian knowledge base

A vault is a local folder of Markdown files. During first-time interactive native installation, choose **Skip**, **Use a folder I already have**, or **Create a vault with starter notes**. When installing for someone in chat, offer those same choices and ask for a folder only if they want one. Pass `--skip-vault`, `--vault "/path/to/Existing Vault"`, or `--create-vault "/path/to/New Vault"` with their native install command. An unattended install can omit all three.

To prepare the folder separately, run `./stack+ vault` in this checkout. You can also run `./stack+ vault --existing "/path/to/Existing Vault"` or `./stack+ vault --create "/path/to/New Vault"`. Choose a new name inside an existing parent folder. Existing vaults keep their own layout. New vaults include a home note, library, note template, index and canvas. For private knowledge, choose a location outside your public checkouts.

In Obsidian's vault switcher, choose **Open folder as vault** and select the folder shown by setup. In a new vault, open **Home**, follow **Library**, then copy **Templates/Knowledge Note.md** into **Library** to record a decision and its source. The notes also open in a Markdown editor. The standalone folder command is local. During native installation the selected path appears in the standard knowledge guidance. Host permissions govern access, and configuring the private writer is a separate opt-in. [Obsidian’s vault guide](https://help.obsidian.md/vault) · [Private knowledge writer](../integrations/knowledge-continuity/README.md)
