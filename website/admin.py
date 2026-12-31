from django import forms
from django.contrib import admin, messages
from django.contrib.admin.models import LogEntry
from django.contrib.auth.admin import GroupAdmin
from django.contrib.auth.models import Group
from django.utils.html import format_html
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice
from . import models as m
from .adminsite import password_link


class RichText(forms.Textarea):
    def __init__(self, attrs=None):
        super().__init__({'class': 'vx-rich', 'rows': 12, **(attrs or {})})

    class Media:
        js = ['admin_vx/tinymce/tinymce.min.js', 'admin_vx/editor.js']


class Base(admin.ModelAdmin):
    formfield_overrides = {m.RichTextField: {'widget': RichText}}
    list_per_page = 50

    @admin.display(description='picture')
    def thumb(self, o):
        f = getattr(o, 'image', None) or getattr(o, 'cover_image', None)
        return format_html('<img src="{}" alt="" style="height:44px;max-width:90px;object-fit:contain">', f.url) if f else '-'




class Pictures(admin.TabularInline):
    model = m.ProjectImage
    extra = 3


@admin.register(m.Service)
class ServiceAdmin(Base):
    list_display = ['name', 'summary']


@admin.register(m.SubService)
class SubServiceAdmin(Base):
    list_display = ['name', 'service', 'summary', 'order', 'active']; list_editable = ['order', 'active']; list_filter = ['service']; search_fields = ['name']
    fields = ['service', 'name', 'slug', 'summary', 'description', 'image', 'order', 'active']


@admin.register(m.Product)
class ProductAdmin(Base):
    list_display = ['name', 'group', 'model_3d', 'order', 'active']; list_editable = ['order', 'active']; list_filter = ['group']; search_fields = ['name']; filter_horizontal = ['projects']


@admin.register(m.Client)
class ClientAdmin(Base):
    list_display = ['thumb', 'name', 'link', 'active']; list_display_links = ['name']; list_editable = ['active']; search_fields = ['name']


@admin.register(m.Project)
class ProjectAdmin(Base):
    list_display = ['thumb', 'title', 'client_name', 'category', 'year', 'order', 'active']; list_display_links = ['title']; list_editable = ['order', 'active']
    list_filter = ['active', 'category', 'status']; search_fields = ['title', 'client_name']; inlines = [Pictures]


@admin.register(m.TeamMember)
class TeamAdmin(Base):
    list_display = ['thumb', 'name', 'designation', 'order', 'published']; list_display_links = ['name']; list_editable = ['order', 'published']


@admin.register(m.ProjectCategory)
class SimpleAdmin(Base):
    search_fields = ['name']


@admin.register(m.ContactMessage)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'name', 'subject', 'phone', 'email', 'handled']; list_editable = ['handled']; list_filter = ['handled']
    readonly_fields = ['name', 'email', 'phone', 'subject', 'message', 'ip', 'created_at', 'emailed']; search_fields = ['name', 'email', 'subject']
    def has_add_permission(self, request): return False


class SuperOnly:
    def has_module_permission(self, r): return r.user.is_superuser
    def has_view_permission(self, r, obj=None): return r.user.is_superuser
    has_add_permission = has_module_permission
    has_change_permission = has_delete_permission = has_view_permission


@admin.register(m.User)
class UserAdmin(SuperOnly, admin.ModelAdmin):
    list_display = ['email', 'first_name', 'last_name', 'is_active', 'is_superuser', 'two_step', 'last_login']
    fields = ['email', 'first_name', 'last_name', 'is_active', 'is_staff', 'is_superuser', 'groups']
    filter_horizontal = ['groups']
    actions = ['make_link', 'reset_two_step']

    @admin.display(boolean=True, description='two-step login')
    def two_step(self, o): return TOTPDevice.objects.filter(user=o, confirmed=True).exists()

    def save_model(self, request, obj, form, change):
        if not change:
            obj.set_unusable_password()
        super().save_model(request, obj, form, change)
        if not change:
            messages.warning(request, f'Send this link to {obj.email} so they can choose their password. It works once, for 24 hours: {password_link(request, obj)}')

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser and obj != request.user

    @admin.action(description='Make a link to choose a new password')
    def make_link(self, request, qs):
        for u in qs:
            messages.warning(request, f'{u.email}: {password_link(request, u)}')
            self.log_change(request, u, 'Made a password link')

    @admin.action(description='Reset two-step login (lost phone)')
    def reset_two_step(self, request, qs):
        for u in qs:
            TOTPDevice.objects.filter(user=u).delete(); StaticDevice.objects.filter(user=u).delete()
            self.log_change(request, u, 'Reset two-step login')
        messages.success(request, 'Done. They will set it up again at the next login.')


for hidden in (Group, TOTPDevice, StaticDevice):      # second-step secrets are never shown in the admin
    if admin.site.is_registered(hidden):
        admin.site.unregister(hidden)
admin.site.register(Group, type('GroupAdmin', (SuperOnly, GroupAdmin), {}))


@admin.register(LogEntry)
class LogAdmin(SuperOnly, admin.ModelAdmin):
    list_display = ['action_time', 'user', '__str__']; list_filter = ['user', 'action_flag']; date_hierarchy = 'action_time'
    def has_add_permission(self, r): return False
    def has_change_permission(self, r, obj=None): return False
    def has_delete_permission(self, r, obj=None): return False
