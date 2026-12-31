from django.contrib.admin import apps


class VXAdminConfig(apps.AdminConfig):
    default_site = 'website.adminsite.VXAdminSite'
