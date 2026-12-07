import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import research


class Isolation(unittest.TestCase):
    def test_service_separation(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
            'APIFY_TOKEN': 'test-apify', 'APIFY_API_TOKEN': 'test-apify',
            'X_BEARER_TOKEN': 'test-x', 'XQUIK_API_KEY': 'test-quik',
            'SCRAPECREATORS_API_KEY': 'test-sc', 'BROWSER_CONSENT': 'true',
            'FROM_BROWSER': 'arc', 'LAST30DAYS_TRUST_PROJECT_CONFIG': '1',
        }, clear=True):
            child = research.environment(Path(tmp), ['tiktok'], True)
            self.assertEqual(child['SCRAPECREATORS_API_KEY'], 'test-sc')
            self.assertFalse({'test-apify', 'test-quik', 'test-x'} & set(child.values()))
            self.assertEqual(child['FROM_BROWSER'], 'off')
            self.assertEqual(child['LAST30DAYS_TRUST_PROJECT_CONFIG'], '0')
            self.assertNotIn('test-sc', research.environment(Path(tmp), ['reddit'], False).values())
            del os.environ['SCRAPECREATORS_API_KEY']
            with self.assertRaises(ValueError):
                research.environment(Path(tmp), ['tiktok'], True)

    def test_refuse_alias_and_unapproved_provider(self):
        for source in ['x', 'reddit,xquik', 'tiktok', 'all']:
            with patch.object(sys, 'argv', ['research', '--topic', 'a', '--sources', source]), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    research.main()

    def test_pinned_engine(self):
        self.assertTrue(research.engine().is_file())

    def test_tiktok_request_uses_only_dedicated_key(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
            'APIFY_API_TOKEN': 'test-apify', 'SCRAPECREATORS_API_KEY': 'test-sc',
        }, clear=True):
            env = research.environment(Path(tmp), ['tiktok'], True)
            check = """
import sys
from unittest.mock import patch
sys.path.insert(0, sys.argv[1])
from lib import env, tiktok
config = env.get_config()
assert not config.get('APIFY_API_TOKEN')
with patch.object(tiktok.http, 'get', return_value={}) as get:
    tiktok._hashtag_search('sample', env.get_tiktok_token(config))
    assert get.call_args.args[0] == 'https://api.scrapecreators.com/v1/tiktok/search/hashtag'
    assert get.call_args.kwargs['headers']['x-api-key'] == 'test-sc'
"""
            research.subprocess.run([sys.executable, '-I', '-B', '-c', check,
                                     str(research.engine().parent)], env=env, cwd=tmp,
                                    timeout=15, check=True)
