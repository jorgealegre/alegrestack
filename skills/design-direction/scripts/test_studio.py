#!/usr/bin/env python3
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
from studio import inspect

class StudioTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name).resolve()
        self.app = self.root / 'one' / 'app'
        self.app.mkdir(parents=True)
        previous = os.environ.pop('DESIGN_STUDIO_HOME', None)
        if previous is not None:
            self.addCleanup(os.environ.__setitem__, 'DESIGN_STUDIO_HOME', previous)
        env = patch.dict(os.environ, {'HOME': str(self.root/'home')})
        env.start()
        self.addCleanup(env.stop)

    def test_cold_and_repeat(self):
        cold = inspect(self.app, 'main', False)
        self.assertEqual(cold['state'], 'uninitialized')
        self.assertFalse(Path(cold['brief']).exists())
        new = inspect(self.app, 'main', True)
        self.assertEqual(new['state'], 'created')
        Path(new['brief']).write_text('Owner chose compact rows.')
        (self.app/'DESIGN.md').touch()
        second = inspect(self.app, 'main', True)
        self.assertEqual(second['local_sources'], ['DESIGN.md'])
        self.assertEqual(Path(second['brief']).read_text(), 'Owner chose compact rows.')
        self.assertEqual(list(self.app.iterdir()), [self.app/'DESIGN.md'])

    def test_concurrent_init(self):
        script = Path(__file__).with_name('studio.py')
        calls = [subprocess.Popen([sys.executable, str(script), str(self.app), '--init'],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                 for _ in range(8)]
        results = [c.communicate(timeout=15) for c in calls]
        self.assertEqual([c.returncode for c in calls], [0]*8, results)
        self.assertEqual(sum(b'"created"' in stdout for stdout, _ in results), 1)

    def test_scopes(self):
        another = self.root / 'two' / 'app'
        another.mkdir(parents=True)
        paths = {inspect(app, name, True)['brief'] for app,name in [
            (self.app,'ios'), (self.app,'web'), (another,'web')]}
        self.assertEqual(len(paths), 3)
        with self.assertRaises(ValueError):
            inspect(self.app, '../exit', True)

    def test_shared_guidance_and_private_reactions(self):
        other = self.root/'two'
        other.mkdir()
        a = inspect(self.app, 'main', True)
        Path(a['taste']).write_text('Private preference A')
        b = inspect(other, 'main', True)
        self.assertEqual(a['shared'], b['shared'])
        self.assertTrue(Path(b['shared']).is_file())
        self.assertNotEqual(a['taste'], b['taste'])
        self.assertNotIn('Private preference A', Path(b['taste']).read_text())
        again = inspect(self.app, 'main', True)
        self.assertEqual(Path(again['taste']).read_text(), 'Private preference A')

    def test_worktrees(self):
        def git(*args):
            subprocess.run(['git','-C',str(self.app),*args],check=True,capture_output=True)
        git('init')
        git('-c','user.name=Test','-c','user.email=t@example.com','commit','--allow-empty','-m','fixture')
        other = self.root / 'linked'
        git('worktree','add','--detach',str(other))
        self.assertEqual(inspect(self.app,'main',True)['brief'],inspect(other,'main',False)['brief'])

    def test_private_store(self):
        with patch.dict(os.environ, {'DESIGN_STUDIO_HOME': str(self.app/'mistake')}):
            with self.assertRaises(ValueError):
                inspect(self.app, 'main', True)
        with patch.dict(os.environ, {'DESIGN_STUDIO_HOME': str(self.root/'store')}):
            result = inspect(self.app, 'main', True)
            self.assertEqual(Path(result['history_root']).parent, Path(result['brief']).parent)
            self.assertTrue(Path(result['brief']).with_name('project.json').is_file())

    def test_link_guard(self):
        path = Path(inspect(self.app,'main',False)['brief'])
        path.parent.mkdir(parents=True)
        path.symlink_to(self.app/'other')
        with self.assertRaises(ValueError):
            inspect(self.app,'main',True)

if __name__=='__main__':
    unittest.main()
