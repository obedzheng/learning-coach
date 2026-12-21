from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Package(unittest.TestCase):
    def test_links(self):
        for p in ROOT.rglob('*.md'):
            text = re.sub(r'`[^`]*`', '', p.read_text(encoding='utf-8'))
            for link in re.findall(r'\]\(([^)]+)\)', text):
                if link.startswith(('https://', 'http://', '#')):
                    continue
                dest = (p.parent / link.split('#')[0]).resolve()
                self.assertTrue(dest.exists() and ROOT in dest.parents, (p, link))

    def test_adapter(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve() / 'topic'
            private = project / 'subject-study/local'
            private.mkdir(parents=True)
            (private / 'USER.md').write_text('original', encoding='utf-8')
            (project / 'AGENTS.md').write_text('entry', encoding='utf-8')
            (project / '.gitignore').write_bytes(b'old')
            cmd = [sys.executable, str(ROOT / 'scripts/init_workspace.py'), str(project),
                   '--local', 'subject-study/local', '--topic', '统计']
            subprocess.run(cmd, capture_output=True, check=True)
            self.assertEqual((private/'USER.md').read_bytes(), b'original')
            self.assertEqual((project/'AGENTS.md').read_bytes(), b'entry')
            self.assertEqual((project/'.gitignore').read_bytes(), b'old\n/subject-study/local/\n')
            self.assertEqual({p.stem for p in private.glob('*.md')},
                             {'USER','进度','复习','疑问','计划','知识','改进'})
            self.assertEqual(subprocess.check_output(cmd), b'')

    def test_symlink_does_not_write_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve() / 'topic'
            project.mkdir()
            try:
                (project / 'local').symlink_to(project.parent, target_is_directory=True)
            except OSError:
                self.skipTest('symlinks not supported')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/init_workspace.py'),
                                     str(project)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((project.parent / 'USER.md').exists())
            self.assertFalse((project / 'AGENTS.md').exists())
