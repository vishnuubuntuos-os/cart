"""
Google OAuth 2.0 sign-in — stdlib only, no extra packages.

Flow:
  1. /accounts/google/start/      → redirect to Google consent screen
  2. /accounts/google/callback/   → exchange code, get user info, login or
                                    redirect to complete-signup page

Only customers can sign in via Google. Business roles (supplier, stockist,
distributor, wholesaler) always use the normal email/password login.

Configuration (.env):
  GOOGLE_CLIENT_ID=...
  GOOGLE_CLIENT_SECRET=...

If either is missing the Google button is hidden and the views return 404.
"""
import hashlib
import json
import os
import secrets
import urllib.parse
import urllib.request
from django.conf import settings

GOOGLE_AUTH_URL  = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO  = 'https://www.googleapis.com/oauth2/v3/userinfo'
SCOPE            = 'openid email profile'


def _client_id():
    return os.environ.get('GOOGLE_CLIENT_ID', '').strip()


def _client_secret():
    return os.environ.get('GOOGLE_CLIENT_SECRET', '').strip()


def google_enabled():
    """True only when both credentials are configured."""
    return bool(_client_id() and _client_secret())


def _redirect_uri(request):
    """Absolute callback URL — works on localhost and production."""
    scheme = 'https' if request.is_secure() else 'http'
    host   = request.get_host()
    return f'{scheme}://{host}/accounts/google/callback/'


def build_auth_url(request):
    """Google consent-screen URL. Stores state in session to prevent CSRF."""
    state = secrets.token_urlsafe(32)
    request.session['google_oauth_state'] = state
    params = {
        'client_id':     _client_id(),
        'redirect_uri':  _redirect_uri(request),
        'response_type': 'code',
        'scope':         SCOPE,
        'state':         state,
        'access_type':   'online',
        'prompt':        'select_account',
    }
    return GOOGLE_AUTH_URL + '?' + urllib.parse.urlencode(params)


def _post_json(url, data):
    """POST url-encoded data, return parsed JSON response."""
    encoded = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=encoded, method='POST')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


def _get_json(url, token):
    """GET url with Bearer token, return parsed JSON."""
    req = urllib.request.Request(url)
    req.add_header('Authorization', f'Bearer {token}')
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


def exchange_code(request, code):
    """Exchange auth code → access token → user info dict.
    Returns {'email': ..., 'name': ..., 'given_name': ..., 'sub': ...}
    Raises ValueError with a user-safe message on any failure.
    """
    try:
        token_data = _post_json(GOOGLE_TOKEN_URL, {
            'code':          code,
            'client_id':     _client_id(),
            'client_secret': _client_secret(),
            'redirect_uri':  _redirect_uri(request),
            'grant_type':    'authorization_code',
        })
    except Exception as exc:
        raise ValueError(f'Could not reach Google: {exc}')

    access_token = token_data.get('access_token')
    if not access_token:
        raise ValueError('Google did not return an access token.')

    try:
        info = _get_json(GOOGLE_USERINFO, access_token)
    except Exception as exc:
        raise ValueError(f'Could not fetch user info from Google: {exc}')

    email = info.get('email', '').strip().lower()
    if not email:
        raise ValueError('Google did not return an email address.')
    if not info.get('email_verified'):
        raise ValueError('Your Google account email is not verified. Please verify it first.')

    return {
        'email':      email,
        'name':       info.get('name', ''),
        'given_name': info.get('given_name', ''),
        'sub':        info.get('sub', ''),          # Google user ID
    }
