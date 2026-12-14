import hashlib
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

from lib import selected_catalog as catalog


class SelectedCatalogTests(unittest.TestCase):
    def test_scoped_entries_are_source_bound(self):
        data = json.loads(catalog.CATALOG.read_text())
        names = [r["name"] for r in data["methods"]]
        self.assertEqual(len(names), 225)
        self.assertEqual(Counter("checkout" if row.get("checkout_bundle") else "base" if row.get("native_base") else "leaf"
                                 for row in data["methods"]), {"checkout": 28, "base": 122, "leaf": 75})
        self.assertEqual(len(names), len(set(names)))
        self.assertNotIn(data["explicit_lead"], names)
        for row in data["methods"]:
            self.assertTrue(row["scope"])
            self.assertEqual(sum(bool(row.get(k)) for k in ("checkout_bundle","native_base","leaf")), 1, row["name"])
            if "source" in row:
                self.assertRegex(row["source"]["revision"], r"^[a-f0-9]{40}$")
            if "checkout_bundle" in row:
                self.assertTrue((catalog.ROOT/row["checkout_bundle"]/"SKILL.md").is_file())

    def test_reframe_stages_the_source_method_with_explicit_host_policies(self):
        data = json.loads(catalog.CATALOG.read_text())
        row = next(row for row in data["methods"] if row["name"] == "reframe")
        self.assertEqual(row["scope"], "Explicit selection required")
        with tempfile.TemporaryDirectory() as temporary:
            entry = catalog.stage(row, data, Path(temporary) / "selected", None)
            source = json.loads((entry / "SOURCE.json").read_text())
            self.assertEqual(source["revision"], row["source"]["revision"])
            for path, metadata in source["upstream_files"].items():
                self.assertEqual(hashlib.sha256((entry / path).read_bytes()).hexdigest(), metadata["sha256"])
            original = (entry / "upstream/ORIGINAL-SKILL.md").read_bytes()
            marker = b"disable-model-invocation: true\n"
            self.assertEqual(original.count(marker), 1)
            self.assertEqual((entry / "SKILL.md").read_bytes(),
                             original.replace(marker, marker + b"metadata:\n  opencode/autoinvoke: false\n"))
            self.assertEqual((entry / "agents/openai.yaml").read_text(), "policy:\n  allow_implicit_invocation: false\n")

    def test_authored_standalone_methods_stage_complete_readable_packages(self):
        data = json.loads(catalog.CATALOG.read_text())
        rows = {row["name"]: row for row in data["methods"]}
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary).resolve()
            for name in ("conjecture-research", "design-library-selection", "youtube-video-review", "repo-presentation"):
                with self.subTest(name=name):
                    row = rows[name]
                    self.assertEqual(row["scope"], "On demand")
                    origin = catalog.ROOT / row["checkout_bundle"]
                    entry = catalog.stage(row, data, work / name, None)
                    self.assertEqual((entry / "SKILL.md").read_bytes(), (origin / "SKILL.md").read_bytes())
                    receipt = json.loads((work / name / "bundle/bundle.json").read_text())
                    self.assertEqual(receipt["source"], row["checkout_bundle"])
                    self.assertEqual(set(receipt["document_sha256"]), {
                        file.relative_to(origin).as_posix() for file in origin.rglob("*") if file.is_file()
                    })
                    source = json.loads((entry / "SOURCE.json").read_text())
                    self.assertEqual(source["reference_sources"], row["reference_sources"])
                    self.assertEqual(source["installed_runtimes_or_services"], [])

    def test_ui_polish_references_resolve_from_staged_entry(self):
        data = json.loads(catalog.CATALOG.read_text())
        row = next(row for row in data["methods"] if row["name"] == "ui-polish")
        with tempfile.TemporaryDirectory() as temporary:
            entry = catalog.stage(row, data, Path(temporary) / "selected", None)
            prompt = (entry / "agents/openai.yaml").read_text()
            self.assertIn('default_prompt: "Use $ui-polish ', prompt)
            for document in [entry / "SKILL.md", *(entry / "references").glob("*.md")]:
                for target in re.findall(r"\]\(([^)]+)\)", document.read_text()):
                    if "://" in target or target.startswith("#"):
                        continue
                    with self.subTest(document=document.name, target=target):
                        self.assertTrue((document.parent / target).is_file())
            for target in ("scripts/snapshot.mjs", "scripts/story.mjs", "examples/dashboard.html", "LICENSE"):
                self.assertTrue((entry / target).is_file(), target)

    def test_selected_marketing_handoffs(self):
        examples = {
            "content-strategy": (
                "For SEO audits, see seo-audit.\n- **seo-audit**: For technical SEO and on-page optimization",
                "indexing directives",
            ),
            "analytics": ("- **seo-audit**: For organic traffic analysis", "same pages and dates"),
        }
        with tempfile.TemporaryDirectory() as directory:
            entry = Path(directory) / "SKILL.md"
            for name, (referrals, expected) in examples.items():
                with self.subTest(name=name):
                    entry.write_text("Unrelated text.\n" + referrals)
                    catalog.bind_seo_handoffs(name, entry)
                    bound = entry.read_bytes()
                    self.assertTrue(bound.startswith(b"Unrelated text.\n"))
                    self.assertIn(expected.encode(), bound)
                    self.assertNotIn(b"seo-audit", bound)
                    catalog.bind_seo_handoffs(name, entry)
                    self.assertEqual(entry.read_bytes(), bound)
                    changed = referrals.replace("seo-audit", "another-method")
                    entry.write_text(changed)
                    with self.assertRaisesRegex(ValueError, "Review the changed SEO handoff"):
                        catalog.bind_seo_handoffs(name, entry)
                    self.assertEqual(entry.read_text(), changed)

    def test_partial_publisher_bundle_link_destinations(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary).resolve()
            repo = work / "publisher"
            subprocess.run(["git", "init", "-q", repo], check=True)
            leaf = "skills/method"
            for path, content in {
                leaf + "/SKILL.md": "---\nname: method\ndescription: Demonstrate links.\n---\n[Guide](references/guide.md)\n",
                leaf + "/references/guide.md": "[Local](references/details.md#one) and [Sibling](../../other/SKILL.md#two). [Example](demo.png)",
                leaf + "/references/details.md": "# Details",
                "skills/other/SKILL.md": "# Separate method",
                ".codex-plugin/plugin.json": '{"version":"1.2.3","hooks":{"ignored":true}}',
                "src/widget.jsx": 'import pluginManifest from "../.codex-plugin/plugin.json";\nexport const version = pluginManifest.version;\n',
            }.items():
                file = repo / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(content)
            subprocess.run(["git", "-C", repo, "add", "."], check=True)
            subprocess.run(["git", "-C", repo, "-c", "user.name=Fixture", "-c", "user.email=test@example.org",
                            "-c", "commit.gpgsign=false", "commit", "-qm", "fixture"], check=True)
            pin = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
            source = {"repository": "example/project", "revision": pin, "path": leaf}
            row = {"leaf": leaf, "name": "method", "scope": "On demand", "source": source, "shared": "sample"}
            data = {"shared_support": {"sample": ["src/widget.jsx"]}, "widget_version_sources": {"sample": "src/widget.jsx"},
                    "publisher_link_targets": {"example/project@" + pin: {
                "external": ["skills/other/SKILL.md"], "entry_relative": [leaf + "/references/details.md"]
            }}}
            entry = catalog.stage(row, data, work / "selected", repo)
            text = (entry / "references/guide.md").read_text()
            self.assertIn("[Local](details.md#one)", text)
            self.assertIn(f"[Sibling](https://github.com/example/project/blob/{pin}/skills/other/SKILL.md#two)", text)
            self.assertIn("[Example](demo.png)", text)
            self.assertFalse((entry.resolve().parent / "other").exists())
            package = work / "selected/bundle/package"
            self.assertFalse((package / ".codex-plugin").exists())
            self.assertEqual((package / "src/widget.jsx").read_text(), 'export const version = "1.2.3";\n')

    def test_pinned_method_includes_shared_file_and_preserves_existing_destination(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary).resolve()
            repo = work/"publisher"
            subprocess.run(["git","init","-q",repo],check=True)
            for relative, text in {
                "plugins/sample/skills/original/SKILL.md": "---\nname: original\ndescription: Read a signal.\n---\nRead ../../references/rule.md\n",
                "plugins/sample/references/rule.md": "Read the packet time first.\n",
                "plugins/sample/skills/other/SKILL.md": "Unselected sibling.\n",
                "LICENSE": "Synthetic test publisher notice.\n",
            }.items():
                path = repo/relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            subprocess.run(["git","-C",repo,"add","."],check=True)
            subprocess.run(["git","-C",repo,"-c","user.name=Fixture","-c","user.email=fixture@example.invalid",
                            "-c","commit.gpgsign=false","commit","-qm","fixture"],check=True)
            pin=subprocess.check_output(["git","-C",repo,"rev-parse","HEAD"],text=True).strip()
            leaf="plugins/sample/skills/original"
            row={"name":"signal-read","scope":"Project-scoped","source":{"repository":"example/publisher","revision":pin,"path":leaf},
                 "leaf":leaf,"shared":"sample"}
            data={"shared_support":{"sample":["plugins/sample/references/rule.md"]}}
            location=work/"result"
            entry=catalog.stage(row,data,location,repo)
            self.assertIn('name: "signal-read"', (entry/"SKILL.md").read_text())
            self.assertEqual((entry.resolve()/"../../references/rule.md").read_text(),"Read the packet time first.\n")
            self.assertFalse((entry.resolve().parent/"other").exists())
            receipt=json.loads((location/"bundle/bundle.json").read_text())
            for name,digest in receipt["document_sha256"].items():
                self.assertEqual(hashlib.sha256((location/"bundle/package"/name).read_bytes()).hexdigest(),digest)
            (location/"mine").write_text("untouched")
            with self.assertRaises(ValueError):
                catalog.stage(row,data,location,repo)
            self.assertEqual((location/"mine").read_text(),"untouched")


if __name__ == "__main__":
    unittest.main()
