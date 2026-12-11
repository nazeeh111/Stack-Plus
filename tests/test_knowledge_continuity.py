"""Offline transaction/privacy controls. Not evidence of native model delivery."""
from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "integrations/knowledge-continuity"
# macOS SDK sys/stat.h defines UF_TRACKED=0x40 for document-ID handling.
# This allowance is only for observations after capture has returned, never guards.
UF_TRACKED_LATER_OBSERVATION = 0x00000040
spec = importlib.util.spec_from_file_location("knowledge_continuity", SOURCE / "knowledge.py")
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)


class KnowledgeContinuityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="stackplus-knowledge-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.vault = self.root / "Knowledge"
        self.vault.mkdir()
        self.state = self.root / "state"
        self.state.mkdir()
        self.git = str(Path(shutil.which("git")).resolve())
        self.g("init", "-q")
        self.g("config", "user.name", "Fixture Owner")
        self.g("config", "user.email", "fixture@example.invalid")
        (self.vault / "existing.md").write_text("unchanged\n")
        self.g("add", "existing.md")
        self.g("commit", "-qm", "Initial fixture")
        self.obsidian = self.root / "obsidian"
        self.obsidian.write_text(f"#!{sys.executable}\nimport pathlib,sys\np=next(x[5:] for x in sys.argv if x.startswith('path='))\nsys.stdout.buffer.write(pathlib.Path(p).read_bytes())\n")
        self.obsidian.chmod(0o700)
        self.cfg = {"version": 1, "enabled": True, "owner": "Fixture Owner", "vault": str(self.vault), "vault_name": "Knowledge", "state": str(self.state), "obsidian": str(self.obsidian), "git": self.git}
        self.source = self.root / "source.md"
        self.source.write_text("Observed fixture decision supported by source.\n")
        self.candidate = {"version": 1, "note": "Projects/Fixture.md", "note_id": "project-fixture", "scope": "fixture project", "source_kind": "file", "source": str(self.source), "source_sha256": k.digest(self.source.read_bytes()), "source_revision": "fixture-v1", "event_date": "2026-11-15", "expected_sha256": None, "expected_generation": 0, "body": "# Fixture\n\nKeep supported decisions with their source.\n", "reason": "Record a verified reusable fixture decision."}

    def g(self, *args):
        return subprocess.run([self.git, *args], cwd=self.vault, capture_output=True, check=True).stdout

    def test_standalone_writer_saves_and_replays_outside_project(self):
        settings = self.root / "settings.json"
        settings.write_text(json.dumps(self.cfg))
        candidate = self.root / "candidate.json"
        candidate.write_text(json.dumps(self.candidate))
        (self.vault / "existing.md").write_text("keep staged bytes\n")
        self.g("add", "existing.md")
        (self.vault / "existing.md").write_text("keep working bytes\n")
        before = self.g("diff", "--cached", "--binary")
        command = [sys.executable, "-I", "-B", str(SOURCE / "knowledge.py"),
                   "--settings", str(settings), "capture", "--candidate", str(candidate),
                   "--host", "codex", "--session", "fixture-session", "--event", "fixture-event"]

        def invoke():
            result = subprocess.run(command, cwd=self.root, capture_output=True, timeout=30,
                                    env={"PATH": os.defpath, "GIT_CONFIG_NOSYSTEM": "1",
                                         "GIT_CONFIG_GLOBAL": os.devnull})
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            return json.loads(result.stdout)

        saved = invoke()
        note = (self.vault / self.candidate["note"]).read_bytes()
        meta, body = k.metadata(note)
        key = k.identity("codex", "fixture-session", "fixture-event")
        self.assertEqual((saved["status"], saved["key"], saved["note_sha256"]),
                         ("saved", key, k.digest(note)))
        self.assertEqual((meta["capture_event"], meta["source_sha256"], meta["generation"]),
                         (key, self.candidate["source_sha256"], "1"))
        self.assertEqual(body.strip(), self.candidate["body"].strip())
        self.assertEqual(self.g("show", "HEAD:" + self.candidate["note"]), note)
        self.assertEqual(invoke(), saved)
        self.assertEqual(self.g("rev-parse", "HEAD").decode().strip(), saved["checkpoint"])
        self.assertEqual(self.g("diff", "--cached", "--binary"), before)
        self.assertEqual((self.vault / "existing.md").read_text(), "keep working bytes\n")

    def test_writer_uses_own_dependency_without_touching_other_imports(self):
        before = list(sys.path)
        other = SimpleNamespace()
        with patch.dict(sys.modules, {"transaction_paths": other}):
            fs = k.filesystem_tools()
            self.assertEqual(fs.parent_identity.__globals__["__file__"], str(ROOT / "lib/transaction_paths.py"))
            self.assertIs(sys.modules["transaction_paths"], other)
            self.assertEqual(before, sys.path)

    def test_redirected_writer_dependency_rejects_before_creating_event_journal(self):
        library = self.root / "release/lib"
        library.mkdir(parents=True)
        (library / "transaction_paths.py").symlink_to(ROOT / "lib/transaction_paths.py")
        writer = library.parent / "integrations/knowledge-continuity/knowledge.py"
        with patch.object(k, "__file__", str(writer)), self.assertRaisesRegex(k.Rejected, "symlink/noncanonical"):
            self.save()
        self.assertFalse((self.state / "transactions" / k.identity("codex", "session1", "turn1")).exists())
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_reuse_private_empty_interrupted_journal(self):
        transactions = k.transaction_root(self.state)
        journal = transactions / k.identity("codex", "session1", "turn1")
        journal.mkdir(mode=0o700)
        self.assertEqual(self.save()["status"], "saved")
        self.assertTrue((self.vault / self.candidate["note"]).is_file())

    def test_preserve_partial_interrupted_journal(self):
        transactions = k.transaction_root(self.state)
        journal = transactions / k.identity("codex", "session1", "turn1")
        journal.mkdir(mode=0o700)
        (journal / "before.md").write_text("preexisting recovery evidence")
        with self.assertRaisesRegex(k.Rejected, "requires reviewed recovery"):
            self.save()
        self.assertEqual((journal / "before.md").read_text(), "preexisting recovery evidence")
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_duplicate_survives_unrelated_empty_journal_but_not_unknown_recovery_evidence(self):
        self.save()
        journal = self.state / "transactions" / k.identity("codex", "other", "event")
        journal.mkdir(mode=0o700)
        self.assertEqual(self.save(self.current(), event="repeat")["reason"], "duplicate")
        self.assertEqual(list(journal.iterdir()), [])
        (journal / "before.md").write_text("recovery evidence")
        with self.assertRaisesRegex(k.Rejected, "reviewed recovery"):
            self.save(self.current(), event="unknown")
        self.assertEqual((journal / "before.md").read_text(), "recovery evidence")

    def save(self, candidate=None, *, host="codex", event="turn1", verify=False):
        return k.capture(self.cfg, candidate or self.candidate, host, "session1", event, verify_obsidian=verify)

    def current(self, body=None):
        candidate = copy.deepcopy(self.candidate)
        raw = (self.vault / candidate["note"]).read_bytes()
        meta, _ = k.metadata(raw)
        candidate.update(expected_sha256=k.digest(raw), expected_generation=int(meta["generation"]))
        if body:
            candidate["body"] = body
        return candidate

    def test_keyed_capture_corrects_and_consolidates_without_replacing_author_text(self):
        self.save()
        note = self.vault / self.candidate["note"]

        def keyed(statement, key="dispatch-policy"):
            candidate = self.current()
            candidate.pop("body")
            return {**candidate, "version": 2, "key": key, "statement": statement}

        self.save(keyed("Use the north gate."), event="north")
        self.save(keyed("Use wire crates.", "crate-type"), event="crate")
        original = note.read_bytes()
        _, body = k.metadata(original)
        block = next((start, end) for key, start, end, _ in k.entries(body) if key == "dispatch-policy")
        author = "\n> Keep the author's exact spacing.  \n\n"
        note.write_bytes(original + author.encode() + body[slice(*block)].encode())
        corrected = keyed("Use the south gate.")
        saved = self.save(corrected, event="south")
        data = note.read_bytes()
        meta, updated = k.metadata(data)
        self.assertIn(author, updated)
        self.assertTrue(updated.startswith(self.candidate["body"]))
        self.assertNotIn("north gate", updated)
        self.assertIn("wire crates", updated)
        self.assertEqual(updated.count("<!-- stack+ entry dispatch-policy "), 1)
        current = k.recall(self.cfg, self.candidate["note"], "dispatch-policy")
        self.assertEqual(current["expected_generation"], int(meta["generation"]))
        self.assertEqual(current["expected_sha256"], k.digest(data))
        self.assertIn(self.source.as_uri(), current["content"])
        self.assertIn(self.candidate["source_sha256"], current["content"])
        self.assertIn("Use the south gate.", current["content"])
        self.assertEqual(self.save(corrected, event="south"), saved)
        duplicate = self.save(keyed("Use the south gate."), event="replayed-from-another-turn")
        self.assertEqual((duplicate["status"], duplicate["reason"]), ("skip", "duplicate"))
        self.assertEqual(self.g("show", "HEAD:" + self.candidate["note"]), data)

    def test_corrections_preserve_custom_properties_after_generated_fields(self):
        self.save()
        target = self.vault / self.candidate["note"]
        custom = ('# Team properties\nreview owner: Alice\nproject.reviews:\n  - Morgan\n'
                  'مراجعة: الجمعة\n"short label": Quartz\nnotes: |\n  source: author text  \n'
                  '\naliases:\n- Shipping Team\n# End of properties  \n')
        target.write_text(target.read_text().replace("\n---\n# Fixture", "\n" + custom + "---\n# Fixture"))
        keyed = self.current()
        keyed.pop("body")
        keyed.update(version=2, key="dispatch-policy", statement="South gate.")
        self.save(keyed, event="keyed")
        self.assertIn(custom, target.read_text())
        _, body = k.metadata(target.read_bytes())
        self.save(self.current(body + "\nReconciled.\n"), event="complete")
        self.assertIn("South gate.", k.recall(self.cfg, self.candidate["note"], "dispatch-policy")["content"])
        self.assertIn(custom, target.read_text())
        self.assertEqual(self.g("show", "HEAD:" + self.candidate["note"]), target.read_bytes())
        self.assertEqual(k.recall(self.cfg, self.candidate["note"], None)["expected_generation"], 3)

    def test_whole_note_edit_cannot_corrupt_omit_duplicate_or_hide_saved_decisions(self):
        keyed = {**self.candidate, "version": 2, "key": "bay", "statement": "Use the east bay."}
        keyed.pop("body")
        self.save(keyed)
        note = self.vault / keyed["note"]
        before = note.read_bytes()
        head = self.g("rev-parse", "HEAD")
        _, body = k.metadata(before)
        for i, proposed in enumerate(["Just a heading.", body.replace("east", "west"), body + body,
                                      "~~~md\n" + body + "~~~\n", body.split("<!-- /stack+")[0]]):
            with self.subTest(i=i):
                event = f"unsafe-{i}"
                with self.assertRaises(k.Rejected):
                    self.save(self.current(proposed), event=event)
                self.assertEqual(note.read_bytes(), before)
                self.assertEqual(self.g("rev-parse", "HEAD"), head)
                self.assertFalse((self.state / "transactions" / k.identity("codex", "session1", event)).exists())
        self.save(self.current("# Current\n\n" + body), event="prose")
        restored = k.recall(self.cfg, keyed["note"], "bay", verify_source=str(self.source))
        self.assertTrue(restored["evidence"]["verified"])

    def test_reviewed_repair_preserves_author_edit_and_unrelated_decision(self):
        c = {**self.candidate, "version": 2, "key": "bay", "statement": "East bay."}
        c.pop("body")
        self.save(c)
        other = {**self.current(), "version": 2, "key": "shift", "statement": "Early shift."}
        other.pop("body")
        self.save(other, event="shift")
        note = self.vault / c["note"]
        note.write_bytes(note.read_bytes().replace(b"East bay.", b"Curator: the bay is closed."))
        _, body = k.metadata(note.read_bytes())
        damaged, _, rest = body.partition(k.ENTRY_END)
        repaired = damaged.partition("\n")[2] + rest
        self.assertIn("Curator: the bay is closed.", repaired)
        self.save(self.current(repaired), event="reviewed-repair")
        saved = k.recall(self.cfg, c["note"], "shift", verify_source=str(self.source))
        self.assertTrue(saved["evidence"]["verified"])
        self.assertIn("Curator: the bay is closed.", note.read_text())

    def test_ambiguous_managed_properties_block_correction_without_writing(self):
        self.save()
        target = self.vault / self.candidate["note"]
        original = target.read_text()
        cases = ['"source": another', 'correction_reason : another', '  continued value']
        edits = [original.replace("\n---\n# Fixture", "\n" + extra + "\n---\n# Fixture") for extra in cases]
        for value in ("draft # preserve me", "'draft' # preserve me", "|\n  author text"):
            edits.append(original.replace(json.dumps(self.candidate["reason"]), value))
        for index, edited in enumerate(edits):
            with self.subTest(case=index):
                target.write_text(edited)
                with self.assertRaisesRegex(k.Rejected, "ambiguous managed"):
                    self.save(self.current("New body"), event=f"correction-{index}")
                self.assertEqual(target.read_text(), edited)

    def test_keyed_statement_cannot_swallow_evidence_with_a_markdown_fence(self):
        candidate = {**self.candidate, "version": 2, "key": "formula"}
        candidate.pop("body")
        for statement in ("~~~example\nvalue", "    ```py\nvalue\n~~~",
                          "Rule\n\n````\nvalue\n```", "~~~\nvalue\n~~~ extra"):
            with self.subTest(statement=statement):
                with self.assertRaisesRegex(k.Rejected, "unclosed Markdown code fence"):
                    self.save({**candidate, "statement": statement})
                self.assertFalse((self.vault / candidate["note"]).exists())
        statement = "Use `value` as follows.\n\n````py\nprint('```')\n````\n\n  ~~~example\nvalue\n~~~~"
        self.assertEqual(self.save({**candidate, "statement": statement})["status"], "saved")
        snapshot = k.recall(self.cfg, candidate["note"], "formula", verify_source=str(self.source))
        self.assertTrue(snapshot["content"].startswith(statement + "\n\n[Evidence]("))
        self.assertTrue(snapshot["evidence"]["verified"])

    def test_fenced_copies_are_author_examples(self):
        candidate = {**self.candidate, "key": "dispatch-policy", "statement": "Use the north gate."}
        entry = k.entry_body("", candidate)
        for opening, closing in (("````markdown", "````"), ("  ~~~example", " ~~~~  ")):
            example = opening + "\n" + entry + closing + "\n"
            body = example + entry
            fixed = k.entry_body(body, {**candidate, "statement": "Use the south gate."})
            self.assertTrue(fixed.startswith(example))
            self.assertEqual([(key, "south" in text) for key, _, _, text in k.entries(fixed)],
                             [("dispatch-policy", True)])
            with self.assertRaisesRegex(k.Rejected, "unclosed Markdown code fence"):
                k.entry_body(opening + "\n" + entry, candidate)

    def test_recall_requires_explicit_matching_source_and_detects_changed_evidence(self):
        self.save()
        note = self.candidate["note"]
        def read(**kw):
            return k.recall(self.cfg, note, None, **kw)

        with patch.object(k, "regular_bytes", wraps=k.regular_bytes) as opened:
            snapshot = read()
            self.assertEqual(snapshot["checkpoint_status"], "checkpointed")
            self.assertFalse(snapshot["evidence"]["verified"])
            with self.assertRaisesRegex(k.Rejected, "source path differs"):
                read(verify_source=str(self.root / "other.md"))
            self.assertNotIn(self.source, [call.args[0] for call in opened.call_args_list])
        self.assertTrue(read(verify_source=str(self.source))["evidence"]["verified"])
        self.cfg["excluded_source_roots"] = [str(self.root)]
        with self.assertRaisesRegex(k.Rejected, "cannot be file evidence"):
            read(verify_source=str(self.source))
        self.cfg.pop("excluded_source_roots")
        self.source.write_text("Superseded.\n")
        with self.assertRaisesRegex(k.Rejected, "source hash changed"):
            read(verify_source=str(self.source))
        self.source.unlink()
        with self.assertRaises(FileNotFoundError):
            read(verify_source=str(self.source))
        self.assertFalse(read()["evidence"]["verified"])

    def test_keyed_recall_verifies_its_own_footer_even_after_another_save(self):
        source = self.root / "Evidence 25% (été) #1.txt"
        source.write_text("East bay, crate 17.\n")
        first = {**self.candidate, "version": 2, "key": "bay", "statement": "East bay. [Other](file:///other)",
                 "source": str(source), "source_sha256": k.digest(source.read_bytes()), "source_revision": "Bay 1"}
        first.pop("body")
        self.save(first)
        second = {**self.current(), "version": 2, "key": "layout", "statement": "Blue markers."}
        second.pop("body")
        self.save(second, event="layout")
        note = self.candidate["note"]
        self.source.write_text("The layout changed.\n")
        info = k.recall(self.cfg, note, "bay", verify_source=str(source))
        self.assertEqual(info["evidence"], {"source": str(source), "revision": "Bay 1",
                                          "sha256": first["source_sha256"], "verified": True})
        with self.assertRaisesRegex(k.Rejected, "source path differs"):
            k.recall(self.cfg, note, "bay", verify_source=str(self.source))
        with self.assertRaisesRegex(k.Rejected, "source hash changed"):
            k.recall(self.cfg, note, None, verify_source=str(self.source))
        with self.assertRaisesRegex(k.Rejected, "source hash changed"):
            k.recall(self.cfg, note, "layout", verify_source=str(self.source))
        source.write_text("West bay.\n")
        with self.assertRaisesRegex(k.Rejected, "source hash changed"):
            k.recall(self.cfg, note, "bay", verify_source=str(source))

    def test_keyed_recall_accepts_the_same_iso_week_date_as_capture(self):
        candidate = {**self.candidate, "version": 2, "key": "ship", "statement": "East gate.",
                     "event_date": "2026-W50-5"}
        candidate.pop("body")
        self.save(candidate)
        result = k.recall(self.cfg, candidate["note"], "ship", verify_source=str(self.source))
        self.assertIn(candidate["event_date"], result["content"])
        self.assertTrue(result["evidence"]["verified"])

    def test_same_body_and_file_bytes_can_change_revision_location_or_attribution(self):
        self.save()
        note = self.candidate["note"]
        revision = {**self.current(), "source_revision": "reissued"}
        self.assertEqual(self.save(revision, event="revision")["generation"], 2)
        moved = self.root / "renamed.md"
        self.source.rename(moved)
        relocated = {**self.current(), "source_revision": "reissued", "source": str(moved)}
        self.assertEqual(self.save(relocated, event="moved")["generation"], 3)
        info = k.recall(self.cfg, note, None, verify_source=str(moved))
        self.assertEqual(info["evidence"]["revision"], "reissued")
        self.assertTrue(info["evidence"]["verified"])
        identical = {**self.current(), "source_revision": "reissued", "source": str(moved)}
        self.assertEqual(self.save(identical, event="identical")["reason"], "duplicate")
        context = {**self.current(), "source_kind": "current-context", "source": "codex:session1:context",
                   "source_revision": "current-context", "source_sha256": None}
        self.assertEqual(self.save(context, event="context")["reason"], "duplicate")
        target = self.vault / note
        target.write_bytes(target.read_bytes().replace(b'source_kind: "file"\n', b''))
        legacy = {**self.current(), "source_revision": "reissued", "source": str(moved)}
        self.assertEqual(self.save(legacy, event="legacy")["generation"], 4)
        self.assertEqual(k.metadata(target.read_bytes())[0]["source_kind"], "file")

    def test_concurrent_skip_and_blocked_cannot_overwrite_a_saved_receipt(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        writing, waiting, release = Event(), Event(), Event()
        original, acquire = k.atomic_json, k.acquire_writer
        def pause_save(path, data):
            if data.get("status") == "saved":
                writing.set()
                self.assertTrue(release.wait(8))
            original(path, data)
        def signal_lock(fd):
            if writing.is_set():
                waiting.set()
            acquire(fd)
        with patch.object(k, "atomic_json", side_effect=pause_save), patch.object(k, "acquire_writer", side_effect=signal_lock), \
                ThreadPoolExecutor(max_workers=3) as pool:
            capture = pool.submit(self.save)
            self.assertTrue(writing.wait(8))
            diagnostics = []
            try:
                for status, reason in (("skip", "duplicate"), ("blocked", "conflict")):
                    waiting.clear()
                    diagnostics.append(pool.submit(k.receipt, self.cfg, "codex", "session1", "turn1", status, reason=reason))
                    self.assertTrue(waiting.wait(1))
            finally:
                release.set()
            saved = capture.result()
            for task in diagnostics:
                with self.assertRaisesRegex(k.Rejected, "immutable"):
                    task.result()
        self.assertEqual(k.read_receipt(self.cfg, saved["key"]), saved)
        self.assertEqual(self.save(), saved)

    def test_keyed_capture_keeps_manual_edits_and_rejects_stale_or_ambiguous_entries(self):
        candidate = {**self.candidate, "version": 2, "key": "dispatch-policy", "statement": "North."}
        candidate.pop("body")
        self.save(candidate)
        note = self.vault / candidate["note"]
        data = note.read_bytes()
        candidate.update(expected_generation=1, expected_sha256=k.digest(data), statement="South.")
        edited = data.replace(b"North.", b"North until Monday.")
        note.write_bytes(edited)
        with self.assertRaisesRegex(k.Rejected, "precondition"):
            self.save(candidate, event="stale")
        candidate["expected_sha256"] = k.digest(edited)
        with self.assertRaisesRegex(k.Rejected, "author edits"):
            self.save(candidate, event="manually-modified")
        with self.assertRaisesRegex(k.Rejected, "author edits"):
            k.recall(self.cfg, candidate["note"], "dispatch-policy")
        self.assertEqual(k.recall(self.cfg, candidate["note"], None)["body"], k.metadata(edited)[1])
        self.assertEqual(k.recall(self.cfg, candidate["note"], None)["checkpoint_status"], "modified")
        self.assertEqual(note.read_bytes(), edited)
        alternate = k.entry_body("", candidate)
        note.write_bytes(data + alternate.encode())
        candidate["expected_sha256"] = k.digest(note.read_bytes())
        with self.assertRaisesRegex(k.Rejected, "conflicting"):
            self.save(candidate, event="ambiguous")
        with self.assertRaisesRegex(k.Rejected, "ambiguous"):
            k.recall(self.cfg, candidate["note"], "dispatch-policy")

    def assert_post_capture_snapshot(self, actual, expected):
        observed = copy.deepcopy(actual)
        flags = expected["metadata"]["flags"]
        self.assertIn(observed["metadata"]["flags"], (flags, flags | UF_TRACKED_LATER_OBSERVATION))
        observed["metadata"]["flags"] = flags
        self.assertEqual(observed, expected)

    def test_later_snapshot_allowance_is_additive_tracked_bit_only(self):
        expected = {"kind": "file", "sha256": "a" * 64, "metadata": {"flags": 1, "mode": 0o640, "uid": 1000, "gid": 1000, "acl_sha256": "b" * 64, "xattrs": {"user.fixture": "c" * 64}}}
        additive = copy.deepcopy(expected)
        additive["metadata"]["flags"] |= UF_TRACKED_LATER_OBSERVATION
        self.assert_post_capture_snapshot(additive, expected)
        for changed_flags in (0, 128, 129, 193):
            bad = copy.deepcopy(expected); bad["metadata"]["flags"] = changed_flags
            with self.subTest(flags=changed_flags), self.assertRaises(AssertionError):
                self.assert_post_capture_snapshot(bad, expected)
        with self.assertRaises(AssertionError):
            self.assert_post_capture_snapshot(expected, additive)  # A removed tracked bit is forbidden.
        for field, value in (("mode", 0o600), ("uid", 1001), ("gid", 1001), ("acl_sha256", "d" * 64), ("xattrs", {})):
            bad = copy.deepcopy(additive); bad["metadata"][field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                self.assert_post_capture_snapshot(bad, expected)
        bad = copy.deepcopy(additive); bad["sha256"] = "e" * 64
        with self.assertRaises(AssertionError): self.assert_post_capture_snapshot(bad, expected)

    def test_late_checkpoint_observation_is_one_read_with_private_evidence(self):
        expected = {"kind": "file", "sha256": "a" * 64, "metadata": {"flags": 1, "mode": 0o640, "uid": 1000, "gid": 1000, "acl_sha256": "b" * 64, "xattrs": {"user.fixture": "c" * 64}}}
        observed = copy.deepcopy(expected); observed["metadata"]["flags"] |= 0x40
        fake = SimpleNamespace(fingerprint=Mock(return_value=observed))
        journal = self.state / "one-observation"; journal.mkdir()
        with patch.object(k.sys, "platform", "darwin"), patch.object(k.stat, "UF_TRACKED", 0x40, create=True):
            result, classification = k.verify_late_checkpoint(fake, self.root / "fixture.md", expected, journal)
        self.assertIs(result, observed)
        self.assertEqual(classification, "darwin-uf-tracked-added")
        self.assertEqual(fake.fingerprint.call_count, 1)
        proof = k.load_json(journal / "late-verification.json")
        self.assertEqual((proof["expected"], proof["observed"]), (expected, observed))
        self.assertEqual(proof["phase"], "post-checkpoint")

    def test_late_checkpoint_allowance_rejects_all_other_changes_and_unknown_platform(self):
        expected = {"kind": "file", "sha256": "a" * 64, "metadata": {"flags": 1, "mode": 0o640, "uid": 1000, "gid": 1000, "acl_sha256": "b" * 64, "xattrs": {"user.fixture": "c" * 64}}}
        observed = copy.deepcopy(expected); observed["metadata"]["flags"] |= 0x40
        with patch.object(k.sys, "platform", "darwin"), patch.object(k.stat, "UF_TRACKED", 0x40, create=True):
            self.assertEqual(k.late_checkpoint_result(expected, expected), "exact")
            self.assertEqual(k.late_checkpoint_result(expected, observed), "darwin-uf-tracked-added")
            self.assertEqual(k.late_checkpoint_result(observed, expected), "rejected")
            for flags in (0, 0x40, 0x81, 0xC1):
                bad = copy.deepcopy(observed); bad["metadata"]["flags"] = flags
                self.assertEqual(k.late_checkpoint_result(expected, bad), "rejected")
            for key, value in (("mode", 0o600), ("uid", 1001), ("gid", 1001), ("acl_sha256", "d" * 64), ("xattrs", {})):
                bad = copy.deepcopy(observed); bad["metadata"][key] = value
                self.assertEqual(k.late_checkpoint_result(expected, bad), "rejected")
            bad = copy.deepcopy(observed); bad["sha256"] = "e" * 64
            self.assertEqual(k.late_checkpoint_result(expected, bad), "rejected")
            journal = self.state / "rejected-observation"; journal.mkdir()
            with self.assertRaises(k.Rejected):
                k.verify_late_checkpoint(SimpleNamespace(fingerprint=lambda _: bad), self.root / "fixture.md", expected, journal)
            self.assertEqual(k.load_json(journal / "late-verification.json")["result"], "rejected")
        with patch.object(k.sys, "platform", "linux"):
            self.assertEqual(k.late_checkpoint_result(expected, observed), "rejected")
        with patch.object(k.sys, "platform", "darwin"), patch.object(k.stat, "UF_TRACKED", 0x80, create=True):
            self.assertEqual(k.late_checkpoint_result(expected, observed), "rejected")

    @unittest.skipUnless(sys.platform == "darwin", "Darwin checkpoint tracking seam")
    def test_checkpoint_tracking_addition_seam_preserves_bytes_and_saves_honest_receipt(self):
        fs = k.filesystem_tools(); original_fp = fs.fingerprint; original_run = k.run
        target = self.vault / self.candidate["note"]; phase = {"checkpointed": False}
        def observation(path):
            value = original_fp(path)
            if path == target and value.get("kind") == "file":
                value = copy.deepcopy(value); value["metadata"]["flags"] &= ~0x40
                if phase["checkpointed"]: value["metadata"]["flags"] |= 0x40
            return value
        def command(argv, **kwargs):
            result = original_run(argv, **kwargs)
            if "commit" in argv: phase["checkpointed"] = True
            return result
        fs.fingerprint = observation
        with patch.object(k, "filesystem_tools", return_value=fs), patch.object(k, "run", side_effect=command):
            result = self.save()
        proof = k.load_json(self.state / "transactions" / result["key"] / "late-verification.json")
        self.assertEqual(result["late_verification"], "darwin-uf-tracked-added")
        self.assertEqual((proof["expected"]["metadata"]["flags"], proof["observed"]["metadata"]["flags"]), (0, 0x40))
        self.assertEqual(self.g("show", "HEAD:" + self.candidate["note"]), target.read_bytes())
        # The old unchanged exact comparator rejects this deterministic final seam.
        old_fs = k.filesystem_tools(); old_fs.fingerprint = lambda _: proof["observed"]
        with self.assertRaises(ValueError): old_fs.same(target, proof["expected"])

    def test_prewrite_tracked_bit_change_is_still_rejected_before_replacement(self):
        self.save()
        candidate = self.current("# Fixture\n\nPrewrite concurrent-flag control.\n")
        target = self.vault / candidate["note"]; before = target.read_bytes(); head = self.g("rev-parse", "HEAD")
        fs = k.filesystem_tools(); original_fp = fs.fingerprint; original_json = k.atomic_json; phase = {"prepared": False}
        def observation(path):
            value = original_fp(path)
            if value.get("kind") == "file":
                value = copy.deepcopy(value); value["metadata"]["flags"] &= ~0x40
                if path == target and phase["prepared"]: value["metadata"]["flags"] |= 0x40
            return value
        def transaction_written(path, data):
            original_json(path, data)
            if path.name == "transaction.json": phase["prepared"] = True
        fs.fingerprint = observation
        with patch.object(k, "filesystem_tools", return_value=fs), patch.object(k, "atomic_json", side_effect=transaction_written), patch.object(k, "verify_late_checkpoint", wraps=k.verify_late_checkpoint) as final_check:
            with self.assertRaisesRegex(ValueError, "Concurrent change"):
                self.save(candidate, event="prewrite-flag")
            self.assertEqual(final_check.call_count, 0)
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(self.g("rev-parse", "HEAD"), head)
        self.assertIsNone(k.read_receipt(self.cfg, k.identity("codex", "session1", "prewrite-flag")))

    def test_save_requires_matching_file_and_private_path_checkpoint(self):
        result = self.save()
        raw = (self.vault / self.candidate["note"]).read_bytes()
        self.assertEqual(result["status"], "saved")
        self.assertEqual(result["obsidian_index"], "deferred")
        self.assertEqual(result["note_sha256"], k.digest(raw))
        self.assertEqual(self.g("show", "HEAD:" + self.candidate["note"]), raw)
        journal = self.state / "transactions" / result["key"]
        self.assertEqual((journal / "before.md").read_bytes(), (journal / "restore-rehearsal.md").read_bytes())
        self.assertEqual(self.g("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").decode().strip(), self.candidate["note"])
        self.assertNotIn("co-authored", self.g("log", "-1", "--format=%B").decode().lower())

    def test_closed_app_route_never_calls_obsidian(self):
        self.cfg["obsidian"] = str(self.root / "absent-app-command")
        self.assertEqual(self.save()["obsidian_index"], "deferred")

    def test_explicit_native_readback_success_and_failure_separate_from_persistence(self):
        self.assertEqual(self.save(verify=True)["obsidian_index"], "verified")
        self.obsidian.write_text("#!/bin/sh\nexit 17\n")
        result = self.save(self.current("# Fixture\n\nCorrection.\n"), event="turn2", verify=True)
        self.assertEqual((result["status"], result["obsidian_index"]), ("saved", "failed"))

    def test_replayed_event_and_both_host_duplicate_do_not_increment(self):
        first = self.save()
        self.assertEqual(self.save(), first)
        checkpoint = self.g("rev-parse", "HEAD")
        duplicate = self.save(self.current(), host="opencode", event="message2")
        self.assertEqual((duplicate["status"], duplicate["reason"]), ("skip", "duplicate"))
        self.assertEqual(self.g("rev-parse", "HEAD"), checkpoint)
        altered = copy.deepcopy(self.candidate)
        altered["body"] = "# Different body"
        with self.assertRaises(k.Rejected): self.save(altered)

    def test_optional_skip_does_not_prevent_later_useful_same_event_capture(self):
        k.receipt(self.cfg, "codex", "session1", "turn1", "skip", reason="no-useful-knowledge")
        saved = self.save()
        self.assertEqual(saved["status"], "saved")
        self.assertEqual(self.save(), saved)
        changed = {**self.candidate, "body": "# Different later input\n"}
        with self.assertRaises(k.Rejected): self.save(changed)
        self.assertEqual(k.read_receipt(self.cfg, saved["key"]), saved)

    def test_optional_duplicate_skip_can_be_followed_by_same_event_correction(self):
        self.save(event="initial")
        duplicate = self.save(self.current(), event="later")
        self.assertEqual((duplicate["status"], duplicate["reason"]), ("skip", "duplicate"))
        correction = self.current("# Fixture\n\nA useful later correction.\n")
        saved = self.save(correction, event="later")
        self.assertEqual((saved["status"], saved["generation"]), ("saved", 2))

    def test_correction_preserves_stable_id_aliases_and_preimage(self):
        self.save()
        note = self.vault / self.candidate["note"]
        note.write_text(note.read_text().replace("\n---\n# Fixture", '\naliases:\n- Fixture alias\n---\n# Fixture'))
        before = note.read_bytes()
        result = self.save(self.current("# Fixture\n\nCorrected conclusion.\n"), host="opencode", event="message2")
        meta, body = k.metadata(note.read_bytes())
        self.assertEqual(meta["note_id"], "project-fixture")
        self.assertEqual(meta["generation"], "2")
        self.assertIn("Fixture alias", note.read_text())
        self.assertIn("generation 1", meta["supersedes"])
        self.assertEqual((self.state / "transactions" / result["key"] / "before.md").read_bytes(), before)

    def test_legacy_project_correction_preserves_preconditions_and_checkpoints(self):
        self.save()
        rel = self.candidate["note"]
        note = self.vault / rel
        stale = self.current("# Updated project decision\n")
        previous = note.read_bytes().replace(b'state: "current"', b"state: in-progress")
        note.write_bytes(previous)
        self.g("commit", "-qam", "Fixture legacy project state")
        before = self.g("rev-parse", "HEAD")
        reviewed = self.current(stale["body"])

        wrong = [
            stale,
            {**reviewed, "expected_generation": 0},
            {**reviewed, "scope": "Unrelated project"},
            {**reviewed, "note_id": "unrelated-project"},
            {**reviewed, "source_sha256": "0" * 64},
        ]
        for index, candidate in enumerate(wrong):
            with self.subTest(index=index), self.assertRaises(k.Rejected):
                self.save(candidate, event=f"legacy-denied-{index}")
            self.assertEqual(note.read_bytes(), previous)
            self.assertEqual(self.g("rev-parse", "HEAD"), before)
            self.assertIsNone(k.read_receipt(self.cfg, k.identity("codex", "session1", f"legacy-denied-{index}")))

        saved = self.save(reviewed, event="legacy-correction")
        after = note.read_bytes()
        meta, body = k.metadata(after)
        self.assertEqual((meta["state"], meta["generation"]), ("current", "2"))
        for field in ("note_id", "scope", "source_sha256"):
            self.assertEqual(meta[field], reviewed[field])
        self.assertEqual(body.strip(), reviewed["body"].strip())
        self.assertEqual(saved["note_sha256"], k.digest(after))
        self.assertEqual(self.g("rev-parse", "HEAD^"), before)
        self.assertEqual(self.g("show", "HEAD^:" + rel), previous)
        self.assertEqual(self.g("show", "HEAD:" + rel), after)
        self.assertEqual(self.save(reviewed, event="legacy-correction"), saved)

    def test_legacy_state_is_rejected_outside_projects(self):
        candidate = {**self.candidate, "note": "Reference/Fixture.md"}
        self.save(candidate)
        note = self.vault / candidate["note"]
        previous = note.read_bytes().replace(b'state: "current"', b"state: in-progress")
        note.write_bytes(previous)
        before = self.g("rev-parse", "HEAD")
        reviewed = {**candidate, "expected_sha256": k.digest(previous),
                    "expected_generation": 1, "body": "# Unsupported legacy state\n"}
        with self.assertRaisesRegex(k.Rejected, "precondition"):
            self.save(reviewed, event="outside-projects")
        self.assertEqual(note.read_bytes(), previous)
        self.assertEqual(self.g("rev-parse", "HEAD"), before)

    def test_unrelated_staged_and_dirty_bytes_preserved(self):
        (self.vault / "staged.md").write_text("staged private work\n")
        self.g("add", "staged.md")
        (self.vault / "existing.md").write_text("dirty private work\n")
        staged = self.g("diff", "--cached", "--binary")
        self.save()
        self.assertEqual(self.g("diff", "--cached", "--binary"), staged)
        self.assertEqual((self.vault / "existing.md").read_bytes(), b"dirty private work\n")

    def test_stale_generation_scope_source_and_hash_reject_without_writes(self):
        self.save()
        good = self.current("# Correction\n")
        before = (self.vault / good["note"]).read_bytes()
        for field, value in [("expected_generation", 99), ("scope", "other scope"), ("expected_sha256", "0"*64), ("source_sha256", "0"*64), ("note_id", "wrong-note")]:
            with self.subTest(field=field):
                bad = {**good, field: value}
                with self.assertRaises(k.Rejected): self.save(bad, event="bad" + field)
                self.assertEqual((self.vault / good["note"]).read_bytes(), before)

    def test_conflict_appearing_during_preparation_is_preserved(self):
        self.save()
        candidate = self.current("# Correction\n")
        note = self.vault / candidate["note"]
        original = k.atomic_json
        def racing(path, data):
            original(path, data)
            if path.name == "transaction.json": note.write_text("user's newer independent bytes\n")
        with patch.object(k, "atomic_json", side_effect=racing):
            with self.assertRaisesRegex(k.Rejected, "changed during preparation"):
                self.save(candidate, event="race")
        self.assertEqual(note.read_bytes(), b"user's newer independent bytes\n")

    def test_native_git_hook_denial_is_not_bypassed_or_reported_saved(self):
        hook = self.vault / ".git/hooks/pre-commit"
        hook.write_text("#!/bin/sh\nexit 17\n"); hook.chmod(0o700)
        with self.assertRaises(k.Rejected): self.save()
        self.assertIsNone(k.read_receipt(self.cfg, k.identity("codex", "session1", "turn1")))
        self.assertTrue((self.state / "transactions" / k.identity("codex", "session1", "turn1") / "candidate.md").exists())
        self.assertNotIn("Fixture.md", self.g("ls-tree", "-r", "--name-only", "HEAD").decode())
        with self.assertRaisesRegex(k.Rejected, "unresolved transaction"):
            k.recall(self.cfg, self.candidate["note"], None)

    def test_incomplete_journal_blocks_keyed_and_full_reads_and_new_writes(self):
        candidate = {**self.candidate, "version": 2, "key": "arrival", "statement": "Use the east gate."}
        candidate.pop("body")
        original = k.atomic_json
        def interrupt(path, data):
            if path.name == "stage.json":
                raise OSError("interruption after replacement and before stage record")
            original(path, data)
        with patch.object(k, "atomic_json", side_effect=interrupt), self.assertRaises(OSError):
            self.save(candidate)
        for key in ("arrival", None):
            with self.assertRaisesRegex(k.Rejected, "unresolved transaction"):
                k.recall(self.cfg, candidate["note"], key, verify_source=str(self.source))
        with self.assertRaisesRegex(k.Rejected, "unresolved transaction"):
            self.save(self.current("# A different candidate\n"), event="later")
        self.assertIn("Use the east gate.", (self.vault / candidate["note"]).read_text())

    def test_wait_is_before_preparation_and_only_for_lock_contention(self):
        with patch.object(k.fcntl, "flock", side_effect=[BlockingIOError(), None]) as lock, \
                patch.object(k, "prepare", wraps=k.prepare) as prepare:
            self.assertEqual(self.save()["status"], "saved")
        self.assertEqual(lock.call_count, 2)
        self.assertEqual(prepare.call_count, 1)
        with patch.object(k.fcntl, "flock", side_effect=PermissionError()) as lock:
            with self.assertRaises(PermissionError):
                self.save(event="denied")
        self.assertEqual(lock.call_count, 1)

    def test_tracking_wait_uses_only_first_second_of_new_darwin_documents(self):
        target = Mock()
        fresh = SimpleNamespace(st_birthtime=10.0, st_mode=0o100600, st_flags=0)
        tracked = SimpleNamespace(st_birthtime=10.0, st_mode=0o100600, st_flags=0x40)
        with patch.object(k.sys, "platform", "darwin"), patch.object(k.stat, "UF_TRACKED", 0x40, create=True), \
                patch.object(k.time, "time", return_value=10.5), patch.object(k.time, "sleep") as wait:
            target.lstat.side_effect = [fresh, tracked]
            k.wait_for_tracking(target)
            wait.assert_called_once_with(0.025)
            wait.reset_mock()
            target.lstat.side_effect = [tracked, fresh]
            k.wait_for_tracking(target)
            with patch.object(k.time, "time", return_value=12.0):
                k.wait_for_tracking(target)
            wait.assert_not_called()
        with patch.object(k.sys, "platform", "linux"):
            k.wait_for_tracking(target)

    def test_checkpoint_wrong_bytes_never_get_saved_receipt(self):
        real_run = k.run
        def wrong(argv, **kwargs):
            if "show" in argv: return b"wrong checkpoint"
            return real_run(argv, **kwargs)
        with patch.object(k, "run", side_effect=wrong):
            with self.assertRaisesRegex(k.Rejected, "checkpoint bytes mismatch"): self.save()
        self.assertIsNone(k.read_receipt(self.cfg, k.identity("codex", "session1", "turn1")))

    def test_writer_lock_conflict_does_not_touch_note(self):
        import fcntl
        with (self.state / "writer.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(BlockingIOError): self.save()
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_identity_scan_limits_and_windows_line_endings(self):
        other = self.vault / "Other.md"
        check = lambda: k.stable_id_available(self.vault, self.vault / "New.md", "project-new")
        other.write_bytes(b"---\r\nnote_id: project-new\r\n---\r\n")
        with self.assertRaisesRegex(k.Rejected, "stable note ID"):
            check()
        for key in ["note_id", "'note_id'", '"note_id"']:
            other.write_bytes(('\ufeff---\n' + key + ' :   "project-new" # retained by Obsidian\n---\n').encode())
            with self.assertRaisesRegex(k.Rejected, "stable note ID"):
                check()
        other.write_bytes(b"---\n---\n")
        check()
        other.write_bytes(b'---\ntitle: "A lab" # annotation\n---\n')
        check()
        other.write_bytes(b'---\nnote_id: other\nnote_id: project-new\n---\n')
        with self.assertRaisesRegex(k.Rejected, "ambiguous"):
            check()
        # Stop at the closing delimiter. Body bytes are never parsed as properties.
        other.write_bytes(b"---\nnote_id: other\n---\n\xff\nnote_id: project-new\n")
        check()
        other.write_bytes(b"---\n" + b"x" * (8192 - 9) + b"\n---\n")
        check()
        other.write_bytes(b"---\n" + b"x" * (8192 - 8) + b"\n---\n")
        with self.assertRaisesRegex(k.Rejected, "bound"):
            check()

    def test_noncanonical_note_path_rejected_before_checkpoint_or_journal(self):
        head = self.g("rev-parse", "HEAD")
        for note in ("Projects//Fixture.md", "Projects/./Fixture.md",
                     "./Projects/Fixture.md", "Projects/Fixture.md/"):
            with self.subTest(note=note):
                with self.assertRaisesRegex(k.Rejected, "vault-relative"):
                    self.save({**self.candidate, "note": note})
                self.assertEqual(self.g("rev-parse", "HEAD"), head)
                self.assertFalse((self.vault / self.candidate["note"]).exists())
                self.assertFalse((self.state / "transactions" / k.identity("codex", "session1", "turn1")).exists())
        self.assertEqual(self.save()["status"], "saved")

    def test_first_project_capture_with_starter_vault_and_existing_drafts(self):
        shutil.copytree(ROOT / "templates/vault", self.vault, dirs_exist_ok=True)
        template = self.vault / "Templates/Knowledge Note.md"
        self.assertNotIn("note_id:", template.read_text())
        # Older vaults can still have the original template and copies with
        # real author text. Upgrading the writer must not require editing them.
        previous = template.read_text().replace("---\n", "---\nnote_id:\n", 1)
        (template.parent / "Old template.md").write_text(previous)
        draft = self.vault / "Library/Working notes.md"
        draft.write_bytes((previous + "\nAuthor's draft.\n").replace("\n", "\r\n").encode())
        self.g("add", ".")
        self.g("commit", "-qm", "Existing starter and draft")
        before = {path: path.read_bytes() for path in self.vault.rglob("*.md")}
        self.source.write_text("Use metres.\n")
        candidate = {**self.candidate, "version": 2, "key": "units", "statement": "Use metres.",
                     "source_sha256": k.digest(self.source.read_bytes())}
        candidate.pop("body")
        saved = self.save(candidate)
        self.assertEqual(saved["status"], "saved")
        snapshot = k.recall(self.cfg, candidate["note"], "units", verify_source=str(self.source))
        self.assertTrue(snapshot["evidence"]["verified"])
        self.assertIn("Use metres.", snapshot["content"])
        self.assertEqual(snapshot["checkpoint_status"], "checkpointed")
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)

    def test_draft_id_cannot_hide_an_existing_or_ambiguous_identity(self):
        other = self.vault / "Draft.md"
        for field in ("note_id: project-fixture", "note_id: [project-fixture]", "note_id: {id: project-fixture}",
                      "note_id:\nnote_id: project-fixture",
                      "note_id:\n  project-fixture", "note_id:\n\n  project-fixture",
                      "note_id: >-\n  project-fixture", "note_id: &id project-fixture",
                      "note_id: # continued below\n  project-fixture"):
            with self.subTest(field=field):
                other.write_text(f"---\n{field}\nstate: draft\n---\n")
                with self.assertRaisesRegex(k.Rejected, "stable note ID"):
                    k.prepare(self.cfg, self.candidate, "codex", "session1", "turn1")
                self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_duplicate_stable_id_at_another_path_and_unknown_state_rejected(self):
        self.save()
        bad = {**self.candidate, "note": "Projects/Duplicate.md"}
        with self.assertRaisesRegex(k.Rejected, "stable note ID"):
            k.prepare(self.cfg, bad, "opencode", "session2", "event2")
        note = self.vault / self.candidate["note"]
        note.write_text(note.read_text().replace('state: "current"', 'state: "unrecognized"'))
        with self.assertRaises(k.Rejected): self.save(self.current("# Correction\n"), event="wrong-state")

    def test_receipt_ledger_bounded_and_saved_receipt_cannot_be_overwritten(self):
        for n in range(513):
            key = k.identity("codex", "session1", f"turn{n}")
            k.atomic_json(self.state / "receipts" / (key + ".json"), {"version": 1, "key": key, "host": "codex", "status": "skip"})
        k.receipt(self.cfg, "codex", "session1", "latest", "skip", reason="no-useful-knowledge")
        self.assertEqual(len(list((self.state / "receipts").glob("*.json"))), 512)
        self.save()
        with self.assertRaisesRegex(k.Rejected, "immutable"):
            k.receipt(self.cfg, "codex", "session1", "turn1", "skip", reason="duplicate")

    def test_remote_or_staged_target_denies_before_mutation(self):
        self.g("remote", "add", "fixture", "https://example.invalid/private")
        with self.assertRaises(k.Rejected): self.save()
        self.assertFalse((self.vault / self.candidate["note"]).exists())
        self.g("remote", "remove", "fixture")
        self.save()
        candidate = self.current("# Changed\n")
        self.g("add", "-f", "--", self.candidate["note"])
        note = self.vault / self.candidate["note"]
        note.write_bytes(note.read_bytes() + b"user staged change\n")
        self.g("add", "--", self.candidate["note"])
        with self.assertRaises(k.Rejected): self.save(self.current("# Another\n"), event="staged")

    def test_current_context_is_attribution_without_invented_file_verification(self):
        candidate = {**self.candidate, "source_kind": "current-context", "source": "codex:session1:turn1", "source_sha256": None, "source_revision": "current-context"}
        self.save(candidate)
        note = (self.vault / candidate["note"]).read_text()
        self.assertIn("no independent file verification", note)
        self.assertIn('source_sha256: null', note)
        bad = {**candidate, "source": "codex:other:other"}
        with self.assertRaises(k.Rejected): k.prepare(self.cfg, bad, "codex", "session1", "new")

    def test_symlink_traversal_fifo_credential_and_false_booleans_rejected(self):
        other = self.root / "outside.md"; other.write_text("protected\n")
        (self.vault / "linked.md").symlink_to(other)
        fifo = self.root / "fifo"; os.mkfifo(fifo)
        variants = [{"note": "../outside.md"}, {"note": "linked.md"}, {"source": str(fifo)}, {"source": str(self.root / "auth.json")}, {"expected_generation": False}, {"version": True}, {"body": "token sk-proj-" + "a"*30}]
        for changed in variants:
            with self.subTest(changed=list(changed)):
                with self.assertRaises((k.Rejected, OSError)):
                    k.prepare(self.cfg, {**self.candidate, **changed}, "codex", "session1", "turn1")
        self.assertEqual(other.read_text(), "protected\n")

    def test_codex_passive_identity_has_no_state_lookup_or_routine_work(self):
        class Payload(dict):
            def get(self, key, default=None):
                if key in {"prompt", "transcript_path", "last_assistant_message", "model"}:
                    raise AssertionError("content-bearing field accessed")
                return super().get(key, default)
        payload = Payload(hook_event_name="UserPromptSubmit", cwd=str(self.root), session_id="session1", turn_id="turn1", prompt="NEVER_COPY", transcript_path="/not/readable")
        with patch.object(k, "read_receipt", side_effect=AssertionError("receipt lookup")), patch.object(k, "receipt", side_effect=AssertionError("routine receipt")), patch.object(k, "regular_bytes", side_effect=AssertionError("file read")):
            result = k.event(self.cfg, payload)
        output = result["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(output.splitlines()[0], "Knowledge event: host=codex session=session1 event=turn1.")
        self.assertEqual(output.splitlines()[1], k.CUE)
        self.assertLessEqual(len(k.CUE.split()), 18)
        for unwanted in ("receipt_key", "skip", "Read ", "before finishing", "stackplus-knowledge", "NEVER_COPY"):
            self.assertNotIn(unwanted, output)
        self.assertEqual(list(self.state.iterdir()), [])
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_stop_is_inert_even_without_identity_or_available_state(self):
        with patch.object(k, "read_receipt", side_effect=AssertionError("receipt lookup")), patch.object(k, "safe_absolute", side_effect=AssertionError("path lookup")), patch.object(k, "receipt", side_effect=AssertionError("routine receipt")):
            for fields in ({}, {"stop_hook_active": False}, {"stop_hook_active": True}, {"cwd": "/unavailable", "session_id": "unknown"}):
                self.assertEqual(k.event(self.cfg, {"hook_event_name": "Stop", **fields}), {})

    def test_optional_skip_does_not_block_later_useful_capture_in_same_event(self):
        k.receipt(self.cfg, "codex", "session1", "turn1", "skip", reason="no-useful-knowledge")
        result = self.save()
        self.assertEqual(result["status"], "saved")
        self.assertEqual(k.read_receipt(self.cfg, result["key"])["status"], "saved")
        self.assertEqual(self.save(), result)
        with self.assertRaises(k.Rejected): self.save({**self.candidate, "body": "# Changed after saved\n"})

    def test_optional_duplicate_skip_can_become_same_event_correction(self):
        self.save()
        skipped = self.save(self.current(), event="followup")
        self.assertEqual(skipped["status"], "skip")
        saved = self.save(self.current("# Fixture\n\nLater useful correction.\n"), event="followup")
        self.assertEqual((saved["status"], saved["generation"]), ("saved", 2))

    def test_codex_subagent_or_unknown_agent_prompt_is_inert(self):
        root = {"hook_event_name": "UserPromptSubmit", "cwd": str(self.root), "session_id": "session1", "turn_id": "turn1"}
        self.assertIn("hookSpecificOutput", k.event(self.cfg, root))
        for fields in ({"agent_id": "child", "agent_type": "worker"}, {"agent_id": None}, {"agent_type": None}, {"agent_id": {}}, {"agent_type": ""}):
            with self.subTest(fields=list(fields)):
                self.assertEqual(k.event(self.cfg, {**root, **fields}), {})

    def test_ignored_project_note_stops_before_journal_or_mutation(self):
        (self.vault / ".gitignore").write_text("Projects/*.md\n")
        head = self.g("rev-parse", "HEAD")
        with self.assertRaisesRegex(k.Rejected, "ignored by Git"):
            self.save()
        self.assertFalse((self.vault / self.candidate["note"]).exists())
        self.assertFalse((self.state / "transactions" / k.identity("codex", "session1", "turn1")).exists())
        self.assertEqual(self.g("rev-parse", "HEAD"), head)
        (self.vault / ".gitignore").write_text("")
        self.assertEqual(self.save()["status"], "saved")
        (self.vault / ".gitignore").write_text("Projects/*.md\n")
        self.assertEqual(self.save(self.current("Updated."), event="turn2")["status"], "saved")

    def test_unicode_property_roundtrip(self):
        reason = "First\u2028second\u2029third\x85last"
        self.assertEqual(self.save({**self.candidate, "reason": reason})["status"], "saved")
        note = self.candidate["note"]
        raw = (self.vault / note).read_bytes()
        self.assertEqual(k.metadata(raw)[0]["correction_reason"], reason)
        self.assertEqual(k.recall(self.cfg, note, None)["checkpoint_status"], "checkpointed")

    def test_ignored_untracked_note_retains_author_bytes(self):
        target, _, data, _ = k.prepare(self.cfg, self.candidate, "codex", "session1", "initial")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(data)
        (self.vault / ".gitignore").write_text("Projects/*.md\n")
        with self.assertRaisesRegex(k.Rejected, "ignored by Git"):
            self.save(self.current("Changed."))
        self.assertEqual(target.read_bytes(), data)

    def test_id_examples_are_not_flow_mappings(self):
        other = self.vault / "Other.md"
        other.write_text('---\n# A comment {note_id: project-fixture}\ntitle: "Example, note_id: project-fixture"\n---\n')
        self.save({**self.candidate, "reason": "Use the canonical path, note_id: project-fixture."})
        self.assertEqual(self.save({**self.candidate, "note": "Projects/Next.md", "note_id": "project-next"},
                                   event="turn2")["status"], "saved")

    def test_flow_map_cannot_hide_an_owner(self):
        for mapping in ('{state: draft, note_id: project-fixture}', '{"note_id": "project-fixture"}'):
            (self.vault / "Other.md").write_text(f"---\n{mapping}\n---\n")
            with self.assertRaisesRegex(k.Rejected, "ambiguous stable note ID"):
                self.save()
            self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_git_magic_path_is_literal_and_unrelated_work_stays_out_of_commit(self):
        candidate = {**self.candidate, "note": ":(glob)**/*.md"}
        (self.vault / "existing.md").write_text("unrelated dirty bytes\n")
        (self.vault / "staged.md").write_text("unrelated staged bytes\n")
        self.g("add", "staged.md")
        staged_before = self.g("diff", "--cached", "--binary")
        result = self.save(candidate)
        changed = self.g("diff-tree", "--no-commit-id", "--name-only", "-r", "-z", "HEAD").split(b"\0")
        self.assertEqual([x for x in changed if x], [os.fsencode(candidate["note"])])
        self.assertEqual(result["status"], "saved")
        self.assertEqual(self.g("show", "HEAD:existing.md"), b"unchanged\n")
        self.assertEqual(self.g("diff", "--cached", "--binary"), staged_before)

    def test_interrupted_uncheckpointed_note_requires_reviewed_recovery(self):
        original = k.atomic_json
        def interrupt(path, data):
            original(path, data)
            if path.name == "stage.json" and data.get("stage") == "written":
                raise OSError("simulated interruption after file write")
        with patch.object(k, "atomic_json", side_effect=interrupt):
            with self.assertRaises(OSError): self.save()
        self.assertTrue((self.vault / self.candidate["note"]).exists())
        with self.assertRaises(k.Rejected): self.save(self.current(), event="reconcile")
        self.assertIsNone(k.read_receipt(self.cfg, k.identity("codex", "session1", "reconcile")))

    def test_matching_head_does_not_hide_an_unresolved_transaction(self):
        self.save()
        event = k.identity("codex", "session1", "turn1")
        (self.state / "transactions" / event / "stage.json").unlink()
        with self.assertRaisesRegex(k.Rejected, "unresolved transaction"):
            self.save(self.current(), event="reconcile")

    def test_disabled_environment_blocks_every_mutation_and_keeps_status_read_only(self):
        with patch.dict(os.environ, {"STACKPLUS_KNOWLEDGE_DISABLED": "1"}):
            with self.assertRaisesRegex(k.Rejected, "disabled"): self.save()
            for status in ("skip", "blocked", "missing"):
                with self.assertRaisesRegex(k.Rejected, "disabled"):
                    k.receipt(self.cfg, "codex", "session1", "turn1", status)
            self.assertIsNone(k.read_receipt(self.cfg, k.identity("codex", "session1", "turn1")))
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    def test_known_and_configured_transcript_memory_sources_are_never_opened(self):
        shapes = (".codex/sessions/fixture.jsonl", ".codex/archived_sessions/fixture.jsonl", ".codex/memories/current.md", ".codex/memories_v2/current.md", ".opencode/sessions/current.json")
        for n, rel in enumerate(shapes):
            source = self.root / rel
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text("Synthetic forbidden source, not real host data.\n")
            candidate = {**self.candidate, "source": str(source), "source_sha256": k.digest(source.read_bytes())}
            real_read = k.regular_bytes
            def reject_source_read(path, bound):
                if path == source: raise AssertionError("forbidden source opened")
                return real_read(path, bound)
            with self.subTest(shape=rel), patch.object(k, "regular_bytes", side_effect=reject_source_read):
                with self.assertRaises(k.Rejected): self.save(candidate, event=f"excluded{n}")
        custom = self.root / "custom-host"
        source = custom / "sessions/example.jsonl"
        source.parent.mkdir(parents=True); source.write_text("Synthetic custom host source.\n")
        candidate = {**self.candidate, "source": str(source), "source_sha256": k.digest(source.read_bytes())}
        with patch.dict(os.environ, {"CODEX_HOME": str(custom)}):
            with self.assertRaises(k.Rejected): self.save(candidate, event="custom-codex")
        self.cfg["excluded_source_roots"] = [str(custom)]
        with self.assertRaises(k.Rejected): self.save(candidate, event="custom-explicit")

    def test_transaction_parent_symlink_is_rejected_without_outside_effects(self):
        outside = self.root / "unrelated-directory"; outside.mkdir()
        (self.state / "transactions").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(k.Rejected, "transaction parent"): self.save()
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    @unittest.skipUnless(sys.platform == "darwin", "macOS metadata preservation control")
    def test_correction_and_separate_restore_preserve_xattr_acl_flags_owner_mode(self):
        import stat
        import pwd
        self.save()
        note = self.vault / self.candidate["note"]
        subprocess.run(["/usr/bin/xattr", "-w", "com.stackplus.review", "preserve-fixture-metadata", str(note)], capture_output=True, check=True)
        subprocess.run(["/bin/chmod", "+a", f"user:{pwd.getpwuid(os.getuid()).pw_name} allow read,write", str(note)], capture_output=True, check=True)
        note.chmod(0o640)
        os.chflags(note, note.stat().st_flags | stat.UF_NODUMP)
        fs = k.filesystem_tools()
        before = fs.fingerprint(note)
        correction = self.current("# Fixture\n\nCorrected with metadata preserved.\n")
        result = self.save(correction, event="metadata-correction")
        self.assertEqual(k.metadata(note.read_bytes())[1], correction["body"].rstrip() + "\n")
        expected_target = copy.deepcopy(before)
        expected_target["sha256"] = result["note_sha256"]
        # Runtime comparisons were exact before/during mutation and after checkpoint.
        # Later native document-ID tracking may add bit64, never remove/change others.
        self.assert_post_capture_snapshot(fs.fingerprint(note), expected_target)
        journal = self.state / "transactions" / result["key"]
        self.assert_post_capture_snapshot(fs.fingerprint(journal / "before.md"), before)
        self.assert_post_capture_snapshot(fs.fingerprint(journal / "restore-rehearsal.md"), before)

    def test_concurrent_editor_at_exchange_preserves_both_versions_without_success(self):
        saved = self.save()
        note = self.vault / self.candidate["note"]
        fs = k.filesystem_tools()
        replace = fs.replace_entry
        original = note.read_bytes()
        for external in (False, True):
            event = f"concurrent-{external}"
            note.write_bytes(original)
            proposed = self.current("# Fixture\nRevised route.\n")
            other = original + b"Independent curator edit.  \n"
            displaced = []

            def intercept(stage, target, **kwargs):
                # Substitute a different inode in the last check-to-swap interval.
                editor = target.with_suffix(".editor")
                editor.write_bytes(other)
                os.replace(editor, target)
                displaced.append(stage)
                return replace(stage, target, **kwargs)

            with patch.object(k, "filesystem_tools", return_value=fs), patch.object(
                    k, "same_device", return_value=not external), patch.object(
                    fs, "replace_entry", side_effect=intercept):
                with self.assertRaisesRegex(k.Rejected, "changed at exchange"):
                    self.save(proposed, event=event)
            key = k.identity("codex", "session1", event)
            journal = self.state / "transactions" / key
            self.assertEqual((journal / "before.md").read_bytes(), original)
            self.assertEqual(displaced[0].read_bytes(), other)
            if external:
                self.assertEqual(json.loads((journal / "exchange.json").read_bytes())["path"], str(displaced[0]))
            self.assertEqual(note.read_bytes(), (journal / "candidate.md").read_bytes())
            self.assertEqual(self.g("rev-parse", "HEAD").decode().strip(), saved["checkpoint"])
            self.assertIsNone(k.read_receipt(self.cfg, key))
            with self.assertRaisesRegex(k.Rejected, "unresolved transaction"):
                k.recall(self.cfg, self.candidate["note"], None)

    def test_open_editor_during_commit_leaves_both_versions_recoverable(self):
        self.save()
        note = self.vault / self.candidate["note"]
        change = self.current("# Revised.\n")
        original = note.read_bytes()
        run = k.run
        with note.open("ab", buffering=0) as editor:
            def concurrent(argv, **kwargs):
                if "commit" in argv:
                    editor.write(b"New author instruction.\n")
                    os.fsync(editor.fileno())
                return run(argv, **kwargs)
            with patch.object(k, "same_device", return_value=False), patch.object(k, "run", side_effect=concurrent):
                with self.assertRaisesRegex(k.Rejected, "displaced note changed"):
                    self.save(change, event="late")
        key = k.identity("codex", "session1", "late")
        journal = self.state / "transactions" / key
        displaced = Path(json.loads((journal / "exchange.json").read_bytes())["path"])
        self.assertEqual(displaced.read_bytes(), original + b"New author instruction.\n")
        self.assertEqual(note.read_bytes(), (journal / "candidate.md").read_bytes())
        self.assertIsNone(k.read_receipt(self.cfg, key))
        with self.assertRaisesRegex(k.Rejected, "unresolved transaction"):
            k.recall(self.cfg, self.candidate["note"], None)

    def test_prose_keeps_author_spacing_and_commented_yaml(self):
        self.save()
        target = self.vault / self.candidate["note"]
        prop = 'editor_note: "Hold until cleared" # local note\n'
        tail = "Author's closing quotation.  \n\n"
        target.write_text(target.read_text().replace("---\n", "---\n" + prop, 1) + tail)
        snapshot = k.recall(self.cfg, self.candidate["note"], None)
        proposed = snapshot["body"].replace("# Fixture", "# New heading")
        self.save(self.current(proposed), event="correct")
        self.assertIn(prop, target.read_text())
        self.assertEqual(k.recall(self.cfg, self.candidate["note"], None)["body"], proposed)
        self.assertTrue(target.read_text().endswith(tail))
        self.assertEqual(self.save(self.current(proposed + "\n"), event="spacing")["status"], "saved")
        self.assertEqual(k.recall(self.cfg, self.candidate["note"], None)["body"], proposed + "\n")

    def test_correct_existing_key_from_context_without_claiming_old_file_support(self):
        note = self.candidate["note"]
        first = {**self.candidate, "version": 2, "key": "bay", "statement": "East bay."}
        first.pop("body")
        original = self.save(first)
        candidate = {**self.current(), "version": 2, "key": "bay", "statement": "West bay.",
                     "source_kind": "current-context", "source": "codex:session1:correct",
                     "source_revision": "current-context", "source_sha256": None}
        candidate.pop("body")
        with self.assertRaisesRegex(k.Rejected, "existing key"):
            self.save({**candidate, "key": "typo"}, event="correct")
        with self.assertRaisesRegex(k.Rejected, "attribution"):
            self.save(candidate, event="different")
        self.save(candidate, event="correct")
        self.assertIsNone(k.recall(self.cfg, note, None)["evidence"]["sha256"])
        other = {**self.current(), "version": 2, "key": "layout", "statement": "Blue."}
        other.pop("body")
        self.save(other, event="layout")
        current = k.recall(self.cfg, note, "bay")
        self.assertIn("West bay.", current["content"])
        self.assertNotIn("East bay.", k.recall(self.cfg, note, None)["body"])
        self.assertEqual(current["attribution"], candidate["source"])
        self.assertEqual(current["evidence"], dict(source=None, sha256=None, revision="current-context", verified=False))
        with self.assertRaisesRegex(k.Rejected, "source path differs"):
            k.recall(self.cfg, note, "bay", verify_source=str(self.source))
        self.assertIn(b"East bay.", self.g("show", original["checkpoint"] + ":" + note))
        self.assertTrue(k.recall(self.cfg, note, "layout", verify_source=str(self.source))["evidence"]["verified"])
        restore = {**self.current(), "version": 2, "key": "bay", "statement": "North bay."}
        restore.pop("body")
        self.save(restore, event="file-again")
        self.assertTrue(k.recall(self.cfg, note, "bay", verify_source=str(self.source))["evidence"]["verified"])

    def test_correction_rename_failure_retains_recovery_without_new_commit(self):
        saved = self.save()
        note = self.vault / self.candidate["note"]
        before = note.read_bytes()
        change = self.current("# Fixture\n\nAttempted correction.\n")
        fs = k.filesystem_tools()
        with patch.object(k, "filesystem_tools", return_value=fs), patch.object(
                fs, "replace_entry", side_effect=PermissionError("simulated target rename denied")):
            with self.assertRaises(PermissionError):
                self.save(change, event="rename-failure")
        identity = k.identity("codex", "session1", "rename-failure")
        journal = self.state / "transactions" / identity
        self.assertEqual(note.read_bytes(), before)
        self.assertEqual((journal / "before.md").read_bytes(), before)
        self.assertEqual((journal / "restore-rehearsal.md").read_bytes(), before)
        self.assertTrue((journal / "stage-note.md").exists())
        self.assertEqual(self.g("rev-parse", "HEAD").decode().strip(), saved["checkpoint"])
        self.assertIsNone(k.read_receipt(self.cfg, identity))
        with self.assertRaisesRegex(k.Rejected, "reviewed recovery"):
            self.save(change, event="rename-failure")

    def test_off_device_stages_on_target_volume_and_cleans_on_failure(self):
        target = self.vault / "existing.md"
        journal = self.state
        with patch.object(k, "same_device", return_value=False):
            with self.assertRaisesRegex(PermissionError, "simulated copy denial"):
                with k.replacement_stage(target, journal) as stage:
                    self.assertEqual(stage.parent, target.parent)
                    self.assertTrue(stage.is_file())
                    stage.write_bytes(b"partial stage")
                    raise PermissionError("simulated copy denial")
            self.assertFalse(stage.exists())
        self.assertEqual(target.read_text(), "unchanged\n")
        self.assertFalse((journal / "stage-note.md").exists())

    def test_same_device_refuses_an_existing_stage_entry(self):
        target = self.vault / "existing.md"
        stage = self.state / "stage-note.md"
        stage.symlink_to(self.root / "missing")
        with patch.object(k, "same_device", return_value=True):
            with self.assertRaisesRegex(k.Rejected, "replacement stage already exists"):
                with k.replacement_stage(target, self.state):
                    self.fail("collision must not be used")
        self.assertTrue(stage.is_symlink())

    def test_disabled_or_nonlocal_event_has_no_effect(self):
        payload = {"hook_event_name": "UserPromptSubmit", "cwd": str(self.root), "session_id": "session1", "turn_id": "turn1"}
        self.assertIn("hookSpecificOutput", k.event(self.cfg, payload))
        self.assertEqual(k.event({**self.cfg, "enabled": False}, payload), {})
        self.assertEqual(k.event(self.cfg, {**payload, "hook_event_name": "SubagentStop"}), {})
        with patch.dict(os.environ, {"STACKPLUS_KNOWLEDGE_DISABLED": "1"}): self.assertEqual(k.event(self.cfg, payload), {})

    def test_oversized_hook_input_and_unknown_fields_do_not_leak(self):
        settings = self.root / "settings.json"; settings.write_text(json.dumps(self.cfg))
        result = subprocess.run([sys.executable, str(SOURCE / "knowledge.py"), "--settings", str(settings), "event"], input=b"sensitive" * 10000, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"{}\n")
        self.assertEqual(result.stderr, b"")

    def test_scientific_isolated_transport_still_disables_hooks(self):
        transport = ROOT / "integrations/research/codex-transport/transport.py"
        text = transport.read_text()
        self.assertIn('"apps", "plugins", "plugin_hooks", "hooks"', text)
        self.assertIn("DISABLED_FEATURES", text)
        transport_spec = importlib.util.spec_from_file_location("knowledge_transport_check", transport)
        transport_module = importlib.util.module_from_spec(transport_spec)
        transport_spec.loader.exec_module(transport_module)
        with patch.object(transport_module, "policy", return_value={}), patch.object(transport_module, "clean_environment", return_value={}):
            args = transport_module.config_arguments({"web_search": "disabled", "workspace": self.root}, read_only=True, context={"effort": "high"})
        self.assertIn("features.hooks=false", args)
        self.assertIn("plugins._default.enabled=false", args)
        self.assertIn("features.memories=false", args)

    def test_writer_rejects_receipt_parent_link_but_passive_prompt_never_reads_it(self):
        outside = self.root / "outside-receipts"; outside.mkdir()
        (self.state / "receipts").symlink_to(outside, target_is_directory=True)
        payload = {"hook_event_name": "UserPromptSubmit", "cwd": str(self.root), "session_id": "session1", "turn_id": "turn1"}
        self.assertIn("hookSpecificOutput", k.event(self.cfg, payload))
        with self.assertRaises(k.Rejected): self.save()
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.vault / self.candidate["note"]).exists())

    @unittest.skipUnless(shutil.which("node"), "Node required for OpenCode plugin contract controls")
    def test_opencode_passive_identity_privacy_scope_disable_and_bounded_memory(self):
        script = r'''
import assert from "node:assert/strict";
import {writeFile} from "node:fs/promises";
import {setup} from PLUGIN;
const cfg = CFG, hooks = new Map();
let parent = false, forbidden = 0, metadataReads = 0;
const fail = () => { forbidden++; throw Error("forbidden adapter work") };
const ctx = {app:{version:"2.3.0"},options:{settings:SETTINGS},location:{directory:ROOT},get storage(){return fail()},get model(){return fail()},get credential(){return fail()},session:{hook:async(n,f)=>{hooks.set(n,f);return{dispose:async()=>hooks.delete(n)}},get:async({sessionID})=>{metadataReads++;return{data:parent?{id:sessionID,parentID:"parent"}:{id:sessionID}}},get synthetic(){return fail()},get generate(){return fail()},get switchModel(){return fail()}}};
const dispose = await setup(ctx);
assert.deepEqual([...hooks.keys()],["prompt","context"]);
assert(!hooks.has("experimental.idle"));
await hooks.get("prompt")({sessionID:"session1",messageID:"msg_user1",get prompt(){return fail()}});
const context = {sessionID:"session1",system:[{type:"text",text:"original"}],get messages(){return fail()},get model(){return fail()},get tools(){return fail()}};
await hooks.get("context")(context);
assert.equal(context.system.length,2);assert.equal(context.system[0].text,"original");
assert.equal(context.system[1].text.split("\n")[0],"Knowledge event: host=opencode session=session1 event=msg_user1.");
for(const word of ["receipt_key","skip","Read ","before finishing","stackplus-knowledge"]) assert(!context.system[1].text.includes(word));
parent=true;await hooks.get("prompt")({sessionID:"child",messageID:"msg_child"});const child={sessionID:"child",system:[]};await hooks.get("context")(child);assert.equal(child.system.length,0);parent=false;
await hooks.get("prompt")({sessionID:"bad/id",messageID:"msg_bad"});
for(let i=0;i<129;i++) await hooks.get("prompt")({sessionID:"session_"+i,messageID:"msg_"+i});
const evicted={sessionID:"session1",system:[]};await hooks.get("context")(evicted);assert.equal(evicted.system.length,0);
const newest={sessionID:"session_128",system:[]};await hooks.get("context")(newest);assert(newest.system[0].text.includes("event=msg_128."));
const oldPrompt=hooks.get("prompt"),before=metadataReads;await dispose();assert.equal(hooks.size,0);await oldPrompt({sessionID:"disposed",messageID:"msg_disposed"});assert.equal(metadataReads,before);
await setup(Object.assign(Object.create(ctx),{location:{directory:ROOT,workspaceID:"remote"}}));assert.equal(hooks.size,0);
let location = {directory:ROOT};
const current = Object.assign(Object.create(ctx), {
  app:{version:"2.4.5"},
  session:Object.assign(Object.create(ctx.session), {get:async({sessionID})=>({id:sessionID,location})})
});
const disposeCurrent = await setup(current);
for (const [id, directory, workspaceID, expected] of [
  ["local", ROOT, undefined, 1],
  ["other", ROOT+"/other", undefined, 0],
  ["remote", ROOT, "workspace", 0],
]) {
  location = {directory,workspaceID};
  await hooks.get("prompt")({sessionID:id,messageID:"msg_"+id});
  const event = {sessionID:id,system:[]};
  await hooks.get("context")(event);
  assert.equal(event.system.length,expected);
}
await disposeCurrent();
await setup(Object.assign(Object.create(ctx),{app:{version:"2.4.0"}}));assert.equal(hooks.size,0);
await writeFile(SETTINGS,JSON.stringify({...cfg,enabled:false}));const disabled=Object.create(ctx);Object.defineProperty(disabled,"app",{get:fail});await setup(disabled);assert.equal(hooks.size,0);
assert.equal(forbidden,0);
console.log(JSON.stringify({status:"passed",native_delivery:false,forbidden_calls:forbidden,registered_hooks:["prompt","context"]}));
'''
        settings = self.root / "settings.json"
        # A missing state/vault proves the passive adapter does not read either.
        config = {**self.cfg, "state": str(self.root / "absent-state"), "vault": str(self.root / "absent-vault")}
        settings.write_text(json.dumps(config))
        script = script.replace("PLUGIN", json.dumps((SOURCE / "opencode.js").as_uri())).replace("CFG", json.dumps(config)).replace("SETTINGS", json.dumps(str(settings))).replace("ROOT", json.dumps(str(self.root)))
        result = subprocess.run([shutil.which("node"), "--input-type=module", "-e", script], capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertFalse(json.loads(result.stdout)["native_delivery"])


if __name__ == "__main__":
    unittest.main()
