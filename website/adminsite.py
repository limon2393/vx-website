import base64, io, secrets
from functools import wraps
import qrcode
from django.contrib import admin
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponseRedirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.decorators import method_decorator
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django_otp import login as otp_login, match_token
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice


def password_link(request, user):
    return request.build_absolute_uri(reverse('admin:set_password', args=[urlsafe_base64_encode(force_bytes(user.pk)),
                                                                         default_token_generator.make_token(user)]))


def new_codes(user):
    StaticDevice.objects.filter(user=user).delete()
    d = StaticDevice.objects.create(user=user, name='Backup codes')
    codes = [f'{secrets.randbelow(10**8):08d}' for _ in range(8)]
    for c in codes:
        d.token_set.create(token=c)
    return codes


class VXAdminSite(admin.AdminSite):
    site_header = 'VX Services website'
    site_title = 'VX website admin'
    index_title = 'Website content'
    enable_nav_sidebar = True

    def has_permission(self, request):
        u = request.user
        return u.is_active and u.is_staff and u.is_verified()

    @method_decorator(never_cache)
    def login(self, request, extra_context=None):
        u = request.user
        if u.is_authenticated and u.is_active and u.is_staff and not u.is_verified():
            url = reverse('admin:two_step')
            nxt = request.GET.get('next', '')
            return HttpResponseRedirect(url + (f'?next={nxt}' if nxt.startswith('/vx-admin/') else ''))
        return super().login(request, extra_context)

    def get_urls(self):
        return [path('two-step/', self.two_step, name='two_step'),
                path('set-password/<uidb64>/<token>/', self.set_password, name='set_password'),
                ] + super().get_urls()

    @property
    def two_step(self):
        @never_cache
        @csrf_protect
        def view(request):
            u = request.user
            if not (u.is_authenticated and u.is_active and u.is_staff):
                return redirect_to_login(request.get_full_path(), reverse('admin:login'))
            nxt = request.GET.get('next', '')
            if not url_has_allowed_host_and_scheme(nxt, {request.get_host()}, request.is_secure()):
                nxt = reverse('admin:index')
            if u.is_verified():
                return HttpResponseRedirect(nxt)
            ctx = {**self.each_context(request), 'title': 'Two-step login', 'error': ''}
            confirmed = TOTPDevice.objects.filter(user=u, confirmed=True).exists()
            token = ''.join(request.POST.get('token', '').split())
            if confirmed:
                if request.method == 'POST':
                    d = match_token(u, token) if token.isdigit() and len(token) in (6, 8) else None
                    if d:
                        otp_login(request, d)
                        return HttpResponseRedirect(nxt)
                    ctx['error'] = 'That code did not work. Wait for a new code and try again.'
                return TemplateResponse(request, 'admin/two_step.html', ctx)
            dev = TOTPDevice.objects.filter(user=u, confirmed=False).first() or TOTPDevice.objects.create(user=u, name='Phone', confirmed=False)
            if request.method == 'POST':
                if token.isdigit() and len(token) == 6 and dev.verify_is_allowed()[0] and dev.verify_token(token):
                    dev.confirmed = True
                    dev.save()
                    otp_login(request, dev)
                    return TemplateResponse(request, 'admin/backup_codes.html', {**ctx, 'title': 'Your backup codes', 'codes': new_codes(u), 'next': nxt})
                ctx['error'] = 'That code did not work. Check that your phone shows the right time and try again.'
            buf = io.BytesIO()
            qrcode.make(dev.config_url, box_size=6, border=2).save(buf)
            ctx.update(setup=True, qr=base64.b64encode(buf.getvalue()).decode(), key=base64.b32encode(dev.bin_key).decode())
            return TemplateResponse(request, 'admin/two_step.html', ctx)
        return view

    @property
    def set_password(self):
        from .models import User

        @sensitive_post_parameters()
        @never_cache
        @csrf_protect
        def view(request, uidb64, token):
            try:
                user = User.objects.get(pk=urlsafe_base64_decode(uidb64).decode(), is_active=True)
            except (ValueError, OverflowError, User.DoesNotExist, UnicodeDecodeError):
                user = None
            valid = user is not None and default_token_generator.check_token(user, token)
            form = SetPasswordForm(user, request.POST or None) if valid else None
            if valid and request.method == 'POST' and form.is_valid():
                form.save()
                return HttpResponseRedirect(reverse('admin:login'))
            ctx = {'site_header': self.site_header, 'site_title': self.site_title, 'title': 'Choose your password', 'form': form, 'who': user if valid else None}
            r = TemplateResponse(request, 'admin/set_password.html', ctx)
            r['Referrer-Policy'] = 'same-origin'
            return r
        return view
