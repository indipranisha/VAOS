"""Bounded, cached checks of published stable releases; never installs code."""
from __future__ import annotations
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

REPOSITORY = 'https://github.com/indipranisha/VAOS'
API_URL = 'https://api.github.com/repos/indipranisha/VAOS/releases/latest'
LATEST_URL = REPOSITORY + '/releases/latest'
SUCCESS_CACHE_SECONDS = 3600
FAILURE_CACHE_SECONDS = 30
NETWORK_BUDGET_SECONDS = 4
API_TIMEOUT_SECONDS = 2
_lock = threading.Lock()
_cached = None
_checked = 0.0


def version_tuple(value):
    if not isinstance(value, str) or not re.fullmatch(r'v?\d+\.\d+\.\d+', value):
        raise ValueError('Expected stable semantic version')
    return tuple(int(part) for part in value.lstrip('v').split('.'))


def _newer(latest, installed):
    def key(value):
        match=re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)(?:-beta\.?(\d+))?',value or '')
        if not match:raise ValueError('Unsupported version')
        major,minor,patch,beta=match.groups()
        return (int(major),int(minor),int(patch),1 if beta is None else 0,int(beta or 0))
    try:return key(latest)>key(installed)
    except (ValueError,TypeError):return False


def check_release(installed, *, force=False):
    """Cache successful checks for an hour, failures briefly; manual checks retry."""
    global _cached, _checked
    if os.getenv('VAOS_UPDATE_CHECK', '1').lower() in ('0', 'false', 'off'):
        return {'status': 'disabled', 'installed': installed}
    with _lock:
        ttl = SUCCESS_CACHE_SECONDS if _cached and _cached.get('status') in {'ok', 'no_release'} else FAILURE_CACHE_SECONDS
        if not force and _cached is not None and time.monotonic() - _checked < ttl:
            return {**_cached, 'installed': installed, 'update_available': bool(_cached.get('latest') and _newer(_cached['latest'],installed))}
        result = {'status': 'unavailable', 'update_available': False,
                  'releases_url': REPOSITORY + '/releases',
                  'checked_at': datetime.now(timezone.utc).isoformat()}
        deadline = time.monotonic() + NETWORK_BUDGET_SECONDS
        request = urllib.request.Request(API_URL, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'VAOS-release-check'})
        try:
            with urllib.request.urlopen(request, timeout=API_TIMEOUT_SECONDS) as response:
                raw = response.read(512001)
            if len(raw) > 512000:
                raise ValueError('Release response too large')
            release = json.loads(raw)
            latest = release.get('tag_name')
            version_tuple(latest)
            if release.get('draft') or release.get('prerelease'):
                raise ValueError('Not a stable release')
            # Build our own link: untrusted response URLs never become UI links.
            result.update(status='ok', latest=latest.lstrip('v'),
                          release_url=REPOSITORY + '/releases/tag/' + latest,
                          update_available=_newer(latest,installed))
        except urllib.error.HTTPError as error:
            if error.code == 404:
                result['status'] = 'no_release'
            elif error.code in {403, 429}:
                result['status'] = 'rate_limited'
                # GitHub's documented latest-release permalink avoids the public
                # REST quota. No credentials are attached, and HTML is not parsed.
                remaining = deadline - time.monotonic()
                if remaining > 0:
                    fallback = urllib.request.Request(LATEST_URL, headers={'User-Agent':'VAOS-release-check'}, method='HEAD')
                    try:
                        with urllib.request.urlopen(fallback, timeout=remaining) as response:
                            final_url = response.geturl()
                        prefix = REPOSITORY + '/releases/tag/'
                        if not isinstance(final_url, str) or not final_url.startswith(prefix):
                            raise ValueError('Unexpected latest-release destination')
                        latest = final_url[len(prefix):]
                        version_tuple(latest)
                        result.update(status='ok', latest=latest.lstrip('v'), source='github_latest_permalink',
                                      release_url=prefix+latest, update_available=_newer(latest,installed))
                    except urllib.error.HTTPError as fallback_error:
                        if fallback_error.code == 404:result['status']='no_release'
                    except (OSError, ValueError, TypeError, AttributeError):
                        pass
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        _cached, _checked = result, time.monotonic()
        return {**result, 'installed': installed}
