"""Creates an administrator without a password and prints a one-time link where that person chooses it."""
from django.conf import settings
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.tokens import default_token_generator
from django.core.management.base import BaseCommand
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from website.models import User


class Command(BaseCommand):
    def add_arguments(self, p): p.add_argument('email')

    def handle(self, email, **o):
        g, new = Group.objects.get_or_create(name='Content editors')
        if new:
            g.permissions.set(Permission.objects.filter(content_type__app_label='website').exclude(content_type__model='user'))
        u = User.objects.filter(email__iexact=email).first()
        if u is None:
            u = User(email=email.lower(), is_staff=True, is_superuser=True); u.set_unusable_password(); u.save()
        path = reverse('admin:set_password', args=[urlsafe_base64_encode(force_bytes(u.pk)), default_token_generator.make_token(u)])
        (settings.PRIVATE / 'first-login.txt').write_text(f'https://{settings.ALLOWED_HOSTS[0]}{path}\n')
        (settings.PRIVATE / 'first-login.txt').chmod(0o600)
        self.stdout.write('Link saved in private/first-login.txt (works once, 24 hours).')
