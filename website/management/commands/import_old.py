"""One-time import of the old site's content. Pictures are checked and re-drawn; sample content left by intruders is skipped."""
import re
from datetime import datetime
from pathlib import Path
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from website import models as m
from website.oldsql import rows

BAD = re.compile(r'Insights for a Modern Industry|Sample content for validation')
STEPS = 'first second third fourth fifth sixth seventh eighth ninth tenth'.split()
# Original pictures found in the older copy of the site
FIX_HOME = {16: ('home_service/Rh0f6USisaY8HCOllBF8550Axmkfd3bbvfQBlF2Y.jpeg', 'Commercial, Residential and Corporate interior Design, Construction & Solution.'),
            17: ('home_service/u0q3hD110rWgS48pzHRrPDtN8aRiDAkpduBIzwrQ.jpeg', 'Power generation, power distribution, HVAC, Vertical transportation, Plumbing, water systems, Sewage treatment.')}
FIX_POST = {8: 'post/0MQfS6fsqLHTLsxMHIdiVkrEXpphkAlGCR3iJx6l.jpeg', 9: 'post/VhK50Z8IqejlGQ3oBL4uw4ZuqovAVgrNngRqYAEI.jpeg'}


class Command(BaseCommand):
    def add_arguments(self, p): p.add_argument('folder')

    @transaction.atomic
    def handle(self, folder, **o):
        if m.Service.objects.exists():
            raise CommandError('Content is already here.')
        root = Path(folder)
        d = rows((root / 'content.sql').read_text(encoding='utf8'))
        lost = []

        def pic(obj, field, name, *dirs):
            name = (name or '').replace('backend/', '', 1) if (name or '').startswith('backend/') else (name or '')
            if name in ('', '0'):
                return False
            for base in dirs or ('uploads',):
                f = root / base / name
                if f.is_file() and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'):
                    with f.open('rb') as h:
                        setattr(obj, field, File(h, name=f.name)); obj.save()
                    return True
            lost.append(f'{obj._meta.verbose_name} "{obj}": {name}')
            return False

        def when(s): return timezone.make_aware(datetime.fromisoformat(s)) if s else timezone.now()
        def num(s): return int(s) if (s or '').isdigit() else None
        def step(parent, r):
            for i, k in enumerate(STEPS, 1):
                name = r.get(f'{k}_step_name') or ''
                if name in ('', '0') or BAD.search(name): continue
                text = r.get(f'{k}_step') or ''
                s = parent.steps.create(order=i, name=name, text='' if text == '0' or BAD.search(text) else text)
                pic(s, 'image', r.get(f'{k}_step_image'))

        for r in d['categories']: m.Category.objects.create(id=r['id'], name=r['name'], slug=r['slug'])
        for r in d['tags']: m.Tag.objects.create(id=r['id'], name=r['name'], slug=r['slug'])
        for r in d['posts']:
            if BAD.search(r['title']): continue
            hacked = bool(BAD.search(r['description'] or ''))
            p = m.Post.objects.create(id=r['id'], title=r['title'], slug=r['slug'], category=m.Category.objects.filter(id=num(r['category_id'])).first(),
                                      description='' if hacked else r['description'], published=r['status'] == '1' and not hacked, created_at=when(r['created_at']))
            pic(p, 'image', FIX_POST.get(p.pk and int(r['id'])) if hacked else r['image'], 'uploads', 'older')
        for r in d['post_tags']:
            p = m.Post.objects.filter(id=r['post_id']).first()
            if p and m.Tag.objects.filter(id=r['tag_id']).exists(): p.tags.add(r['tag_id'])
        for r in d['service_homes']:
            i = int(r['id']); fix = FIX_HOME.get(i)
            s = m.HomeService.objects.create(id=i, title=r['service_title'], description=fix[1] if fix else r['description'], projects=num(r['project']))
            pic(s, 'image', fix[0] if fix else r['service_image'], 'uploads', 'older'); step(s, r)
        for r in d['services']: m.Service.objects.create(id=r['id'], name=r['name'], slug=r['slug'])
        det = {r['sub_id']: r for r in d['service_details']}
        for r in d['sub_services']:
            x = det.get(r['id'], {})
            if not m.Service.objects.filter(id=r['service_id']).exists(): continue
            s = m.SubService.objects.create(id=r['id'], service_id=r['service_id'], name=r['name'], slug=r['slug'], description=x.get('description') or '', projects=num(x.get('project')))
            if x: pic(s, 'image', x['service_image'], 'uploads', 'older'); step(s, x)
        for n, r in enumerate(d['sliders'], 1):
            name = r['slider_image'] if not r['slider_image'].endswith('.shtml') else 'Design Consultancy.jpg'
            s = m.Slider(id=r['id'], title=r['slider_title'], order=n, active=r['active_status'] == '1'); pic(s, 'image', name, 'slider', 'older_slider')
        for r in d['cline_infos']:
            if r['delete_status'] != '1': continue
            name = r['image'] if not r['image'].endswith('.phar') else '2020-11-02-5f9fbbb8d4a18.jpg'
            c = m.Client(id=r['id'], name=r['name'], link=r['link'] if (r['link'] or '').startswith('http') else ''); pic(c, 'image', name, 'uploads/client', 'older/client')
        for r in d['reviews']: m.Counter.objects.create(id=r['id'], name=r['name'], number=num(r['number']) or 0, active=r['delete_status'] == '1')
        for r in d['project_categories']:
            if r['delete_status'] == '1': m.ProjectCategory.objects.create(id=r['id'], name=r['name'])
        cats = set(m.ProjectCategory.objects.values_list('id', flat=True))
        st = {'1': 'ongoing', '2': 'complete', '3': 'soon'}
        for r in d['project_details']:
            if r['delete_status'] != '1': continue
            c = num(r['project_catgid'])
            p = m.Project.objects.create(id=r['id'], title=r['title'], slug=r['slug'], category_id=c if c in cats else None, status=st.get(r['project_typeid'], 'complete'),
                                         client_name=r['client_name'] or '', location=r['location'] or '', year=r['year'] or '', project_leader=r['project_leader'] or '', description=r['description'] or '')
            pic(p, 'cover_image', r['cover_image'], 'uploads/project', 'older/project')
            for x in d['project_images']:
                if x['project_id'] == r['id']: pic(m.ProjectImage(project=p), 'image', x['image'], 'uploads/project', 'older/project')
        for n, f in enumerate(['Sheikh  Zillur Rahman', 'Ashfiqur Rahman', 'Architect Mahboob Hassan', 'Md. Rashedul Anwar', 'Mir Mohammad Ahsan Uddin', 'Mozaffar Hossain'], 1):
            pic(m.TeamMember(name=' '.join(f.split()), order=n), 'image', f'portfolio/{f}.jpg', 'uploads', 'older')
        for k in ('Category', 'Tag', 'Post', 'HomeService', 'Service', 'SubService', 'Slider', 'Client', 'Counter', 'ProjectCategory', 'Project', 'ProjectImage', 'TeamMember'):
            self.stdout.write(f'{k}: {getattr(m, k).objects.count()}')
        self.stdout.write('Pictures that no longer exist anywhere:\n  ' + '\n  '.join(lost))
