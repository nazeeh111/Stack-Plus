import argparse,contextlib,importlib.util,io,json,pathlib,tempfile,unittest,os,sys
from unittest.mock import patch
P=pathlib.Path
spec=importlib.util.spec_from_file_location('stackplus',P(__file__).resolve().parents[1]/'stackplus.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
class PublisherTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=P(self.t.name).resolve();self.project=self.root/'project';self.project.mkdir();self.old_state=n.STATE;n.STATE=self.root/'state';self.release=n.STATE/'build/skills/P011/fixture';self.release.mkdir(parents=True)
  (self.release/'SKILL.md').write_text('---\nname: fixture\ndescription: Synthetic publisher acceptance fixture\n---\n')
  (self.release/'references').mkdir()
  (self.release/'references/guide.md').write_text('Synthetic orchard vocabulary')
  files=n.tree(self.release);n.dump(self.release/'.stackplus-release.json',{'builder_sha256':n.builder_identity(),'candidate_id':'P011','name':'p011-obsidian-markdown','source_repository':'kepano/obsidian-skills','revision':'3ccff5338ea700537839b21900aa5358a0402c98','source_path':'skills/obsidian-markdown/SKILL.md','delivery':'intact upstream leaf','deployment':'on demand','files':files,'content_sha256':n.sha(json.dumps(files,sort_keys=True).encode()),'manifest_sha256':n.sha((n.ROOT/'registry/manifest.json').read_bytes())})
  n.dump(n.STATE/'publisher-index'/self.release.name,{'receipt_sha256':n.sha((self.release/'.stackplus-release.json').read_bytes()),'release':str(self.release)})
 def tearDown(self):n.STATE=self.old_state;self.t.cleanup()
 def test_publish_repeat_deactivate_and_unrelated(self):
  dest=n.publish(self.project,self.release);record=n.journal_paths(self.project)[0]/'activations.json';before=record.read_bytes();self.assertEqual(n.publish(self.project,self.release),dest);self.assertEqual(before,record.read_bytes());self.assertEqual(n.verify(self.project)['active'],['p011-obsidian-markdown']);other=self.root/'other';other.mkdir();self.assertEqual(n.verify(other)['active'],[]);n.deactivate(self.project,'p011-obsidian-markdown');self.assertFalse(P(dest).exists());self.assertTrue((self.release/'SKILL.md').exists())
 def finder(self, **native_entries):
  with patch.object(sys, 'path', [str(n.ROOT/'addons/01/scripts'), *sys.path]):
   import project_find
  parser = argparse.ArgumentParser()
  project_find.arguments(parser)
  native = {path.resolve()/'SKILL.md': name for name, path in native_entries.items()}
  def find(*args):
   output = io.StringIO()
   with patch.object(project_find, 'codex_eligible', return_value=(native, (), set())), contextlib.redirect_stdout(output):
    project_find.run(parser.parse_args(['--project', str(self.project), *args]), n)
   return output.getvalue()
  return find

 def test_project_javascript_module_support(self):
  folder = self.project/'.agents/skills/position-log'
  scripts = folder/'scripts'
  scripts.mkdir(parents=True)
  instructions = '---\nname: position-log\ndescription: Interpret receiver samples.\n---\nKeep the sequence with scripts/count.mjs or scripts/count.cjs.\n'
  (folder/'SKILL.md').write_text(instructions)
  find = self.finder(**{'position-log': folder})
  for ext in ('mjs', 'cjs'):
   with self.subTest(extension=ext):
    module = scripts/f'count.{ext}'
    module.write_text(f'// Correct the rollover_{ext} before totaling pulses.\n')
    named = ('--bundle', 'position-log', '--json', f'scripts/count.{ext}')
    direct, = json.loads(find(*named))
    self.assertEqual(direct['path'], str(module))
    self.assertIn(module.read_text(), find('--method', '--read', direct['match_id']))
    rows = json.loads(find('--json', f'rollover_{ext}'))
    match = next(row for row in rows if row['path'] == str(module))
    result = find('--method', '--read', match['match_id'])
    self.assertIn(instructions, result)
    self.assertIn(module.read_text(), result)
    module.write_text('// Superseded formula.\n')
    with self.assertRaisesRegex(ValueError, 'Changed match'):
     find('--method', '--read', match['match_id'])
    module.unlink()
    self.assertEqual(json.loads(find(*named)), [])

 def test_dotted_keyword_still_searches_named_skill(self):
  folder = self.project/'.agents/skills/receiver'
  folder.mkdir(parents=True)
  (folder/'SKILL.md').write_text('---\nname: receiver\ndescription: Parse records.\n---\nUse Node.js for parsing.\n')
  find = self.finder(receiver=folder)
  args = ('--bundle', 'receiver', '--json')
  hit, = json.loads(find(*args, 'Node.js'))
  self.assertEqual(hit['path'], str(folder/'SKILL.md'))
  self.assertEqual(json.loads(find(*args, './Node.js')), [])

 def test_project_invocation_policy_rechecked_on_read(self):
  folder = self.project/'.codex/skills/position-log'
  (folder/'agents').mkdir(parents=True)
  (folder/'SKILL.md').write_text('---\nname: position-log\ndescription: Decode cormorant readings.\n---\n')
  find = self.finder(**{'position-log': folder})
  match, = json.loads(find('--json', 'cormorant'))
  for policy in ('policy: {allow_implicit_invocation: false}', 'policy:\n  allow_implicit_invocation: false'):
   (folder/'agents/openai.yaml').write_text(policy + '\n')
   self.assertEqual(json.loads(find('--json', 'cormorant')), [])
   with self.assertRaisesRegex(ValueError, 'unavailable or disabled'):
    find('--method', '--read', match['match_id'])
   self.assertTrue(json.loads(find('--bundle', 'position-log', '--explicit', '--json', 'cormorant')))

 def test_exact_staged_links_are_scoped_and_pinned(self):
  from lib import selected_catalog
  catalog = json.loads(selected_catalog.CATALOG.read_text())
  rows = {row['name']: row for row in catalog['methods']}
  shelf = self.root/'data/stackplus/library'
  shelf.mkdir(parents=True)
  with patch.dict(os.environ, XDG_DATA_HOME=str(self.root/'data')):
   find = self.finder()
   for name, rel in (('design-specification-workflow', 'upstream/skills/egm-review/METHOD.md'),
                     ('youtube-video-review', 'scripts/read_screen_text.swift')):
    folder = selected_catalog.stage(rows[name], catalog, shelf/name, None).resolve()
    args = ('--bundle', name, '--json')
    hit, = json.loads(find(*args, rel))
    support = folder/rel
    self.assertEqual(P(hit['path']), support)
    full = find('--method', '--read', hit['match_id'])
    self.assertIn((folder/'SKILL.md').read_text(), full)
    self.assertIn(support.read_text(), full)
    self.assertEqual(json.loads(find(*args, 'upstream/README.md')), [])
    (folder/'.disabled').touch()
    with self.assertRaisesRegex(ValueError, 'unavailable or disabled'):
     find('--method', '--read', hit['match_id'])
    (folder/'.disabled').unlink()
    support.write_bytes(b'changed\n')
    self.assertEqual(json.loads(find(*args, rel)), [])
    with self.assertRaisesRegex(ValueError, 'unavailable or disabled'):
     find('--method', '--read', hit['match_id'])
    support.unlink()
    self.assertEqual(json.loads(find(*args, rel)), [])

 def test_project_pinned_links_require_activation_and_preserve_boundaries(self):
  from lib import selected_catalog
  catalog = json.loads(selected_catalog.CATALOG.read_text())
  name = 'rtl-fpga-engineering'
  row = next(item for item in catalog['methods'] if item['name'] == name)
  folder = selected_catalog.stage(row, catalog, self.project/'rtl', None).resolve()
  args = ('--bundle', name, '--json')
  self.assertEqual(json.loads(self.finder()(*args, 'NATIVE-BINDINGS.md')), [])
  alias = self.project/'.agents/skills'/name
  alias.parent.mkdir(parents=True)
  alias.symlink_to(folder)
  find = self.finder(**{name: alias})
  for rel in ('NATIVE-BINDINGS.md', 'templates/simulation-plan.md', 'assets/rv_buffer.sv'):
   hit, = json.loads(find(*args, rel))
   self.assertIn((folder/rel).read_text(), find('--method', '--read', hit['match_id']))
  assets = folder/'assets'
  assets.rename(folder/'other')
  assets.symlink_to(folder/'other')
  self.assertEqual(json.loads(find(*args, 'assets/rv_buffer.sv')), [])
  with self.assertRaisesRegex(ValueError, 'unavailable or disabled'):
   find('--method', '--read', hit['match_id'])
  assets.unlink()
  (folder/'other').rename(assets)
  (assets/'SKILL.md').write_text('A different method.\n')
  self.assertEqual(json.loads(find(*args, 'assets/rv_buffer.sv')), [])
  for rel in ('../SKILL.md', 'SOURCE.json', 'assets/../NATIVE-BINDINGS.md', '/etc/hosts.md'):
   self.assertEqual(json.loads(find(*args, rel)), [])

 def test_project_finder_reads_owned_release_and_rechecks_its_seal(self):
  dest = P(n.publish(self.project, self.release))
  find = self.finder(fixture=dest)
  match, = json.loads(find('--json', 'orchard'))
  self.assertEqual(match['name'], 'fixture')
  self.assertEqual(match['source']['repository'], 'kepano/obsidian-skills')
  self.assertIn('Synthetic orchard vocabulary', find('--method', '--read', match['match_id']))
  (self.release/'references/guide.md').write_text('changed support')
  with self.assertRaisesRegex(ValueError, 'tampered'):
   find('--method', '--read', match['match_id'])
  dest.unlink()
  self.assertEqual(json.loads(find('--json', 'orchard')), [])

 def test_registered_alias_preserves_explicit_selection(self):
  upstream = self.root/'source'
  entry = upstream/'skills/mcp-dependency-review/SKILL.md'
  entry.parent.mkdir(parents=True)
  entry.write_text('---\nname: mcp-dependency-review\ndescription: Inspect dependency provenance.\n---\n')
  (upstream/'LICENSE').write_text('Synthetic fixture license')
  with patch.object(n, 'acquire', return_value=upstream):
   release = n.build('P003', 'skills/mcp-dependency-review/SKILL.md')
  dest = P(n.publish(self.project, release))
  alias = dest.name
  find = self.finder(**{alias: dest})
  self.assertEqual(alias, 'p003-mcp-dependency-review')
  self.assertEqual(json.loads(find('--json', 'provenance')), [])
  self.assertEqual(json.loads(find('--bundle', alias, '--json', 'provenance')), [])
  match, = json.loads(find('--bundle', alias, '--explicit', '--json', 'provenance'))
  self.assertIn('Inspect dependency provenance.', find('--bundle', alias, '--explicit', '--method', '--read', match['match_id']))
  with self.assertRaisesRegex(ValueError, 'unavailable or disabled'):
   find('--bundle', alias, '--method', '--read', match['match_id'])

 def test_other_publisher_revision_cannot_supply_shared_support(self):
  with patch.object(sys, 'path', [str(n.ROOT/'addons/01/scripts'), *sys.path]):
   import project_find
  catalog, _ = project_find.staged_shelf.catalog(n)
  source = n.leaf('L009', 'plugins/data-analytics/skills/validate-data/SKILL.md')
  selected = catalog['validate-data']
  self.assertNotEqual(selected['source']['revision'], source['revision'])
  self.assertIn('shared', selected)
  original = project_find.publisher_selection(catalog, source)
  self.assertNotIn('shared', original)
  self.assertEqual(original['source']['revision'], source['revision'])
  exact = project_find.publisher_selection(catalog, {**source, 'revision': selected['source']['revision']})
  self.assertEqual(exact['shared'], selected['shared'])

 def test_tamper_rejected(self):
  (self.release/'SKILL.md').write_text('tampered')
  with self.assertRaisesRegex(ValueError,'tampered'):n.publish(self.project,self.release)
 def test_no_clobber(self):
  shelf=self.project/'.agents/skills';shelf.mkdir(parents=True);(shelf/'p011-obsidian-markdown').write_text('unrelated bytes')
  with self.assertRaisesRegex(ValueError,'already exists'):n.publish(self.project,self.release)
  self.assertEqual((shelf/'p011-obsidian-markdown').read_text(),'unrelated bytes')
 def test_changed_owned_link_not_removed(self):
  dest=P(n.publish(self.project,self.release));dest.unlink();elsewhere=self.root/'elsewhere';elsewhere.mkdir();dest.symlink_to(elsewhere)
  with self.assertRaisesRegex(ValueError,'changed or unowned'):n.deactivate(self.project,'p011-obsidian-markdown')
  self.assertTrue(dest.is_symlink())
 def test_forged_receipt_rejected(self):
  r=n.load(self.release/'.stackplus-release.json');r['revision']='0'*40;n.dump(self.release/'.stackplus-release.json',r)
  with self.assertRaisesRegex(ValueError,'differs from registry'):n.publish(self.project,self.release)
 def test_missing_publisher_seal_rejected(self):
  (n.STATE/'publisher-index'/self.release.name).unlink()
  with self.assertRaisesRegex(ValueError,'lacks publisher'):n.publish(self.project,self.release)
 def test_interrupted_link_is_reconciled(self):
  n.publish(self.project,self.release);rows=n.activation_rows(self.project);rows['p011-obsidian-markdown']['phase']='prepared';n.save_activations(self.project,rows)
  with self.assertRaisesRegex(ValueError,'Unreconciled'):n.verify(self.project)
  n.publish(self.project,self.release);self.assertTrue(n.verify(self.project)['verified'])
 def test_worker_forged_journal_cannot_remove_unowned_link(self):
  shelf=self.project/'.agents/skills';shelf.mkdir(parents=True);dest=shelf/'victim';dest.symlink_to(self.release)
  n.dump(self.project/'.stackplus/activations.json',{'victim':{'release':str(self.release),'target':str(self.release),'phase':'active'}})
  with self.assertRaisesRegex(ValueError,r'No Stack\+ ownership'):n.deactivate(self.project,'victim')
  self.assertTrue(dest.is_symlink())
 def test_linked_journal_rejected(self):
  elsewhere=self.root/'elsewhere';elsewhere.mkdir();(self.project/'.stackplus').symlink_to(elsewhere)
  with self.assertRaisesRegex(ValueError,'Linked project'):n.publish(self.project,self.release)
 def test_traversal_deactivation_rejected(self):
  with self.assertRaisesRegex(ValueError,'Invalid shelf name'):n.deactivate(self.project,'../../victim')
if __name__=='__main__':unittest.main()
