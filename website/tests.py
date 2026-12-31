import io, re, shutil, tempfile
from datetime import date, timedelta
from django.conf import settings
from django.contrib.auth.models import Group
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client as C, TestCase, override_settings
from django.urls import reverse
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice
from PIL import Image
from . import models as m

MEDIA = tempfile.mkdtemp()
PW = 'Long-enough-Pass-91!'


def png(extra=b'', fmt='PNG'):
    b = io.BytesIO(); Image.new('RGB', (30, 20), 'red').save(b, fmt); return b.getvalue() + extra


@override_settings(MEDIA_ROOT=MEDIA, SECURE_SSL_REDIRECT=False, CACHES={'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}})
class Site(TestCase):
    @classmethod
    def tearDownClass(cls): super().tearDownClass(); shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        self.boss = m.User.objects.create_superuser('boss@example.com', PW)

    def enter(self, user, c=None):
        c = c or C(); c.force_login(user, backend='django.contrib.auth.backends.ModelBackend')
        d, _ = TOTPDevice.objects.get_or_create(user=user, confirmed=True, defaults={'name': 'p'})
        s = c.session; s['otp_device_id'] = d.persistent_id; s.save(); return c

    def test_no_registration(self):
        for u in ('/register', '/login', '/User/Register', '/vx-admin/register/'):
            self.assertIn(self.client.get(u, follow=True).status_code, (404, 200)); self.assertNotContains(self.client.get(u, follow=True), 'Confirm Password', status_code=self.client.get(u, follow=True).status_code)
        self.assertEqual(self.client.post('/register', {'email': 'x@x.com', 'password': PW}).status_code, 404)

    def test_every_admin_page_needs_login(self):
        from django.contrib import admin
        for model in admin.site._registry:
            u = reverse(f'admin:{model._meta.app_label}_{model._meta.model_name}_changelist')
            self.assertEqual(self.client.get(u).status_code, 302, u); self.assertIn('login', self.client.get(u).url)

    def test_password_alone_is_not_enough(self):
        c = C(); r = c.post('/vx-admin/login/?next=/vx-admin/', {'username': 'boss@example.com', 'password': PW, 'next': '/vx-admin/'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(c.get('/vx-admin/website/product/').status_code, 302)
        r = c.get('/vx-admin/two-step/'); self.assertContains(r, 'Scan this picture')
        d = TOTPDevice.objects.get(user=self.boss)
        self.assertContains(c.post('/vx-admin/two-step/', {'token': '000000'}), 'did not work')
        TOTPDevice.objects.update(throttling_failure_count=0, throttling_failure_timestamp=None)
        r = c.post('/vx-admin/two-step/', {'token': f'{totp(d.bin_key):06d}'}); self.assertContains(r, 'Save these codes')
        self.assertEqual(c.get('/vx-admin/website/product/').status_code, 200)
        code = r.context['codes'][0]
        for want in (302, 200):                            # a backup code works once only
            c2 = C(); c2.post('/vx-admin/login/', {'username': 'boss@example.com', 'password': PW}); TOTPDevice.objects.update(throttling_failure_count=0, throttling_failure_timestamp=None)
            from django_otp.plugins.otp_static.models import StaticDevice; StaticDevice.objects.update(throttling_failure_count=0, throttling_failure_timestamp=None)
            self.assertEqual(c2.post('/vx-admin/two-step/', {'token': code}).status_code, want)
        self.assertNotContains(C().get('/vx-admin/login/'), 'Scan this')

    def test_second_browser_cannot_enrol_new_phone(self):
        TOTPDevice.objects.create(user=self.boss, confirmed=True)
        c = C(); c.post('/vx-admin/login/', {'username': 'boss@example.com', 'password': PW})
        self.assertNotContains(c.get('/vx-admin/two-step/'), 'Scan this picture')

    def test_lockout(self):
        for i in range(5): r = self.client.post('/vx-admin/login/', {'username': 'boss@example.com', 'password': 'no'})
        self.assertEqual(r.status_code, 429)
        self.assertEqual(self.client.post('/vx-admin/login/', {'username': 'boss@example.com', 'password': PW}).status_code, 429)
        self.assertEqual(self.client.post('/vx-admin/login/', {'username': ' BOSS@example.com', 'password': PW}).status_code, 429)

    def test_bad_uploads_refused(self):
        c = self.enter(self.boss)
        php = b'<?php system($_GET["c"]); ?>'
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>'
        for name, data in [('a.php', php), ('a.phar', png()), ('a.shtml', png()), ('a.jpg', php), ('a.png', b'GIF89a' + php), ('a.svg', svg), ('a.php.jpg', php), ('a.gif', png(fmt='GIF')), ('a.png', png(fmt='GIF')), ('a.png', b'x' * (9 * 1024 * 1024))]:
            try:
                r = c.post('/vx-admin/website/client/add/', {'name': 'X', 'link': '', 'active': 'on', 'image': SimpleUploadedFile(name, data)})
                self.assertEqual(r.status_code, 200, name)
            except ValidationError: pass
            self.assertEqual(m.Client.objects.count(), 0, name)

    def test_good_upload_is_redrawn_and_renamed(self):
        c = self.enter(self.boss)
        r = c.post('/vx-admin/website/client/add/', {'name': 'X', 'link': 'https://x.com', 'active': 'on', 'image': SimpleUploadedFile('../../shell.php.png', png(b'<?php evil'))})
        self.assertEqual(r.status_code, 302); f = m.Client.objects.get().image
        self.assertRegex(f.name, r'^client/[0-9a-f]{32}\.png$'); self.assertNotIn(b'<?php', f.read())

    def test_html_is_cleaned(self):
        g = m.Service.objects.create(name='G')
        p = m.SubService.objects.create(service=g, name='T', description='<p onclick="x()">Hi<script>bad()</script><iframe src=//e></iframe><a href="javascript:x()">l</a><img src=x onerror=x()></p>')
        for bad in ('script', 'onclick', 'iframe', 'javascript', 'onerror'): self.assertNotIn(bad, p.description)
        m.SubService.objects.filter(pk=p.pk).update(description='<script>bad()</script>ok')
        self.assertNotContains(self.client.get(f'/our-services/{p.slug}'), 'bad()')

    def test_web_addresses_are_checked(self):
        c = self.enter(self.boss); g = m.Service.objects.create(name='G')
        for slug, ok in (('fire-alarm', 302), ('../x', 200), ('a b', 200), ('javascript:x', 200), ('//x', 200)):
            r = c.post(f'/vx-admin/website/service/{g.pk}/change/', {'name': 'n', 'slug': slug, 'summary': ''}); self.assertEqual(r.status_code, ok, slug)

    def test_escaping(self):
        x = '"><script>alert(1)</script>'
        g = m.Service.objects.create(name=x, slug='design-consultancy', summary=x); s = m.SubService.objects.create(service=g, name=x, slug='s', summary=x, description='d')
        q = m.Project.objects.create(title=x, slug='q', summary=x, figure=x[:20], figure_label=x, client_name=x, location=x)
        p = m.Product.objects.create(name=x, slug='turnstiles', group=x, summary=x, features=x, uses=x, model_3d='turnstile', service=s); p.projects.add(q)
        m.TeamMember.objects.create(name=x, designation=x, details=x, published=True)
        for u in ('/', '/our-services', '/our-services/s', '/products', '/products/turnstiles', '/projects', '/project/q', '/about', '/contact?about=' + x, '/nope' + x):
            self.assertNotIn('<script>alert(1)', self.client.get(u).content.decode(), u)
        r = self.client.post('/contact/send', {'name': x, 'email': x}); self.assertNotIn('<script>alert(1)', r.content.decode())

    def test_unpublished_items_are_hidden(self):
        g = m.Service.objects.create(name='G'); s = m.SubService.objects.create(service=g, name='Secret service', description='d', active=False)
        p = m.Product.objects.create(name='Secret product', group='a', summary='s', active=False); q = m.Project.objects.create(title='Secret project', active=False); m.TeamMember.objects.create(name='Secret person')
        for u in ('/', '/our-services', '/products', '/projects', '/about', '/sitemap.xml'): self.assertNotIn('ecret', self.client.get(u).content.decode(), u)
        for o in (s, p, q): self.assertEqual(self.client.get(o.get_absolute_url()).status_code, 404)

    def test_new_design_content_and_old_links(self):
        from .management.commands.new_design import GROUPS, SERVICES, PROJECTS
        for slug in GROUPS: m.Service.objects.create(name=slug, slug=slug)
        for slug in PROJECTS: m.Project.objects.create(title=slug, slug=slug)
        with tempfile.TemporaryDirectory() as d:
            from pathlib import Path; from unittest.mock import patch
            with patch('website.management.commands.new_design.DONE', Path(d) / 'done.json'):
                call_command('new_design', verbosity=0); call_command('new_design', verbosity=0)
        self.assertEqual((m.SubService.objects.count(), m.Product.objects.count()), (sum(map(len, SERVICES.values())), 10))
        import re as _re; seen, todo = set(), ['/']
        while todo:
            u = todo.pop()
            if u in seen: continue
            seen.add(u); r = self.client.get(u); self.assertEqual(r.status_code, 200, u)
            todo += [h.split('#')[0] for h in _re.findall(r'href="(/[^"]*)"', r.content.decode()) if not h.startswith('/static') and h.split('#')[0]]
        self.assertGreater(len(seen), 30)
        for old in ('/about', '/client', '/Management/Profile', '/service/list', '/service/home/19', '/services/Design-Consultancy', '/Services/Building-Repair-24/7', '/Services/Access-Control-System', '/Services/unknown', '/post', '/post/details/Surveillance-&-security', '/career-list'):
            self.assertEqual(self.client.get(old, follow=True).status_code, 200, old)
        self.assertEqual(self.client.get('/Services/Access-Control-System').url, '/our-services/access-control')

    def good(self, **k): return {'name': 'A', 'email': 'a@b.com', 'phone': '+8801700000000', 'subject': 'Hi', 'message': 'Hello', 'website': '', **k}

    @override_settings(CONTACT_TO=['t@example.com'], PREVIEW=False)
    def test_contact(self):
        self.assertRedirects(self.client.post('/contact/send', self.good()), '/contact')
        self.assertEqual(len(mail.outbox), 1); self.assertEqual(mail.outbox[0].reply_to, ['a@b.com'])
        self.client.post('/contact/send', self.good(website='spam')); self.assertEqual(m.ContactMessage.objects.count(), 1)
        self.client.post('/contact/send', self.good(subject='Hi\r\nBcc: v@v.com')); self.assertNotIn('\n', mail.outbox[-1].subject); self.assertEqual(mail.outbox[-1].recipients(), ['t@example.com'])
        for i in range(6): self.client.post('/contact/send', self.good())
        self.assertEqual(m.ContactMessage.objects.count(), 5)
        self.assertEqual(self.client.get('/contact/send').status_code, 405)

    def test_csrf(self):
        c = C(enforce_csrf_checks=True)
        self.assertEqual(c.post('/contact/send', self.good()).status_code, 403)
        self.assertEqual(c.post('/vx-admin/login/', {'username': 'a', 'password': 'b'}).status_code, 403)

    def test_admin_has_vx_look(self):
        self.assertContains(self.client.get('/vx-admin/login/'), 'admin_vx/admin.css')

    def test_headers(self):
        r = self.client.get('/'); csp = r['Content-Security-Policy']
        n = re.search(r"'nonce-([^']+)'", csp)[1]; self.assertNotEqual(n, re.search(r"'nonce-([^']+)'", self.client.get('/')['Content-Security-Policy'])[1])
        self.assertNotIn("'unsafe-inline'", csp.split('style-src')[0]); self.assertEqual(r['X-Content-Type-Options'], 'nosniff'); self.assertEqual(r['X-Frame-Options'], 'SAMEORIGIN')
        for s in re.findall(r'<script(?![^>]*src)[^>]*>', r.content.decode()): self.assertIn(n, s)

    def test_editor_limits(self):
        call_command('first_admin', 'boss@example.com', verbosity=0)
        ed = m.User.objects.create_user('ed@example.com', PW, is_staff=True); ed.groups.add(Group.objects.get(name='Content editors')); c = self.enter(ed)
        self.assertEqual(c.get('/vx-admin/website/product/').status_code, 200)
        for u in ('/vx-admin/website/user/', f'/vx-admin/website/user/{self.boss.pk}/change/', '/vx-admin/auth/group/', '/vx-admin/admin/logentry/', '/vx-admin/axes/accessattempt/'): self.assertEqual(c.get(u).status_code, 403, u)
        plain = m.User.objects.create_user('p@example.com', PW); self.assertEqual(self.enter(plain).get('/vx-admin/website/product/').status_code, 302)

    def test_password_link_once(self):
        from .adminsite import password_link
        from django.test import RequestFactory
        u = m.User.objects.create_user('n@example.com', None, is_staff=True); url = password_link(RequestFactory().get('/'), u).replace('http://testserver', '')
        self.assertContains(self.client.post(url, {'new_password1': 'short', 'new_password2': 'short'}), 'too short')
        self.assertEqual(self.client.post(url, {'new_password1': PW, 'new_password2': PW}).status_code, 302)
        self.assertContains(self.client.get(url), 'expired')

    def test_two_step_secret_not_in_admin(self):
        c = self.enter(self.boss)
        self.assertEqual(c.get('/vx-admin/otp_totp/totpdevice/').status_code, 404)

    def test_no_file_escape(self):
        for u in ('/media/../private/site.json', '/media/%2e%2e/private/site.json', '/media/x.php', '/static/../private/site.json', '/private/site.json', '/site.sqlite3', '/.env'):
            self.assertIn(self.client.get(u).status_code, (400, 404), u)

    def test_open_redirect(self):
        c = self.enter(self.boss)
        self.assertEqual(c.get('/vx-admin/two-step/?next=https://evil.com').url, '/vx-admin/')
