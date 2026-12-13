import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from tools import verify_site_bundle as site


class LiveCheckTests(unittest.TestCase):
    @patch.object(site.Path, 'read_bytes', return_value=b'expected')
    @patch.object(site, 'urlopen')
    def test_both_hosts_and_identified_requests(self, fetch, read):
        fetch.side_effect = lambda request, timeout: io.BytesIO(b'expected')
        site.check_live()
        requests = [call.args[0] for call in fetch.call_args_list]
        self.assertEqual(len(requests), 22)
        for host in ('agentresearchtrails.org', 'www.agentresearchtrails.org'):
            self.assertEqual(len({r.full_url for r in requests if r.host == host}), 11)
        for request in requests:
            self.assertIn('AgentResearchTrails-DeployCheck', request.get_header('User-agent'))

    @patch.object(site, 'urlopen')
    def test_forbidden_identifies_failing_url_and_ray(self, fetch):
        fetch.side_effect = HTTPError('https://agentresearchtrails.org/', 403,
                                      'Forbidden', {'CF-Ray': 'test-ray'}, None)
        with self.assertRaisesRegex(OSError, r'https://agentresearchtrails.org/ returned HTTP 403 .*test-ray'):
            site.check_live()

    @patch.object(site.Path, 'read_bytes', return_value=b'expected')
    @patch.object(site, 'urlopen', return_value=io.BytesIO(b'stale'))
    def test_stale_content_still_fails(self, fetch, read):
        with self.assertRaisesRegex(ValueError, 'Live bytes differ'):
            site.check_live()

    def test_mismatch_reports_diagnostics_without_body(self):
        response = io.BytesIO()
        response.headers = {'CF-Ray': 'sample-ray', 'CF-Cache-Status': 'HIT'}
        response.status = 200
        message = site.mismatch('https://example.org/', b'abc', b'abc/cdn-cgi/private', response)
        for field in ('first_offset=3', 'HTTP=200', 'sample-ray', 'HIT', '/cdn-cgi/', 'actual='):
            self.assertIn(field, message)
        self.assertNotIn('private', message)
