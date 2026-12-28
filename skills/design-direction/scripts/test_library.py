#!/usr/bin/env python3
import subprocess
import sys
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile

sys.dont_write_bytecode = True
import library


class LibraryTests(unittest.TestCase):
    def run_cli(self, *args, ok=True):
        run = subprocess.run([sys.executable, library.__file__, *args], capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, ok, run.stderr)
        return run.stdout

    def test_archive(self):
        self.run_cli('verify')
        with ZipFile(library.ARCHIVE) as bundle:
            for book, entry in library.LOCK.items():
                self.assertTrue(any(Path(item).name.startswith('LICENSE') for item in entry['files']))
                for name in entry['files']:
                    self.assertTrue(name.endswith(('.md', '.csv', 'LICENSE', 'LICENSE.txt')))
                    self.assertNotIn('..', Path(name).parts)
                    self.assertFalse(Path(name).is_absolute())
                    key = f'{book}/{name}'
                    self.assertLess(bundle.getinfo(key).file_size, 2_000_000)
                    library.verify(key, bundle.read(key), entry['files'][name])
        with self.assertRaises(ValueError):
            library.verify('changed', b'different text', '0' * 64)

    def test_failed_pack_preserves_destination(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / 'target.zip'
            with self.assertRaises(ValueError):
                library.build(Path(tmp), target)
            self.assertFalse(target.exists())
            target.write_text('original')
            with self.assertRaises(ValueError):
                library.build(Path(tmp), target)
            self.assertEqual(target.read_text(), 'original')

    def test_query_and_read(self):
        hit = self.run_cli('find', '--book', 'emil', 'interrupt')
        self.assertIn('emil/skills/improve-animations/INTERRUPT.md', hit)
        text = self.run_cli('read', 'pro-max/src/ui-ux-pro-max/data/charts.csv', '--lines', '1')
        self.assertEqual(len(text.splitlines()), 2)
        self.assertIn('When NOT to Use', text)
        self.assertIn(library.LOCK['pro-max']['rev'], text)
        self.run_cli('read', '../../outside', ok=False)
        self.run_cli('read', 'web/command.md', '--lines', '500', ok=False)


if __name__ == '__main__':
    unittest.main()
