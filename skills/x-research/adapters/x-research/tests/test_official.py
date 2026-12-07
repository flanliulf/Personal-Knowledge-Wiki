import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import official


class Official(unittest.TestCase):
    def test_window(self):
        for window in ('8d', '169h', '0d', '2020-01-01'):
            with self.assertRaises(ValueError):
                official.validate(['search', 'x', '--since', window])
        official.validate(['search', 'x', '--since', '7d'])
        with self.assertRaises(ValueError):
            official.validate(['search', 'x', '--save'])

    def test_read_only_named_assignment(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True), patch.object(Path, 'home', return_value=Path(tmp)):
            f = Path(tmp) / '.config/env/global.env'
            f.parent.mkdir(parents=True)
            f.write_text('# X_BEARER_TOKEN=comment\nOTHER_X_BEARER_TOKEN=other\nX_BEARER_TOKEN=$(invalid)\n')
            with self.assertRaises(ValueError):
                official.token()
            f.write_text('export X_BEARER_TOKEN="example-test"\n')
            self.assertEqual(official.token(), 'example-test')

    def test_runtime_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            asset = Path(tmp).resolve() / 'asset'
            asset.mkdir()
            for name in ['upstream', 'x-research']:
                (asset / name).symlink_to(official.ASSET / name)
            with patch.object(official, 'ASSET', asset), patch.dict(os.environ, {
                'X_BEARER_TOKEN': 'test-x', 'APIFY_TOKEN': 'unrelated',
            }), patch.object(official.subprocess, 'run') as run, patch.object(official.shutil, 'which', return_value='bun'):
                run.return_value.returncode = 0
                self.assertEqual(official.main(['search', 'test']), 0)
                env = run.call_args.kwargs['env']
                self.assertNotIn('unrelated', env.values())
                self.assertEqual(env['X_BEARER_TOKEN'], 'test-x')
                self.assertEqual(env['HOME'], os.environ['HOME'])
                self.assertTrue((asset / 'work/official-data').is_dir())
                self.assertFalse(Path(run.call_args.kwargs['cwd']).exists())
