import secrets
from django.conf import settings
from django.http import HttpResponse

GOOGLE_MAP = 'https://www.google.com https://maps.google.com'


class HeadersMiddleware:
    """Content-Security-Policy: a browser runs only scripts that carry this page's one-time code."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.csp_nonce = nonce = secrets.token_urlsafe(16)
        r = self.get_response(request)
        admin = request.path.startswith('/vx-admin/')
        script = ["'self'", f"'nonce-{nonce}'"]
        frame, connect = ["'self'"], ["'self'"]
        if not admin:
            frame += GOOGLE_MAP.split()
        r.headers.setdefault('Content-Security-Policy', '; '.join([
            "default-src 'self'", 'script-src ' + ' '.join(script), "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: blob:", "font-src 'self' data:",
            'frame-src ' + ' '.join(frame), 'connect-src ' + ' '.join(connect),
            "object-src 'none'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'self'"]
            + ([] if settings.DEBUG else ['upgrade-insecure-requests'])))
        r.headers.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=(), payment=(), usb=()')
        if settings.PREVIEW or admin:
            r.headers['X-Robots-Tag'] = 'noindex, nofollow'
        if admin:
            r.headers['Cache-Control'] = 'no-store'
        return r


def locked_out(request, credentials=None, *args, **kwargs):
    return HttpResponse('Too many wrong attempts. Please wait 30 minutes and try again.', status=429, content_type='text/plain')


def login_name(request, credentials=None):
    name = (credentials or {}).get('username') or (credentials or {}).get('email') or request.POST.get('username', '')
    return str(name).strip().lower()[:255]
