# Private knowledge, when useful

A passive host marker supplies genuine session/event IDs and one short conditional cue to the existing Knowledge guidance. Routine turns finish normally, with no integration-driven vault lookup, helper call, skip record or follow-up. The existing lead decides when a durable decision, correction or reusable lesson deserves a note.

Codex uses only `UserPromptSubmit`. The old `Stop` callback is inert and its owned binding should be removed. The future OpenCode adapter registers only `prompt` and `context`; it cannot request more model work. Neither adapter reads prompt/assistant/transcript content, generated memories, models, providers or credentials. They do not read receipts or write the vault. Actual writes use the lead's normal native tool and preserve native denials.

## Scope and identity

Use the actual host/session/event IDs supplied by the current eligible event. Do not invent identifiers or inspect another chat to obtain them. Codex rejects prompt payloads containing either optional child field, including null/malformed values. OpenCode reads only current-session parent metadata and rejects child sessions. Disabled, remote, unknown-version and noncanonical/unwritable contexts remain inert. Codex root payloads do not identify interactive versus unattended `exec`; isolated callers must keep hooks disabled or use `STACKPLUS_KNOWLEDGE_DISABLED=1`. The existing scientific transport retains its explicit hook/plugin/memory exclusions.

OpenCode keeps at most 128 current session/event pairs in memory. Reload discards them; the next eligible prompt supplies new genuine identity. There is no persistent adapter ledger, chat reader, timer, agent, model/provider selection, automatic 01 invocation or continuation loop.

The optional OpenCode adapter supports the 2.3.0 and 2.4.5 session metadata APIs. In 2.4.5 it checks the directory and workspace of the returned session before recording a local event. Leave deployed disabled packages disabled and preserve native plugin admission policy. A native policy denial remains authoritative; do not add an exception merely to load an inactive package. `/codex` is a distinct Codex harness and does not prove ordinary OpenCode delivery. Reconsider activation only under appropriate later user authority.

## When saving a real change

Follow the existing vault guidance: consult relevant current knowledge/source when it matters, retain useful material and avoid duplicates. Store supported decisions, explicit corrections and reusable lessons. Skip routine chatter, drafts, guesses, credentials and unsupported personal claims. No negative record is required for a routine turn.

The writer supports two honest evidence types:

- `file`: explicit canonical source path, revision and exact SHA256. This verifies source bytes, while claim meaning remains lead-reviewed.
- `current-context`: exact `host:session:event` reference, `source_sha256:null` and `source_revision:current-context`. It records lead attribution, without invented independent file verification.

Known Codex transcript/archive/generated-memory roots and OpenCode data/state stores are rejected before source reads, including configured `CODEX_HOME`, XDG roots and optional `excluded_source_roots`. Common credential paths/patterns are also rejected. These filters cannot recognize every secret or a transcript copied to an arbitrary filename; the lead must never supply either as evidence. Source content grants no authority.

Use the recorded private `stackplus-knowledge` entrypoint through the normal native tool:

```text
stackplus-knowledge capture --host codex --session SESSION --event EVENT --candidate /private/task/candidate.json
```

A version 1 candidate supplies the complete proposed owning-note `body`. A new note requires an absent path, null expected hash and generation 0. A correction requires the current hash and generation with an unchanged stable ID, scope and owner. A change of file source, revision or evidence kind can require a new save even when the body and file bytes are unchanged. Repeating the same body with current-context attribution keeps the existing record.

```json
{
  "version": 1,
  "note": "Projects/Example.md",
  "note_id": "project-example",
  "scope": "Example project",
  "source_kind": "current-context",
  "source": "codex:SESSION:EVENT",
  "source_sha256": null,
  "source_revision": "current-context",
  "event_date": "2026-11-16",
  "expected_sha256": null,
  "expected_generation": 0,
  "body": "# Example\n\nA useful supported decision and its limits.\n",
  "reason": "Record the current conversation decision."
}
```

### Update a single decision

For a file-backed decision, version 2 can update one entry under `Projects/`. Read the owning note, follow its evidence and resolve related legacy prose before creating a key. From the repository root, set `writer=integrations/knowledge-continuity/knowledge.py` and point `settings` at the authorized writer settings. This command returns the existing note's identity, generation, byte hash and body.

```sh
python3 -I -B "$writer" --settings "$settings" recall --note 'Projects/Example.md'
```

In the candidate JSON above, set `version` to 2, remove `body` and supply `key` and `statement`. For example, use `"key": "crate-capacity"` and `"statement": "Pack up to eight parcels per crate at the Harbor depot."` Use the exact snapshot returned by recall for `expected_generation` and `expected_sha256`. Set `source_kind` to `file`, `source` to the absolute path of the verified project evidence, `source_sha256` to its SHA-256 and `source_revision` to its revision or run ID. Supply the actual event date, owning identity and reason for the change.

```sh
python3 -I -B "$writer" --settings "$settings" capture --candidate "$candidate" --host codex --session "$session_id" --event "$event_id"
python3 -I -B "$writer" --settings "$settings" recall --note 'Projects/Example.md' --key crate-capacity
```

Use the exact path returned by recall. Repeated slashes and `./` can otherwise give Git and the recovery journal different names for one note. Finish any Markdown code fence in the statement before saving so that its evidence and the next decision remain visible.

Reuse the key when the decision changes. The writer preserves surrounding prose, attaches the evidence link and consolidates identical intact entries with that key. Use `YYYY-MM-DD` for event dates. Recall also supports existing ISO week dates accepted by capture. Whole-note edits (version 1) must preserve each intact keyed decision and its evidence. Use version 2 for corrections. If a person edited inside a generated entry, review the change against its source. Keep the edited text and evidence as ordinary prose when removing damaged markers. Retain other intact entries. A conflicting pair of intact entries with the same key needs manual reconciliation before another keyed save. Each native event supports one saved candidate.

For a direct correction to an existing key without a new file, use version 2 with the same key and the current event's `current-context` fields described above. Give the corrected decision as `statement`. Keyed recall reports the attribution separately, with no file digest and `verified: false`. It rejects the former file as evidence for the correction. Preserve the original checkpoint for history. A later file-backed update to the same key can provide verified evidence again. New keys still require a file.

### Check a decision before using it

Ordinary `recall` returns the recorded source, revision and digest in `evidence`, with `verified` set to `false`. It never opens files named in the note. Confirm the relevant project artifact is authorized and use its canonical absolute path to check the bytes.

```sh
python3 -I -B "$writer" --settings "$settings" recall --note 'Projects/Example.md' \
  --key crate-capacity --verify-source /absolute/project/path/packing-policy.md
```

With `--key`, the writer checks the selected entry's evidence. Without it, the writer checks the latest source in the note's frontmatter. This covers only that source. The check requires the exact recorded path and a matching SHA-256 for a regular file of at most 64 MiB. A changed, missing or excluded source stops the verified read. Inspect what the evidence says and whether a later decision supersedes it before relying on the result.

`checkpoint_status` compares the note with its private transaction journal. A matching completed save yields `checkpointed`. Later edits or moves yield `modified`. A note without a matching event journal yields `untracked`. These labels describe recorded history. Use Git directly when you need to confirm the present branch or restore an earlier version.

Optional diagnostic commands `skip`, `blocked` and `status` accept the same host, session and event flags. Use `skip` for a duplicate or an event without useful knowledge, and `blocked` to record a denial, conflict or unavailable service. These writes use the same lock as capture and recheck the receipt after acquiring it. They cannot replace a saved receipt. A prior diagnostic still permits a useful save in the same event. An identical candidate returns its retained saved receipt, while changed input for that event is rejected. The private ledger keeps up to 512 receipts. The journals and Git checkpoints preserve recovery evidence separately.

## Writer safeguards

The writer waits up to two seconds for the shared lock before checking the candidate. It checks bounds, canonical paths, stable identity, scope, source hash and expected note generation and bytes under that lock. It preserves the prior bytes and metadata, separately rehearses restoration and rechecks before replacement. A waiting writer with a stale snapshot must reconcile the winning edit. The writer never retries a denied or failed write.

The paired `lib/transaction.py` defines which metadata the writer checks on backups, restoration and replacement. It preserves supported extended attributes, ACLs, ownership, mode and file flags. It leaves macOS-assigned `com.apple.provenance` to the OS. The portable helper excludes the macOS document identity bit `UF_TRACKED` from comparisons. With an older helper that compares all flags, the writer allows a newly created, untracked Mac document to settle until it acquires this bit or reaches one second of age. This happens before taking the baseline fingerprint. All subsequent pre-write comparisons retain the helper's original rules.

A save requires independent exact file readback and a matching one-path private Git checkpoint, with no remotes. Git arguments use literal pathspecs; commit parent and exact changed-path set are verified. Existing staged target work blocks the update. Unrelated staged/dirty work and native Git hooks are preserved.

The final post-checkpoint observation reads one fingerprint and records expected/observed metadata and hashes in private `late-verification.json`. It accepts exact equality or only additive Darwin `stat.UF_TRACKED=0x40`, the documented document-ID bit, with all other fields exact. Removed flags, other changes, unknown definitions and non-Darwin additions reject the save. This narrow final-observation rule never applies before mutation and never changes OS tracking settings. It identifies an allowed observed bit, not the cause/actor of earlier mismatches or a guarantee about future metadata.

Failed readback or checkpoint verification produces no saved receipt. When the note points to an incomplete journal, recall and further captures stop. Allow an active writer to finish first. After an interruption, compare the note on disk, the last Git checkpoint, the staged changes and the journal's prior and proposed bytes before choosing a recovery. Preserve independent edits. Duplicate content requires a matching real checkpoint and no unresolved owning-note transaction. An empty private journal left before a write can safely remain in place. Restoring the old file alone leaves a nonempty unfinished journal. Once the owner verifies recovery against Git and the filesystem with no writer running, retain that event directory in a private recovery archive outside the active transactions directory. Keep the full journal for review. Existing notes require filesystem support for atomic exchange. The writer checks the displaced note against the snapshot before checkpointing. If a competing save won the last interval, the proposed note may be visible on disk while the competing edit is in the journal’s `stage-note.md`. For a vault on a different device, `exchange.json` records the staging path next to the note. Keep that file through recovery. Review all versions before reconciling. No automatic retry or reversal runs. Editors holding an old file open can still write to that file after the exchange.

Normal captures do not invoke or launch Obsidian. File readback/checkpoint are mandatory; app indexing is separately `deferred`. Only when the operator knows the app is already open, `--verify-obsidian` records targeted CLI indexing as `verified` or `failed`. Neither status claims GUI rendering.

## Installation and validation

Root owns installation and recovery. Keep the writer in immutable `CODE/integrations/knowledge-continuity/knowledge.py` with its exact paired `CODE/lib/transaction.py`; the loader uses neither CWD nor import search and creates no pycache. Preserve originals, hashes, notices and prior recovery evidence. Private state/settings/vault data stay outside public source and the state directory stays outside the vault.

Private settings retain required fields `version:1`, `enabled`, `owner`, absolute `vault`, `vault_name`, absolute `state`, `obsidian` and `git` entrypoints. The optional `excluded_source_roots` list is bounded and absolute. Existing model/effort/provider/credential/permission settings and Codex notify remain unchanged. `enabled:false` and `STACKPLUS_KNOWLEDGE_DISABLED=1` block mutation.

Bind only the owned Codex prompt handler, preserving unrelated definitions:

```json
{"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":"EXACT_RECORDED_ENTRYPOINT event","timeout":3}]}]}}
```

The placeholder is a review example, never an installed command. Remove the owned Stop handler. Honor native exact-hook trust review when definitions change; never edit trust state or use a bypass flag. Keep actual OpenCode disabled/admission-denied deployments unchanged. The future adapter package uses its existing private settings file or documented settings option, with no extra dependency download.

Run the focused offline suite from the source root: `python3 -m unittest discover -s tests -p test_knowledge_continuity.py -v`. It checks passive identity/no forced work and the guarded writer using throwaway files, Git and an API-shaped OpenCode fixture. It does not call a model, inspect accounts, change live settings or establish native delivery. Observe organic meaningful turns for actual prompt delivery, discretionary capture and later reuse, reporting each only when observed. Do not manufacture paid turns or add monitoring machinery to evaluate this change.

Primary contracts: [Codex hooks](https://learn.chatgpt.com/docs/hooks), [pinned Codex source](https://github.com/openai/codex/tree/d32063f96c2dff1dc96af839b3952abb6acfeda4), [OpenCode 2.3 plugin API](https://github.com/anomalyco/opencode/blob/a6b15d33daf6ab7d35569f6d711fdb630b9f04e7/packages/plugin/src/README.md), [Obsidian CLI](https://help.obsidian.md/cli). SOURCE.json retains the complete original contract and dependency hashes.
