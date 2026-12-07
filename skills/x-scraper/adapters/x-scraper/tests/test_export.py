from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import export


def run(status, rid='run1'):
    return {'data': {'id': rid, 'status': status, 'defaultDatasetId': 'dataset1'}}


class Export(unittest.TestCase):
    def test_service_credentials(self):
        with patch.dict(export.os.environ, {'APIFY_TOKEN': 'test-apify',
                                           'SCRAPECREATORS_API_KEY': 'test-sc'}, clear=True), \
             patch.object(export, 'build_opener') as build:
            build.return_value.open.return_value.__enter__.return_value.read.return_value = b'{}'
            export.request('actor-runs/sample', None, 10)
            req = build.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url, 'https://api.apify.com/v2/actor-runs/sample')
            self.assertEqual(req.get_header('Authorization'), 'Bearer test-apify')
            self.assertNotIn('test-sc', str(req.header_items()))

    def test_preview_and_bounds(self):
        with patch.object(export, 'request') as request:
            self.assertEqual(export.export('a', 3, 1, 60)['status'], 'preview')
            for budget in (0, -1, float('nan'), float('inf')):
                with self.assertRaises(ValueError):
                    export.export('a', 3, budget, 60, True)
            request.assert_not_called()

    def test_not_successful(self):
        for result in [run('FAILED'), run('ABORTED'), run('TIMED-OUT'), run('RUNNING', '../bad')]:
            with patch.object(export, 'request', return_value=result) as request:
                with self.assertRaises(ValueError):
                    export.export('a', 15, 1, 60, True)
                self.assertEqual(request.call_count, 1)

    def test_no_resubmit_on_timeout(self):
        with patch.object(export, 'request', return_value=run('RUNNING')) as request, \
             patch.object(export.time, 'sleep'), patch.object(export.time, 'monotonic', side_effect=[0, 0, 1, 61]):
            with self.assertRaises(TimeoutError):
                export.export('a', 3, 1, 60, True)
            self.assertEqual(request.call_count, 1)

    def test_small_results(self):
        for rows in [[], [{'id': 'a'}]]:
            with patch.object(export, 'request', side_effect=[run('SUCCEEDED'), rows]):
                result = export.export('a', 10, 1, 60, True)
                self.assertEqual(result['status'], 'success' if rows else 'no_results')

    def test_pages(self):
        pages = [run('RUNNING'), run('SUCCEEDED'), [{'id': str(i)} for i in range(100)], [{'id':'99'}, {'id':'100'}]]
        with patch.object(export, 'request', side_effect=pages) as request, patch.object(export.time, 'sleep'):
            result = export.export('a', 102, 2, 60, True)
            self.assertEqual(len(result['items']), 101)
            self.assertTrue(result['limit_reached'])
            self.assertIn('offset=100&limit=2', request.call_args.args[0])
            self.assertIn('maxTotalChargeUsd=2', request.call_args_list[0].args[0])
            self.assertEqual(request.call_args_list[0].args[1]['maxItems'], 102)
