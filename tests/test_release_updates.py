import io
import json
import unittest
import urllib.error
from unittest.mock import patch
import release_updates as updates

class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        updates._cached = None
        updates._checked = 0
        self.env = patch.dict('os.environ', {'VAOS_UPDATE_CHECK':'1'})
        self.env.start()
    def tearDown(self):
        self.env.stop()
    def response(self, tag='v1.3.0', **extra):
        return io.BytesIO(json.dumps(dict(tag_name=tag, draft=False, prerelease=False, **extra)).encode())
    def test_numeric_comparison_and_cache(self):
        with patch.object(updates.urllib.request,'urlopen',return_value=self.response('v1.2.10')) as request:
            self.assertTrue(updates.check_release('1.2.9')['update_available'])
            self.assertFalse(updates.check_release('1.2.11')['update_available'])
            request.assert_called_once()
            self.assertEqual(request.call_args.kwargs['timeout'],updates.API_TIMEOUT_SECONDS)
    def test_untrusted_url_not_forwarded(self):
        with patch.object(updates.urllib.request,'urlopen',return_value=self.response(html_url='javascript:alert(1)')):
            result=updates.check_release('1.2.5')
        self.assertTrue(result['release_url'].startswith(updates.REPOSITORY+'/releases/tag/'))
    def test_invalid_and_prerelease_not_offered(self):
        for payload in [dict(tag_name='v9.0.0',prerelease=True),dict(tag_name='v2.0.0-rc1'),dict(tag_name='../../x'),None]:
            updates._cached=None
            with patch.object(updates.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(payload).encode())):
                self.assertFalse(updates.check_release('1.2.5')['update_available'])
    def test_offline_and_no_releases(self):
        for error,expected in [(OSError('offline'),'unavailable'),(urllib.error.HTTPError(updates.API_URL,404,'missing',{},None),'no_release')]:
            updates._cached=None
            with patch.object(updates.urllib.request,'urlopen',side_effect=error) as request:
                self.assertEqual(updates.check_release('1.2.5')['status'],expected)
                updates.check_release('1.2.5')
                request.assert_called_once()
    def test_beta_installation_uses_stable_channel_without_downgrade(self):
        with patch.object(updates.urllib.request,'urlopen',return_value=self.response('v1.2.18')):
            self.assertFalse(updates.check_release('1.3.0-beta.2')['update_available'])
            self.assertFalse(updates.check_release('1.3.0-beta.2')['update_available'])
        updates._cached=None
        with patch.object(updates.urllib.request,'urlopen',return_value=self.response('v1.3.0')):
            self.assertTrue(updates.check_release('1.3.0-beta.2')['update_available'])

    def test_rate_limit_uses_validated_public_latest_permalink(self):
        for code in (403,429):
            updates._cached=None
            fallback=io.BytesIO();fallback.geturl=lambda:updates.REPOSITORY+'/releases/tag/v1.3.3'
            error=urllib.error.HTTPError(updates.API_URL,code,'limited',{},None)
            with patch.object(updates.urllib.request,'urlopen',side_effect=[error,fallback]) as request:
                result=updates.check_release('1.3.1-beta1')
            self.assertEqual(result['status'],'ok');self.assertEqual(result['latest'],'1.3.3');self.assertTrue(result['update_available'])
            self.assertEqual(request.call_args.args[0].get_method(),'HEAD')
            self.assertEqual(request.call_args.args[0].full_url,updates.LATEST_URL)
            self.assertLessEqual(request.call_args.kwargs['timeout'],updates.NETWORK_BUDGET_SECONDS)

    def test_fallback_rejects_external_malformed_and_prerelease_destinations(self):
        for suffix in ('https://evil.invalid/releases/tag/v9.0.0',updates.REPOSITORY+'/releases/tag/v9.0.0-rc1',updates.REPOSITORY+'/releases/tag/v9.0.0?x=1',updates.REPOSITORY+'/releases/latest'):
            updates._cached=None;fallback=io.BytesIO();fallback.geturl=lambda:suffix
            error=urllib.error.HTTPError(updates.API_URL,403,'limited',{},None)
            with patch.object(updates.urllib.request,'urlopen',side_effect=[error,fallback]):r=updates.check_release('1.3.3')
            self.assertFalse(r['update_available']);self.assertNotIn('release_url',r)

    def test_manual_check_bypasses_failed_cache(self):
        with patch.object(updates.urllib.request,'urlopen',side_effect=[OSError('offline'),self.response('v1.3.3')]) as request:
            self.assertEqual(updates.check_release('1.3.0')['status'],'unavailable')
            self.assertEqual(updates.check_release('1.3.0',force=True)['status'],'ok')
            self.assertEqual(request.call_count,2)

    def test_failed_checks_expire_earlier_than_successes(self):
        with patch.object(updates.time,'monotonic',return_value=100),patch.object(updates.urllib.request,'urlopen',side_effect=OSError('offline')):
            updates.check_release('1.3.3')
        with patch.object(updates.time,'monotonic',return_value=131),patch.object(updates.urllib.request,'urlopen',return_value=self.response('v1.3.3')) as request:
            self.assertEqual(updates.check_release('1.3.3')['status'],'ok');request.assert_called_once()

    def test_opt_out(self):
        with patch.dict('os.environ',{'VAOS_UPDATE_CHECK':'0'}),patch.object(updates.urllib.request,'urlopen') as request:
            self.assertEqual(updates.check_release('1.2.5')['status'],'disabled')
            request.assert_not_called()
