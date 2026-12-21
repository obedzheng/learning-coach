import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "init_workspace.py"
spec = importlib.util.spec_from_file_location("init_workspace", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class WorkspaceTest(unittest.TestCase):
    def test_initializes_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "course"
            args = type("Args", (), {"PROJECT": str(project), "topic": "Python 基础",
                                     "local": "private", "dry_run": False})
            module.initialize(args)
            self.assertEqual((project / "AGENTS.md").read_text().splitlines()[0], "# Python 基础 · 学习项目")
            self.assertEqual((project / ".gitignore").read_text(), "/private/\n")
            note = project / "private" / "进度.md"
            note.write_text("我的笔记", encoding="utf-8")
            module.initialize(args)
            self.assertEqual(note.read_text(), "我的笔记")
            self.assertEqual((project / ".gitignore").read_text(), "/private/\n")

    def test_rejects_unsafe_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for local in (".", ".git", "a/../b", "a\n b", "a*"):
                args = type("Args", (), {"PROJECT": str(base / "course"), "topic": "ok",
                                         "local": local, "dry_run": True})
                with self.assertRaises(ValueError):
                    module.initialize(args)
            args = type("Args", (), {"PROJECT": str(base / "course2"), "topic": "bad\ntext",
                                     "local": "local", "dry_run": True})
            with self.assertRaises(ValueError):
                module.initialize(args)

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "course"
            args = type("Args", (), {"PROJECT": str(project), "topic": "ok",
                                     "local": "local", "dry_run": True})
            module.initialize(args)
            self.assertFalse(project.exists())



    def test_allows_sibling_relative_project_but_not_skill_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            here = Path(tmp) / 'skill'
            here.mkdir()
            project = here.parent / 'project'
            old = Path.cwd()
            try:
                import os
                os.chdir(here)
                args = type('Args', (), {'PROJECT': '../project', 'topic': 'Python',
                                         'local': 'local', 'dry_run': True})
                module.initialize(args)
            finally:
                os.chdir(old)
            self.assertFalse(project.exists())
            args.PROJECT = str(SCRIPT.resolve().parents[1] / 'private')
            with self.assertRaises(ValueError):
                module.initialize(args)


if __name__ == '__main__':
    unittest.main()
