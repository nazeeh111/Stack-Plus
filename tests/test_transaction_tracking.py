"""Document tracking belongs to file identity, not user-owned profile state."""
import copy
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lib'))
import transaction as tx


@unittest.skipUnless(sys.platform == 'darwin', 'macOS document identity')
class DocumentTracking(unittest.TestCase):
    def test_tracking_transition_preserves_other_conflict_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'file'
            path.write_text('original')
            baseline = tx.fingerprint(path)
            os.chflags(path, path.stat().st_flags | stat.UF_TRACKED)
            self.assertTrue(path.stat().st_flags & stat.UF_TRACKED)
            self.assertEqual(tx.fingerprint(path), baseline)
            tx.same(path, baseline)
            for change, restore in (
                (lambda: path.write_text('concurrent'), lambda: path.write_text('original')),
                (lambda: path.chmod(baseline['metadata']['mode'] ^ stat.S_IXUSR),
                 lambda: path.chmod(baseline['metadata']['mode'])),
                (lambda: os.chflags(path, path.stat().st_flags | stat.UF_NODUMP),
                 lambda: os.chflags(path, path.stat().st_flags & ~stat.UF_NODUMP)),
                (lambda: subprocess.run(['/usr/bin/xattr', '-w', 'com.stackplus.concurrent', 'edit', str(path)], check=True),
                 lambda: subprocess.run(['/usr/bin/xattr', '-d', 'com.stackplus.concurrent', str(path)], check=True)),
            ):
                change()
                with self.assertRaisesRegex(ValueError, 'conflict'):
                    tx.same(path, baseline)
                restore()
            self.assertTrue(path.stat().st_flags & stat.UF_TRACKED)

    def test_legacy_nested_fingerprints_and_journal_resume(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            directory = root / 'documents'
            directory.mkdir()
            path = directory / 'file'
            path.write_text('before')
            legacy = copy.deepcopy(tx.fingerprint(directory))
            legacy['metadata']['flags'] |= stat.UF_TRACKED
            legacy['entries']['file']['metadata']['flags'] |= stat.UF_TRACKED
            tx.same(directory, legacy)
            transaction = tx.Transaction(root / 'run')
            with transaction.lock():
                transaction.replace_file(path, b'after')
            rows = json.loads(transaction.file.read_text())
            for field in ('before', 'after'):
                rows[0][field]['metadata']['flags'] |= stat.UF_TRACKED
            transaction.file.write_text(json.dumps(rows))
            os.chflags(path, path.stat().st_flags | stat.UF_TRACKED)
            resumed = tx.Transaction(root / 'run')
            with resumed.lock():
                self.assertFalse(resumed.rows[0]['after']['metadata']['flags'] & stat.UF_TRACKED)
                resumed.rollback()
            self.assertEqual(path.read_text(), 'before')
            self.assertEqual(tx.fingerprint(directory), tx.semantic_fingerprint(legacy))

    def test_copy_preserves_genuine_flags_and_destination_tracking(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'source'
            source.write_text('bytes')
            source.chmod(0o640)
            os.chflags(source, source.stat().st_flags | stat.UF_NODUMP | stat.UF_TRACKED)
            original_run = tx.subprocess.run
            for tracked in (False, True):
                destination = Path(folder) / ('tracked' if tracked else 'untracked')
                def copy_with_identity(*args, **kwargs):
                    result = original_run(*args, **kwargs)
                    # Model the destination identity assigned by the OS,
                    # independently of what ditto happened to copy.
                    os.chflags(destination, stat.UF_TRACKED if tracked else 0)
                    return result
                with patch.object(tx.subprocess, 'run', side_effect=copy_with_identity):
                    tx.copy(source, destination)
                self.assertEqual(bool(destination.stat().st_flags & stat.UF_TRACKED), tracked)
                self.assertTrue(destination.stat().st_flags & stat.UF_NODUMP)
                self.assertEqual(stat.S_IMODE(destination.stat().st_mode), 0o640)
                self.assertEqual(destination.stat().st_uid, source.stat().st_uid)
                self.assertEqual(destination.stat().st_gid, source.stat().st_gid)
                self.assertEqual(destination.read_bytes(), source.read_bytes())

    def test_non_darwin_tracking_number_is_not_ignored(self):
        with patch.object(tx.sys, 'platform', 'linux'):
            self.assertEqual(tx.semantic_flags(64), 64)

    def test_old_retirement_plan_matches_resumed_normalized_journal(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import install
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            user = root / 'home'
            path = user / '.codex/hooks.json'
            path.parent.mkdir(parents=True)
            path.write_text('{}')
            current = tx.fingerprint(path)
            legacy = copy.deepcopy(current)
            legacy['metadata']['flags'] |= stat.UF_TRACKED
            plan = root / 'plan.json'
            plan.write_text(json.dumps({'schema': 1, 'user_home': str(user),
                'retire': [{'relative_path': '.codex/hooks.json', 'expected': legacy}]}))
            path.unlink()
            journal = SimpleNamespace(rows=[{'path': str(path), 'before': current,
                'after': {'kind': 'absent'}, 'phase': 'applied'}])
            targets, expected = install.retirement_plan(SimpleNamespace(retirement_plan=str(plan)), user, journal)
            self.assertEqual(targets, [path])
            self.assertEqual(expected[path], {'kind': 'absent'})
            plan_data = json.loads(plan.read_text())
            plan_data['retire'][0]['expected']['metadata']['flags'] |= stat.UF_NODUMP
            plan.write_text(json.dumps(plan_data))
            with self.assertRaisesRegex(ValueError, 'conflict'):
                install.retirement_plan(SimpleNamespace(retirement_plan=str(plan)), user, journal)
