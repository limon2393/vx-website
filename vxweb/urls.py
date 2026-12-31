from django.contrib import admin
from django.contrib.sitemaps import GenericSitemap, Sitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import path, re_path, reverse
from django.views.generic import RedirectView
from django.conf import settings
from django.views.static import serve
from website import models as m, views as v


class Pages(Sitemap):
    def items(self): return ['index', 'services', 'products', 'projects', 'about', 'contact']
    def location(self, name): return reverse(name)


maps = {'pages': Pages, 'services': GenericSitemap({'queryset': m.SubService.objects.filter(active=True).exclude(description='')}),
        'products': GenericSitemap({'queryset': m.Product.objects.filter(active=True)}),
        'projects': GenericSitemap({'queryset': m.Project.objects.filter(active=True)})}

urlpatterns = [
    path('', v.index, name='index'),
    path('our-services', v.services, name='services'),
    path('our-services/<slug:slug>', v.service, name='service'),
    path('products', v.products, name='products'),
    path('products/<slug:slug>', v.product, name='product'),
    path('projects', v.projects, name='projects'),
    path('project/<path:slug>', v.project, name='project'),
    path('about', v.about, name='about'),
    path('contact', v.contact, name='contact'),
    path('contact/send', v.contact_send, name='contact.send'),
    # Addresses from the old website
    path('Services/<path:slug>', v.old_service),
    path('services/<path:slug>', v.old_group),
    path('service/list', v.old_group),
    path('service/home/<int:pk>', v.old_home_service),
    path('client', v.old_page, {'to': 'about'}),
    path('Management/Profile', v.old_page, {'to': 'about'}),
    re_path(r'^(?:post|career)(?:[/-].*)?$', v.old_page, {'to': 'index'}),
    path('robots.txt', v.robots),
    path('sitemap.xml', sitemap, {'sitemaps': maps}),
    path('favicon.ico', RedirectView.as_view(url='/static/image/Favicon-01.png')),
    path('vx-admin/', admin.site.urls),
    re_path(r'^media/(?P<path>.+\.(?:jpg|png|webp))$', serve, {'document_root': settings.MEDIA_ROOT}),
]
handler404 = v.not_found
