import io, uuid, warnings
import nh3
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.core.files.base import ContentFile
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from PIL import Image, ImageOps

MAX_UPLOAD = 8 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 40_000_000
TAGS = {'p', 'br', 'b', 'strong', 'i', 'em', 'u', 's', 'sub', 'sup', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'a',
        'blockquote', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'span', 'div', 'hr'}


def clean_html(text):
    """Keep simple formatting only. Scripts, frames, forms and event handlers are removed."""
    return nh3.clean(text or '', tags=TAGS, attributes={'a': {'href', 'title', 'target'}, 'td': {'colspan', 'rowspan'},
                                                       'th': {'colspan', 'rowspan'}, '*': {'style'}},
                     filter_style_properties={'text-align', 'font-weight', 'font-style', 'text-decoration', 'color', 'padding-left'},
                     url_schemes={'http', 'https', 'mailto', 'tel'})


class RichTextField(models.TextField):
    def pre_save(self, obj, add):
        value = clean_html(getattr(obj, self.attname))
        setattr(obj, self.attname, value)
        return value


def upload_path(obj, name):
    return f'{obj._meta.model_name}/{uuid.uuid4().hex}.{name.rsplit(".", 1)[-1].lower()}'


def check_upload(f):
    if getattr(f, '_committed', True) and not hasattr(f, 'file'):
        return
    if f.size > MAX_UPLOAD:
        raise ValidationError('The picture is larger than 8 MB.')


class SafeImageField(models.ImageField):
    """Accepts real JPG, PNG or WebP pictures only and re-draws each one, so nothing hidden in the file survives."""
    def __init__(self, *a, **k):
        k.setdefault('upload_to', upload_path); k.setdefault('validators', [check_upload]); k.setdefault('max_length', 200)
        super().__init__(*a, **k)

    def pre_save(self, obj, add):
        f = getattr(obj, self.attname)
        if f and not f._committed:
            try:
                f.open('rb')
                with warnings.catch_warnings():
                    warnings.simplefilter('error', Image.DecompressionBombWarning)
                    im = Image.open(f, formats=['JPEG', 'PNG', 'WEBP'])
                    kind = im.format
                    im = ImageOps.exif_transpose(im)
                    im.thumbnail((2400, 2400))
                    out = io.BytesIO()
                    if kind == 'PNG':
                        im.save(out, 'PNG', optimize=True); ext = 'png'
                    elif kind == 'WEBP':
                        im.save(out, 'WEBP', quality=88); ext = 'webp'
                    else:
                        im.convert('RGB').save(out, 'JPEG', quality=88, optimize=True, progressive=True); ext = 'jpg'
            except Exception as e:
                raise ValidationError({self.name: 'This file is not a picture that can be used.'}) from e
            f.save(f'x.{ext}', ContentFile(out.getvalue()), save=False)
        return f


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra):
        user = self.model(email=self.normalize_email(email).lower(), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        return self.create_user(email, password, is_staff=True, is_superuser=True, **extra)

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)


class User(AbstractUser):
    username = None
    email = models.EmailField('email', unique=True)
    USERNAME_FIELD, REQUIRED_FIELDS = 'email', []
    objects = UserManager()

    def __str__(self):
        return self.email


class Slugged(models.Model):
    slug = models.CharField('web address', max_length=191, unique=True, blank=True,
                            validators=[RegexValidator(r'^[\w&-]+(?:[/.][\w&-]+)*\Z', 'Use letters, numbers and hyphens only.')],
                            help_text='Last part of the page address. Leave empty to create it from the title.')
    slug_from = 'name'

    class Meta:
        abstract = True

    def save(self, *a, **k):
        if not self.slug:
            base = slugify(getattr(self, self.slug_from))[:170] or 'item'
            slug, n = base, 2
            while type(self).objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f'{base}-{n}', n + 1
            self.slug = slug
        super().save(*a, **k)


class Category(Slugged):
    name = models.CharField(max_length=191)
    class Meta: verbose_name_plural = 'blog categories'; verbose_name = 'blog category'; ordering = ['id']
    def __str__(self): return self.name


class Tag(Slugged):
    name = models.CharField(max_length=191)
    class Meta: verbose_name = 'blog tag'; ordering = ['id']
    def __str__(self): return self.name


class Post(Slugged):
    slug_from = 'title'
    title = models.CharField(max_length=191)
    category = models.ForeignKey(Category, models.SET_NULL, null=True, blank=True, related_name='posts')
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts')
    image = SafeImageField(blank=True)
    description = RichTextField('text', blank=True)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField('date', default=timezone.now)
    class Meta: verbose_name = 'blog post'; ordering = ['-id']
    def __str__(self): return self.title
    def get_absolute_url(self): from django.urls import reverse; return reverse('post.details', args=[self.slug])


class Step(models.Model):
    order = models.PositiveSmallIntegerField(default=1)
    name = models.CharField('heading', max_length=191)
    text = RichTextField(blank=True)
    image = SafeImageField(blank=True)
    class Meta: abstract = True; ordering = ['order', 'id']
    def __str__(self): return self.name


class HomeService(models.Model):
    title = models.CharField(max_length=191)
    description = RichTextField(blank=True)
    image = SafeImageField(blank=True)
    projects = models.PositiveIntegerField('number of projects', null=True, blank=True)
    published = models.BooleanField(default=True)
    class Meta: verbose_name = 'home page service'; ordering = ['-id']
    def __str__(self): return self.title
    def get_absolute_url(self): from django.urls import reverse; return reverse('service_home.details', args=[self.pk])


class HomeServiceStep(Step):
    parent = models.ForeignKey(HomeService, models.CASCADE, related_name='steps')
    class Meta(Step.Meta): abstract = False; verbose_name = 'work process step'


class Service(Slugged):
    name = models.CharField(max_length=191)
    summary = models.TextField('short text', blank=True)
    class Meta: verbose_name = 'service group'; ordering = ['id']
    def __str__(self): return self.name
    def get_absolute_url(self): from django.urls import reverse; return reverse('services') + '#' + self.slug


class SubService(Slugged):
    service = models.ForeignKey(Service, models.CASCADE, related_name='subs', verbose_name='group')
    name = models.CharField(max_length=191)
    summary = models.CharField('one-line summary', max_length=250, blank=True)
    description = RichTextField('full text', blank=True, help_text='The service gets its own page only when this is filled in.')
    image = SafeImageField(blank=True)
    projects = models.PositiveIntegerField('number of projects', null=True, blank=True)
    order = models.PositiveSmallIntegerField(default=100)
    active = models.BooleanField('published', default=True)
    class Meta: verbose_name = 'service'; ordering = ['order', 'id']
    def __str__(self): return self.name
    def get_absolute_url(self): from django.urls import reverse; return reverse('service', args=[self.slug])


class SubServiceStep(Step):
    parent = models.ForeignKey(SubService, models.CASCADE, related_name='steps')
    class Meta(Step.Meta): abstract = False; verbose_name = 'work process step'


class Slider(models.Model):
    title = models.CharField(max_length=191)
    image = SafeImageField()
    order = models.PositiveSmallIntegerField(default=1)
    active = models.BooleanField(default=True)
    class Meta: verbose_name = 'home page slide'; ordering = ['order', 'id']
    def __str__(self): return self.title


class Client(models.Model):
    name = models.CharField(max_length=191)
    link = models.URLField('website', blank=True, max_length=300)
    image = SafeImageField('logo')
    active = models.BooleanField(default=True)
    class Meta: ordering = ['id']
    def __str__(self): return self.name


class Counter(models.Model):
    name = models.CharField(max_length=191)
    number = models.PositiveIntegerField()
    active = models.BooleanField(default=True)
    class Meta: verbose_name = 'home page counter'; ordering = ['id']
    def __str__(self): return f'{self.name}: {self.number}'


class ProjectCategory(models.Model):
    name = models.CharField(max_length=191)
    active = models.BooleanField(default=True)
    class Meta: verbose_name_plural = 'project categories'; ordering = ['id']
    def __str__(self): return self.name


class Project(Slugged):
    slug_from = 'title'
    STATUS = [('ongoing', 'Ongoing'), ('complete', 'Complete'), ('soon', 'Coming soon')]
    title = models.CharField(max_length=191)
    category = models.ForeignKey(ProjectCategory, models.SET_NULL, null=True, blank=True, related_name='projects')
    status = models.CharField(max_length=10, choices=STATUS, default='complete')
    cover_image = SafeImageField(blank=True)
    client_name = models.CharField('client', max_length=191, blank=True)
    location = models.CharField(max_length=191, blank=True)
    year = models.CharField('year completed', max_length=50, blank=True)
    project_leader = models.CharField(max_length=191, blank=True)
    summary = models.CharField('one-line summary', max_length=250, blank=True)
    figure = models.CharField('key figure', max_length=20, blank=True, help_text='Optional, for example 230.')
    figure_label = models.CharField(max_length=80, blank=True, help_text='What the figure counts.')
    description = RichTextField(blank=True)
    order = models.PositiveSmallIntegerField(default=100)
    active = models.BooleanField('published', default=True)
    class Meta: ordering = ['order', 'id']
    def __str__(self): return self.title
    def get_absolute_url(self): from django.urls import reverse; return reverse('project', args=[self.slug])
    @property
    def first_image(self):
        if self.cover_image:
            return self.cover_image
        pics = list(self.images.all())
        return pics[0].image if pics else None


class Product(Slugged):
    MODELS = [('camera', 'Dome camera'), ('reader', 'Card reader'), ('turnstile', 'Turnstile'), ('fire', 'Fire panel and detector'),
              ('detector', 'Walk-through metal detector'), ('scanner', 'Baggage scanner'), ('light', 'LED downlight'), ('vrf', 'VRF outdoor unit'),
              ('generator', 'Generator'), ('kitchen', 'Kitchen range')]
    name = models.CharField(max_length=191)
    group = models.CharField(max_length=80, help_text='For example Security, Building systems, Workplace.')
    summary = models.CharField('one-line summary', max_length=250)
    description = RichTextField(blank=True)
    features = models.TextField('what it does', blank=True, help_text='One point on each line.')
    uses = models.TextField('where it is used', blank=True, help_text='One place on each line.')
    model_3d = models.CharField('3D model', max_length=20, choices=MODELS, blank=True, help_text='Choose a built-in 3D model, or leave empty and add a photo.')
    image = SafeImageField('photo', blank=True)
    service = models.ForeignKey(SubService, models.SET_NULL, null=True, blank=True, related_name='products')
    projects = models.ManyToManyField(Project, blank=True, related_name='products', verbose_name='used in projects')
    order = models.PositiveSmallIntegerField(default=100)
    active = models.BooleanField('published', default=True)
    class Meta: ordering = ['order', 'id']
    def __str__(self): return self.name
    def get_absolute_url(self): from django.urls import reverse; return reverse('product', args=[self.slug])


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, models.CASCADE, related_name='images')
    image = SafeImageField()
    class Meta: ordering = ['id']
    def __str__(self): return f'Picture {self.pk}'


class TeamMember(models.Model):
    name = models.CharField(max_length=191)
    designation = models.CharField(max_length=191, blank=True)
    details = models.TextField('quote or short profile', blank=True)
    image = SafeImageField('photo', blank=True)
    order = models.PositiveSmallIntegerField(default=1)
    published = models.BooleanField(default=False)
    class Meta: verbose_name = 'management profile'; ordering = ['order', 'id']
    def __str__(self): return self.name


class Career(Slugged):
    slug_from = 'title'
    title = models.CharField('job title', max_length=191)
    qualification = RichTextField(blank=True)
    experience = RichTextField(blank=True)
    description = RichTextField(blank=True)
    deadline = models.DateField()
    published = models.BooleanField(default=False)
    class Meta: verbose_name = 'job post'; ordering = ['-id']
    def __str__(self): return self.title
    def get_absolute_url(self): from django.urls import reverse; return reverse('career-details', args=[self.slug])


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=5000)
    ip = models.GenericIPAddressField(null=True)
    created_at = models.DateTimeField('received', auto_now_add=True)
    emailed = models.BooleanField(default=False)
    handled = models.BooleanField(default=False)
    class Meta: ordering = ['-id']
    def __str__(self): return f'{self.name}: {self.subject}'
