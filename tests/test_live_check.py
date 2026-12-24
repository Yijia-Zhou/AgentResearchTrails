import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from tools import verify_site_bundle as site


class LiveCheckTests(unittest.TestCase):
    @staticmethod
    def _mock_urlopen(request, timeout, *, ok_body=b'expected', not_found_body=b'expected-404'):
        if request.full_url.endswith('/' + site.NOT_FOUND_PROBE):
            raise HTTPError(request.full_url, 404, 'Not Found',
                            {'CF-Ray': '404-ray'}, io.BytesIO(not_found_body))
        return io.BytesIO(ok_body)

    @staticmethod
    def _mock_read_bytes(path_self):
        return b'expected-404' if path_self.name == '404.html' else b'expected'

    @patch.object(site.Path, 'read_bytes', autospec=True)
    @patch.object(site, 'urlopen')
    def test_both_hosts_and_identified_requests(self, fetch, read):
        read.side_effect = self._mock_read_bytes
        fetch.side_effect = self._mock_urlopen
        site.check_live()
        requests = [call.args[0] for call in fetch.call_args_list]
        self.assertEqual(len(requests), 28)
        for host in ('agentresearchtrails.org', 'www.agentresearchtrails.org'):
            host_urls = {r.full_url for r in requests if r.host == host}
            self.assertEqual(len(host_urls), 14)
            self.assertIn(f'https://{host}/robots.txt', host_urls)
            self.assertIn(f'https://{host}/sitemap.xml', host_urls)
            self.assertIn(f'https://{host}/{site.NOT_FOUND_PROBE}', host_urls)
        for request in requests:
            self.assertIn('AgentResearchTrails-DeployCheck', request.get_header('User-agent'))

    @patch.object(site.Path, 'read_bytes', autospec=True)
    @patch.object(site, 'urlopen')
    def test_unexpected_200_on_404_probe_fails(self, fetch, read):
        read.side_effect = self._mock_read_bytes
        fetch.side_effect = lambda request, timeout: io.BytesIO(b'expected')
        with self.assertRaisesRegex(ValueError, r'returned HTTP 200, expected 404'):
            site.check_live()

    @patch.object(site.Path, 'read_bytes', autospec=True)
    @patch.object(site, 'urlopen')
    def test_mismatched_404_body_fails(self, fetch, read):
        read.side_effect = self._mock_read_bytes
        fetch.side_effect = lambda request, timeout: self._mock_urlopen(
            request, timeout, not_found_body=b'wrong-404')
        with self.assertRaisesRegex(ValueError, r'Live bytes differ at https://agentresearchtrails\.org/__verify_not_found_404__'):
            site.check_live()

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
