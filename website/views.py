import logging
from datetime import timedelta
from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from . import models as m
from . import legacy
from .forms import ContactForm

log = logging.getLogger(__name__)


def page(request, name, **ctx):
    return render(request, f'site/{name}.html', ctx, using='jinja2')


SYSTEMS = [  # key in the 3D building, label, product, text
    ('access', 'Access control', 'access-control', 'Reception and flap barriers on Level 1 of the left wing, just before the connecting bridge, with HID card readers at the floor doors.'),
    ('cctv', 'Cameras', 'ip-cameras', 'IP cameras on the front steps, around the perimeter and on every floor of the connecting building, with recording and remote viewing.'),
    ('fire', 'Fire detection', 'fire-detection', 'Detectors on each floor report to one panel.'),
    ('lighting', 'Lighting', 'lighting', 'Office, roof, step and street lighting, shown here after dark.'),
    ('air', 'Air-conditioning', 'vrf-air-conditioning', 'AHU and VRF units on the roof, and two electric chillers in the basement.'),
    ('power', 'Power systems', 'generators', 'A gas turbine and a generator in the yard, solar panels on the roofs, and UPS units in the basement.'),
    ('kitchen', 'Cafeteria', 'kitchen-equipment', 'The kitchen and dining hall on the ground floor, in the middle of the building.'),
]
WORK = {'catering-and-hospitality': ['gp-house-cafeteria']}  # projects shown on a service page
VERBS = {'design-consultancy': 'Design', 'solutions-and-deployment': 'Build', 'facility-management': 'Manage'}


def live_projects():
    return m.Project.objects.filter(active=True).select_related('category').prefetch_related('images')


@require_GET
def index(request):
    found = {g.slug: g for g in m.Service.objects.prefetch_related('subs')}
    groups = []
    for slug, verb in VERBS.items():
        if slug in found:
            found[slug].top = [s for s in found[slug].subs.all() if s.active][:5]
            groups.append((found[slug], verb))
    have = set(m.Product.objects.filter(active=True).values_list('slug', flat=True))
    return page(request, 'index', catering=m.SubService.objects.filter(slug='catering-and-hospitality', active=True).first(), systems=[s for s in SYSTEMS if s[2] in have], groups=groups, client=m.Client.objects.filter(active=True)[:8],
                products=m.Product.objects.filter(active=True)[:10], projects=live_projects()[:4])


@require_GET
def services(request):
    return page(request, 'services')


@require_GET
def service(request, slug):
    if slug == 'food-and-catering':
        return redirect('service', 'catering-and-hospitality', permanent=True)
    s = get_object_or_404(m.SubService.objects.select_related('service').exclude(description=''), slug=slug, active=True)
    return page(request, 'service', s=s, products=s.products.filter(active=True), work=live_projects().filter(slug__in=WORK.get(slug, [])))


@require_GET
def products(request):
    groups = {}
    for p in m.Product.objects.filter(active=True):
        groups.setdefault(p.group, []).append(p)
    return page(request, 'products', groups=list(groups.items()))


@require_GET
def product(request, slug):
    p = get_object_or_404(m.Product.objects.select_related('service'), slug=slug, active=True)
    rest = m.Product.objects.filter(active=True).exclude(pk=p.pk)
    more = sorted(rest, key=lambda q: (q.group != p.group, q.order))[:5]
    return page(request, 'product', p=p, used=live_projects().filter(products=p), more=more)


@require_GET
def projects(request):
    items = list(live_projects())
    cats = sorted({p.category for p in items if p.category}, key=lambda c: c.name)
    return page(request, 'projects', projects=items, cats=cats)


@require_GET
def project(request, slug):
    p = get_object_or_404(live_projects(), slug=slug)
    return page(request, 'project', p=p, products=p.products.filter(active=True), more=live_projects().exclude(pk=p.pk)[:3])


@require_GET
def about(request):
    return page(request, 'about', team=m.TeamMember.objects.filter(published=True), client=m.Client.objects.filter(active=True))


@require_GET
def contact(request):
    return page(request, 'contact', form=ContactForm(), about=request.GET.get('about', '')[:150])


@require_POST
def contact_send(request):
    form = ContactForm(request.POST)
    if not form.is_valid():
        return page(request, 'contact', form=form, errors=['Please check the highlighted boxes and send again.'])
    ip = request.META.get('REMOTE_ADDR')
    if form.cleaned_data['website']:
        messages.success(request, 'Your message was sent. We will contact you soon.')
        return redirect('contact')
    hour = timezone.now() - timedelta(hours=1)
    if m.ContactMessage.objects.filter(ip=ip, created_at__gt=hour).count() >= 5 or m.ContactMessage.objects.filter(created_at__gt=hour).count() >= 60:
        return page(request, 'contact', form=form, errors=['Too many messages were sent. Please try again later or call us.'])
    msg = form.save(commit=False)
    msg.ip = ip
    msg.save()
    if settings.CONTACT_TO and not settings.PREVIEW:
        try:
            EmailMessage(f'Website message: {msg.subject}',
                         f'Name: {msg.name}\nPhone: {msg.phone}\nEmail: {msg.email}\nSubject: {msg.subject}\n\n{msg.message}\n',
                         to=settings.CONTACT_TO, reply_to=[msg.email]).send()
            msg.emailed = True
            msg.save(update_fields=['emailed'])
        except Exception:
            log.exception('Contact email could not be sent')      # the message is still kept in the admin panel
    messages.success(request, 'Your message was sent. We will contact you soon.')
    return redirect('contact')


def moved(request, name, *args, anchor=''):
    r = redirect(reverse(name, args=args) + anchor, permanent=not settings.PREVIEW)
    return r


@require_GET
def old_service(request, slug):
    new = legacy.SERVICES.get(slug, slug)
    if m.SubService.objects.filter(slug=new, active=True).exclude(description='').exists():
        return moved(request, 'service', new)
    return moved(request, 'services')


@require_GET
def old_group(request, slug=''):
    new = legacy.GROUPS.get(slug)
    return moved(request, 'services', anchor=f'#{new}' if new else '')


@require_GET
def old_home_service(request, pk):
    return old_service(request, legacy.HOME.get(pk, ''))


@require_GET
def old_page(request, to, **kwargs):
    return moved(request, to)


@require_GET
def robots(request):
    if settings.PREVIEW:
        return HttpResponse('User-agent: *\nDisallow: /\n', content_type='text/plain')
    return HttpResponse(f'User-agent: *\nDisallow: /vx-admin/\nSitemap: https://{request.get_host()}/sitemap.xml\n', content_type='text/plain')


def not_found(request, exception=None):
    r = page(request, 'error')
    r.status_code = 404
    return r
