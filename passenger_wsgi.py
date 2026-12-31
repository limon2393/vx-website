import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vxweb.settings')
from django.core.wsgi import get_wsgi_application
_django = get_wsgi_application()


def application(environ, start_response):
    if environ.get('HTTPS', '').lower() in ('on', '1'):      # set by the web server, not by visitors
        environ['wsgi.url_scheme'] = 'https'
    return _django(environ, start_response)
