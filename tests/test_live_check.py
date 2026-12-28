import io
import json
import re
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from tools import verify_site_bundle as site

REPO_ROOT = Path(__file__).resolve().parent.parent


class LiveCheckTests(unittest.TestCase):
    @staticmethod
    def _mock_response(body, status=200, headers=None):
        response = io.BytesIO(body)
        response.status = status
        response.headers = headers or {}
        return response

    @classmethod
    def _mock_urlopen(cls, request, timeout, *, ok_body=b'expected', not_found_body=b'expected-404',
                      status_by_suffix=None):
        if request.full_url.endswith('/' + site.NOT_FOUND_PROBE):
            raise HTTPError(request.full_url, 404, 'Not Found',
                            {'CF-Ray': '404-ray'}, io.BytesIO(not_found_body))
        status = 200
        if status_by_suffix:
            for suffix, code in status_by_suffix.items():
                if request.full_url.endswith(suffix):
                    status = code
                    break
        return cls._mock_response(ok_body, status=status, headers={'CF-Ray': 'ok-ray'})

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
    def test_non_200_success_status_on_ordinary_resource_fails(self, fetch, read):
        read.side_effect = self._mock_read_bytes
        for suffix, code in (('/robots.txt', 206), ('/sitemap.xml', 202)):
            with self.subTest(suffix=suffix, code=code):
                fetch.side_effect = lambda request, timeout, s=suffix, c=code: self._mock_urlopen(
                    request, timeout, status_by_suffix={s: c})
                with self.assertRaisesRegex(ValueError, rf'{suffix} returned HTTP {code}, expected 200'):
                    site.check_live()

    @patch.object(site.Path, 'read_bytes', autospec=True)
    @patch.object(site, 'urlopen')
    def test_unexpected_200_on_404_probe_fails(self, fetch, read):
        read.side_effect = self._mock_read_bytes
        fetch.side_effect = lambda request, timeout: self._mock_response(b'expected', status=200)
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
    @patch.object(site, 'urlopen')
    def test_stale_content_still_fails(self, fetch, read):
        fetch.side_effect = lambda request, timeout: self._mock_response(b'stale', status=200)
        with self.assertRaisesRegex(ValueError, 'Live bytes differ'):
            site.check_live()

    def test_mismatch_reports_diagnostics_without_body(self):
        response = self._mock_response(b'', status=200, headers={'CF-Ray': 'sample-ray', 'CF-Cache-Status': 'HIT'})
        message = site.mismatch('https://example.org/', b'abc', b'abc/cdn-cgi/private', response)
        for field in ('first_offset=3', 'HTTP=200', 'sample-ray', 'HIT', '/cdn-cgi/', 'actual='):
            self.assertIn(field, message)
        self.assertNotIn('private', message)

    def test_site_version_labels_match_export_tag(self):
        tag = json.loads((REPO_ROOT / 'tools/site-export-config.json').read_bytes())['siteTag']
        self.assertRegex(tag, r'^site-v[0-9]+\.[0-9]+\.[0-9]+$')
        for path, prefix in (('site-root/llms.txt', '- Tooling:'),
                             ('.github/workflows/deploy-cloudflare.yml', 'run-name:')):
            with self.subTest(path=path):
                lines = (REPO_ROOT / path).read_text(encoding='utf-8').splitlines()
                labels = [line for line in lines if line.startswith(prefix)]
                self.assertEqual(len(labels), 1)
                self.assertEqual(re.findall(r'site-v[\w.-]+', labels[0]), [tag])

    def test_site_export_config_matches_pinned_release_and_root_files(self):
        config = json.loads((REPO_ROOT / 'tools' / 'site-export-config.json').read_text(encoding='utf-8'))
        workflow = (REPO_ROOT / '.github' / 'workflows' / 'deploy-cloudflare.yml').read_text(encoding='utf-8')
        llms = (REPO_ROOT / 'site-root' / 'llms.txt').read_text(encoding='utf-8')
        notices = (REPO_ROOT / 'site-root' / 'viewer-notices.txt').read_text(encoding='utf-8')
        self.assertIn(f"SITE_TAG: {config['siteTag']}", workflow)
        self.assertIn(config['exporter']['commit'], notices)
        self.assertIn(config['exporter']['commit'], llms)
        self.assertEqual(tuple(config['cases'].keys()), site.CASES)
        for case, entry in config['cases'].items():
            self.assertEqual(entry['canonicalUrl'], f'https://agentresearchtrails.org/{case}/')
            self.assertTrue(entry['description'].strip())
            self.assertIn(entry['packageUrl'], llms)
            self.assertIn(entry['packageSha256'], llms)
            self.assertEqual(len(entry['dataVersion']), 64)
