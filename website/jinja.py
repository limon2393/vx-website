import functools, hashlib, re
from pathlib import Path
from urllib.parse import quote
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.cache import cache
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from jinja2 import Environment
from markupsafe import Markup
from .models import Service, clean_html
import html


def img(f, default=''):
    try:
        return f.url if f else default
    except (ValueError, AttributeError):
        return default


def rich(text):
    return Markup(clean_html(text))


def excerpt(text, n):
    t = re.sub(r'\s+', ' ', html.unescape(strip_tags(re.sub(r'<(/p|/h\d|br|/li)[^>]*>', ' ', text or '')))).strip()
    return t if len(t) <= n else t[:n].rstrip() + '...'


@functools.lru_cache(maxsize=None)
def stamp(path):
    f = finders.find(path) or settings.STATIC_ROOT / path
    try:
        return hashlib.sha256(Path(f).read_bytes()).hexdigest()[:10]
    except OSError:
        return ''


def asset(path):
    """Address of a design file. The code at the end changes with the file, so browsers never show an old copy."""
    v = stamp(path)
    return static(path) + (f'?v={v}' if v else '')


def environment(**options):
    options['autoescape'] = True
    env = Environment(**options)
    env.globals.update(asset=asset, route=lambda name, *a: reverse(name, args=a), img=img)
    env.filters.update(rich=rich, excerpt=excerpt)
    return env


def common(request):
    return {'path': request.path.strip('/') or '/', 'year': timezone.localdate().year, 'nonce': request.csp_nonce,
            'menu': Service.objects.prefetch_related('subs'), 'preview': settings.PREVIEW}
