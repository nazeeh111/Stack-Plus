import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from lib import vault_setup


ROOT = Path(__file__).resolve().parents[1]


class VaultSetupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.vault = self.root / "Lab notes"

    def cli(self, *options, check=True):
        return subprocess.run([str(ROOT / "stack+"), "vault", *options], stdin=subprocess.DEVNULL,
                              cwd=self.root, capture_output=True, text=True, check=check)

    def test_create_and_open_existing_preserve_notes_and_configuration(self):
        created = self.cli("--create", self.vault)
        self.assertEqual(json.loads(created.stdout)["vault"], str(self.vault))
        self.assertIn("Open folder as vault", created.stderr)
        files = {p.relative_to(vault_setup.TEMPLATE) for p in vault_setup.TEMPLATE.rglob("*") if p.is_file()}
        self.assertEqual({p.relative_to(self.vault) for p in self.vault.rglob("*") if p.is_file()}, files)
        for path in files:
            self.assertEqual((self.vault / path).read_bytes(), (vault_setup.TEMPLATE / path).read_bytes())
        self.assertEqual(self.vault.stat().st_mode & 0o077, 0)
        (self.vault / "Home.md").write_text("My lab notebook")
        settings = self.vault / ".obsidian/community-plugins.json"
        settings.parent.mkdir()
        settings.write_text('["my-plugin"]')
        self.assertEqual(json.loads(self.cli("--existing", self.vault).stdout)["vault"], str(self.vault))
        self.assertNotEqual(self.cli("--create", self.vault, check=False).returncode, 0)
        self.assertEqual((self.vault / "Home.md").read_text(), "My lab notebook")
        self.assertEqual(settings.read_text(), '["my-plugin"]')

    def test_unanswered_skip_and_conflicts(self):
        for flags in ([], ["--skip"]):
            self.assertIsNone(json.loads(self.cli(*flags).stdout)["vault"])
        self.assertEqual(list(self.root.iterdir()), [])
        self.vault.symlink_to(self.root / "missing")
        self.assertNotEqual(self.cli("--create", self.vault, check=False).returncode, 0)
        self.assertTrue(self.vault.is_symlink())
        self.assertFalse(self.vault.exists())
        self.assertNotEqual(self.cli("--existing", self.vault, check=False).returncode, 0)

    def test_interrupted_copy_and_concurrent_editor_preserve_user_contents(self):
        with patch.object(vault_setup.shutil, "copytree", side_effect=OSError("interrupted copy")):
            with self.assertRaises(OSError):
                vault_setup.choose(create=self.vault)
        self.assertFalse(self.vault.exists())
        self.assertEqual(list(self.root.iterdir()), [])
        rename = Path.rename
        def concurrent_note(starter, target):
            (target / "My note.md").write_text("Keep my note")
            return rename(starter, target)
        with patch.object(Path, "rename", concurrent_note), self.assertRaises(OSError):
            vault_setup.choose(create=self.vault)
        self.assertEqual([f.name for f in self.vault.iterdir()], ["My note.md"])
        self.assertEqual((self.vault / "My note.md").read_text(), "Keep my note")

    def test_wizard_handles_skip_cancel_and_new_folder(self):
        for answers in ([""], ["2", ""], [EOFError]):
            with self.subTest(answers=answers), patch("builtins.input", side_effect=answers), contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(vault_setup.choose(interactive=True))
        with patch("builtins.input", side_effect=["invalid", "3", str(self.vault)]), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(vault_setup.choose(interactive=True), self.vault)
        self.assertTrue((self.vault / "Home.md").is_file())

    def test_native_install_connects_and_preserves_outside_guidance(self):
        home = self.root / "home"
        args = [sys.executable, str(ROOT / "native_setup.py"), "install", "--only", "01",
                "--home", str(home), "--codex-home", str(home / ".codex"), "--state", str(self.root / "state")]
        agents = home / ".codex/AGENTS.md"
        agents.parent.mkdir(parents=True)
        agents.write_text("Our lab's existing instructions.\n")
        def install(*flags):
            return subprocess.run([*args, *flags], cwd=self.root, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, check=True)
        install("--skip-vault")
        before = agents.read_bytes()
        self.assertNotIn(b"vault", before.lower())
        self.assertNotIn(b"QMD", before)
        install("--skip-vault")
        self.assertEqual(agents.read_bytes(), before)
        self.assertFalse(self.vault.exists())
        skills = home / ".agents/skills"
        binding = skills.lstat()
        change = json.loads(install("--create-vault", self.vault).stdout)
        self.assertIn(str(self.vault), agents.read_text())
        self.assertTrue(agents.read_text().startswith("Our lab's existing instructions.\n"))
        saved = agents.read_text()
        install()
        self.assertEqual(agents.read_text(), saved)
        self.assertEqual(binding.st_ino, skills.lstat().st_ino)
        subprocess.run([sys.executable, str(ROOT / "native_setup.py"), "rollback", change["run"]], check=True, capture_output=True)
        self.assertEqual(agents.read_bytes(), before)
        self.assertEqual((self.vault / "Home.md").read_bytes(), (vault_setup.TEMPLATE / "Home.md").read_bytes())
