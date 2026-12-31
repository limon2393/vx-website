"""Fills the 2027 design with cleaned-up content. Safe to run again: it updates the same items and never deletes any."""
import json
from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from website import models as m
from website.management.commands.add_catering import LINE as CATERING_LINE, TEXT as CATERING_TEXT

DONE = settings.PRIVATE / 'design-pictures.json'
IMG = Path(settings.BASE_DIR) / 'content' / 'images'

GROUPS = {
    'Design-Consultancy': ('Design consultancy', 'Our architects and engineers plan the space and every system inside it, then supervise the work on site.'),
    'Facility-Management': ('Facility management', 'We look after the building day to day: engineering, security, cleaning support, food and the people who keep it running.'),
    'Solution-&-Deployment': ('Solutions and deployment', 'We supply, install and commission the equipment, and stay responsible for it afterwards.'),
}
# old address: (name, summary, full text or None to keep the page off)
SERVICES = {
    'Design-Consultancy': [
        ('Architectural-Design', 'Architectural and exterior design', 'Building form, facades and site layout for offices, residences, hotels, showrooms and banks.',
         '<p>We design the outside of the building to suit how it will be used and where it stands. Our team works on corporate offices, residences, restaurants, hotels, showrooms and banks.</p><p>We manage the work from the first plan through design, installation and handover, so one team answers for the result.</p>'),
        ('Interior-Design', 'Interior design', 'Workplace, retail and hospitality interiors, from space planning to furniture and fit-out.',
         '<p>We plan the space around the people who use it. That covers corporate and residential interiors, restaurants, hotels, showrooms and banks.</p><p>Our work includes space planning, office furniture, finishes, lighting and fit-out. We manage everything from planning and design to installation.</p>'),
        ('Electrical-Design', 'Electrical design', 'Electrical engineering and commissioning for new and existing buildings of any size.',
         '<p>We provide electrical design engineering and commissioning for buildings of any size. Complex systems have to be engineered and tested properly before they are safe to use.</p><p>We support new buildings and upgrades to existing ones, and design systems that are safe for occupants, easy to maintain and cost-effective.</p>'),
        ('Plumbing-Design', 'Plumbing design', 'Water supply, drainage and fixtures for commercial facilities.',
         '<p>Our technicians design and commission plumbing systems for commercial facilities. We help whether you are building new or replacing old fixtures and pipework with more efficient ones.</p>'),
        ('Ventilation-Design', 'Ventilation design', 'Fresh air and exhaust systems sized for the way each space is used.', None),
        ('Surveillance-Design', 'Surveillance design', 'Camera, access and intrusion systems planned around your building and its risks.',
         '<p>We plan complete security systems: cameras, access control, metal detectors, baggage scanners, locks, fire detection and under-vehicle scanning.</p><p>The work covers design, supply and installation, from a few cameras to intrusion detection with touch-screen control of doors.</p>'),
        ('Building-Automation-Design', 'Building automation design', 'One system to watch and control lighting, air-conditioning, power and security.', None)],
    'Facility-Management': [
        ('Building-Management-System', 'Building management system', 'Central monitoring of the equipment that keeps the building running.', None),
        ('Electrical-Maintenance', 'Electrical maintenance', 'Planned checks and repairs for panels, wiring, lighting and backup power.', None),
        ('Mechanical-Maintenance', 'Mechanical maintenance', 'Heating, cooling, ventilation, pumps, lifts and escalators kept in working order.',
         '<p>We maintain air-conditioning, ventilation and related systems, along with other moving parts of the building such as lifts and escalators.</p><p>We help you set performance benchmarks, then manage the equipment to meet them, so the building stays safe, compliant and productive.</p>'),
        ('Building-Repair-24/7', 'Building repair, 24/7', 'A repair team you can call at any hour.', None),
        ('Property-Inspection', 'Property inspection', 'Regular condition checks, with clear reports on what needs attention.', None),
        ('Energy-Management', 'Energy management', 'Track energy use and find where it can be reduced.', None),
        ('Catering-And-Hospitality', 'Catering and hospitality', CATERING_LINE,
         CATERING_TEXT),
        ('Security-System', 'Security systems', 'Operation and upkeep of cameras, access control and detection equipment.',
         '<p>We look after the systems that protect people, goods and buildings: access control, metal detectors, baggage scanners, locks, cameras, fire detection and under-vehicle scanning.</p><p>These systems matter most where a guard cannot be everywhere, such as warehouses, distribution centres and sites spread across the country.</p>'),
        ('Administration-And-Support', 'Administration and support', 'Front office, logistics and support staff for your workplace.', None)],
    'Solution-&-Deployment': [
        ('Access-Control-System', 'Access control', 'Doors, turnstiles and time attendance, managed from one place.',
         '<p>Access control decides who can enter, where and when, and keeps a record of it. It prevents entry to restricted areas and gives management a clear picture of movement in the building.</p><h3>What you get</h3><ul><li>Permissions for each person, door and time</li><li>Event reports</li><li>Time attendance</li><li>Integration through a custom API when you need it</li></ul>'),
        ('CCTV-&-Access-Controll', 'CCTV and IP cameras', 'Camera networks for one office or for sites across the country.', None),
        ('Fire-Protection-&-Detection', 'Fire protection and detection', 'Alarm panels, smoke and heat detectors, and suppression.', None),
        ('Air-Condition-System', 'Air-conditioning systems', 'Supply and installation, including energy-saving VRF systems.', None),
        ('Power-Systems', 'Power systems', 'Generators, substations and distribution panels.', None),
        ('Light-&-Luminaries', 'Lights and luminaires', 'Lighting for offices, shops and outdoor areas.',
         '<p>We supply a wide range of lighting, from economical fixtures to custom-made ones, for commercial and residential projects.</p><p>We help you choose fittings that suit the space and the budget, then supply and install them.</p>'),
        ('Office-&-Kitchen-Equipment', 'Office, gym and kitchen equipment', 'Furniture, displays, copiers, fitness equipment and commercial kitchens.',
         '<p>We supply what an office needs to open its doors: furniture, telephone systems, stationery, photocopiers, shredders, projectors and displays.</p><p>We also supply commercial kitchen equipment and fitness equipment, including treadmills, exercise bikes and weights.</p>'),
        ('Parking-Management', 'Parking management', 'Barriers, sensors and guidance for car parks.', None),
        ('Construction-&-Civil-Works', 'Construction and civil works', 'Civil works that go with a fit-out or a new building.', None)],
}
PROJECTS = {
    'executive-lounge': ('Executive Lounge', 'executive-lounge.jpg', 'A lounge at GP House for Grameenphone’s high-value customers and business meetings.', '', '', 10,
        '<p>Grameenphone needed a room for its high-value customers and for business meetings. We designed and built this lounge at GP House with a wall mural, feature lighting and lounge seating.</p>'),
    'paxton-access-control': ('Nationwide access control', 'paxton.jpg', 'Around 230 door controllers and turnstiles for Grameenphone, connected on one system.', '230', 'door controllers live, approximately', 20,
        '<p>We put Grameenphone’s offices across Bangladesh on one access control system and added turnstiles at the entrance. Around 230 controllers are connected and live, with support available 24/7.</p><h3>Equipment</h3><ul><li>Paxton Net2 Plus door controllers</li><li>HID iCLASS RW400 card readers</li><li>Paxton Net2 software, with reports and real-time events</li><li>Tripod turnstiles</li></ul>'),
    'gp-1000-bts-cctv': ('CCTV for 1,000 BTS sites', 'bts-tower.jpg', 'Camera, recording and network equipment at Grameenphone tower sites across the country.', '1,000', 'tower sites with CCTV', 30,
        '<p>We installed CCTV at 1,000 Grameenphone base station sites across Bangladesh.</p><h3>Equipment</h3><ul><li>Hikvision DS-2CD1101-I dome cameras: 1 MP, infrared up to 30 m, weather-proof (IP67) and vandal-resistant (IK10)</li><li>Hikvision DS-7716/7732NI-K 4K network video recorders</li><li>D-Link DGS-1210 PoE network switches</li></ul>'),
    'gp-house-cafeteria': ('GP House Cafeteria', '', 'Breakfast, lunch and afternoon snacks for Grameenphone’s head office.', '1,600', 'people served each day', 40,
        '<p>Every day we serve over 1,600 people across three meals: breakfast, lunch and afternoon snacks.</p><h3>On the menu</h3><ul><li>Corporate lunch menus</li><li>Traditional and homestyle Bangla meals</li><li>Continental and foreign cuisines</li><li>Salad station</li><li>Yogurt and sweets</li><li>Snacks, fast food, juices and hot beverages</li></ul>'),
    'innovation-lab': ('Innovation Lab', 'innovation-lab.jpg', 'An open lab at GP House where employees turn ideas into reality.', '', '', 50,
        '<p>This open lab gives Grameenphone employees a place to develop ideas in IoT devices, mobile network optimisation and building management. We delivered the complete project.</p>'),
    'optical-shop': ('Optical shop', 'optical-shop.jpg', 'Shop interior for Ispahani Islamia Eye Institute and Hospital.', '', '', 60,
        '<p>We built the optical shop with polished plywood cabinets, tempered glass shelves and a decorative false ceiling, set against a red interior.</p>'),
    'boundary-wall': ('Boundary wall', 'boundary-wall.jpg', 'Designed and built for Ispahani Islamia Eye Institute and Hospital, Farmgate.', '', '', 70,
        '<p>We designed and built the hospital’s boundary wall, with display panels set between the brick sections.</p>'),
    'pharmacy': ('Hospital pharmacy', '', 'Shelving, counter and ceiling for Ispahani Islamia Eye Institute and Hospital.', '', '', 80,
        '<p>The pharmacy has wooden display shelves, full-height and wall cabinets in laminated board with adjustable shelving, a decorative counter and an imported mineral board ceiling.</p>'),
}
CATS = {'executive-lounge': 'Interiors', 'innovation-lab': 'Interiors', 'optical-shop': 'Interiors', 'pharmacy': 'Interiors', 'boundary-wall': 'Construction',
        'paxton-access-control': 'Security', 'gp-1000-bts-cctv': 'Security', 'gp-house-cafeteria': 'Food and catering'}
P = [  # slug, name, group, 3D, summary, description, features, uses, service, projects
    ('ip-cameras', 'IP cameras and recorders', 'Security', 'camera', 'See your sites live, and look back when you need to.',
     'We design the camera layout, install the network and recorders, and keep them working. We have done this at 1,000 tower sites across Bangladesh.',
     'Dome and bullet cameras for indoor and outdoor use\nInfrared night vision\nNetwork recorders with playback and search\nViewing from a phone or a control room', 'Offices and lobbies\nTelecom and remote sites\nWarehouses\nShops and showrooms', 'CCTV-&-Access-Controll', ['gp-1000-bts-cctv']),
    ('access-control', 'Card readers and door controllers', 'Security', 'reader', 'Decide who can open each door, and when.',
     'Staff use a card at the door, and you manage every door from one screen. The system records each entry, so attendance and event reports come from the same data.',
     'Permissions by person, door and time\nReal-time events and reports\nTime attendance\nLinks with fire alarm and CCTV', 'Office floors\nServer rooms\nStores and restricted areas\nMulti-site companies', 'Access-Control-System', ['paxton-access-control']),
    ('turnstiles', 'Turnstiles', 'Security', 'turnstile', 'One person at a time, at the main entrance.',
     'A tripod turnstile lets one person through for each valid card. It works with the same access control system as your doors.',
     'Stainless steel body\nOpens with the staff access card\nConnects to door access control\nEntry records for each person', 'Office lobbies\nFactories\nCanteens', 'Access-Control-System', ['paxton-access-control']),
    ('fire-detection', 'Fire alarm and detection', 'Security', 'fire', 'Early warning on every floor, reported to one panel.',
     'Detectors on each floor report to a central panel, so your team knows where the alarm is. We design, install and maintain the system.',
     'Control panel for the whole building\nSmoke and heat detectors\nCall points and sounders\nCan release access-controlled doors in an alarm', 'Offices\nFactories\nHospitals\nHotels and shops', 'Fire-Protection-&-Detection', []),
    ('metal-detectors', 'Walk-through metal detectors', 'Security', 'detector', 'Quick screening at the entrance.',
     'People walk through and the detector signals when it finds metal. We help you place it so that queues keep moving.',
     'Light and sound alert\nAdjustable sensitivity\nVisitor counting on many models', 'Office and factory gates\nHotels\nEvents', 'Security-System', []),
    ('baggage-scanners', 'Baggage scanners', 'Security', 'scanner', 'Check bags and parcels without opening them.',
     'Bags pass through on a conveyor while an operator checks the X-ray image on screen. We supply, install and maintain the machine.',
     'X-ray image on a colour screen\nConveyor for bags and parcels\nTunnel sizes for handbags to cartons', 'Head offices\nLogistics and warehouses\nHotels', 'Security-System', []),
    ('lighting', 'LED lighting', 'Building and workplace', 'light', 'The right light for each space and budget.',
     'We help you choose the fittings, then supply and install them. The range runs from economical fixtures to custom-made ones.',
     'Downlights, panels and linear lights\nStreet and flood lights\nCustom decorative fixtures', 'Offices\nShops and showrooms\nCar parks and streets', 'Light-&-Luminaries', ['executive-lounge', 'innovation-lab']),
    ('vrf-air-conditioning', 'VRF air-conditioning', 'Building and workplace', 'vrf', 'Cool each zone separately from one outdoor system.',
     'Variable refrigerant flow (VRF) sends only as much refrigerant as each zone needs. That avoids cooling empty rooms, which saves energy.',
     'Separate control for each zone\nNo large ducts\nAdjusts its output to demand', 'Offices with several floors\nHotels\nHospitals', 'Air-Condition-System', []),
    ('generators', 'Generators and backup power', 'Building and workplace', 'generator', 'Keep the building running when the grid does not.',
     'We size the generator to your load, connect it to your distribution panels and maintain it.',
     'Diesel generators\nAutomatic changeover panels\nSubstation and distribution equipment\nPlanned maintenance', 'Office buildings\nFactories\nHospitals', 'Power-Systems', []),
    ('kitchen-equipment', 'Commercial kitchen equipment', 'Building and workplace', 'kitchen', 'Equip a staff kitchen that can serve hundreds.',
     'We plan the kitchen layout, then supply and install the equipment. We run cafeterias ourselves, so we know what a busy kitchen needs.',
     'Cooking ranges and ovens\nExhaust hoods\nRefrigeration\nStainless steel tables and sinks', 'Office cafeterias\nFactory canteens\nRestaurants and hotels', 'Office-&-Kitchen-Equipment', ['gp-house-cafeteria']),
]
TEAM = [('Sheikh Zillur Rahman', 'Chairman', 'MBA from IBA, University of Dhaka, and BSc in EEE from KUET. He leads the company’s facility management and engineering work.'),
        ('Ashfiqur Rahman', 'Managing Director', 'Mechanical engineer from BUET, with a background in electro-mechanical design consultancy and project management.'),
        ('Mozaffar Hossain', 'Director', 'MBA from NSU and BSc in EEE from KUET. He leads system development, project implementation and maintenance.'),
        ('Mahboob Hassan', 'Director', 'Architect from Khulna University. He leads space design, interiors and building design.'),
        ('Mir Mohammad Ahsan Uddin', 'Director', 'Mechanical engineer from BUET, focused on engineering design, supervision and project management.'),
        ('Md. Rashedul Anwar', 'Director', 'Master’s in Finance and Banking from the University of Dhaka. He leads finance, procurement and supply chain.')]
PICS = {'catering-and-hospitality': 'kitchen.jpg', 'mechanical-maintenance': 'plant-room.jpg', 'access-control': 'card-access.jpg'}
CLIENTS = {'Grameen Phone': 'Grameenphone', 'B & T group': 'B&T Group', 'Canadian University': 'Canadian University of Bangladesh'}


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, **o):
        for slug, (name, text) in GROUPS.items():
            g = m.Service.objects.filter(slug__in=[slug, slugify(name)]).get(); g.name, g.summary, g.slug = name, text, slugify(name); g.save()
            for n, (s, title, line, full) in enumerate(SERVICES[slug], 1):
                new = slugify(title)
                x = m.SubService.objects.filter(slug__in=[s, new]).first() or m.SubService()
                x.slug = new
                x.service, x.name, x.summary, x.description, x.order, x.active = g, title, line, full or '', n * 10, True
                x.save()
                if new in PICS: self.picture(x, 'image', PICS[new])
        known = {slugify(s[1]) for v in SERVICES.values() for s in v}
        for x in m.SubService.objects.exclude(slug__in=known): self.stdout.write(f'Left as it is: service "{x.name}" ({x.slug})')
        names = {s[0]: slugify(s[1]) for v in SERVICES.values() for s in v}
        cats = {c: m.ProjectCategory.objects.get_or_create(name=c)[0] for c in set(CATS.values())}
        for slug, (title, pic, line, fig, lab, order, full) in PROJECTS.items():
            p = m.Project.objects.get(slug=slug)
            p.title, p.summary, p.figure, p.figure_label, p.order, p.description, p.category = title, line, fig, lab, order, full, cats[CATS[slug]]
            p.location = {'GP House, Bashundhara, Dhaka': 'GP House, Bashundhara, Dhaka', 'Bashundhara R/A, GPHouse': 'GP House, Bashundhara, Dhaka', 'All around Bangladesh': 'Across Bangladesh', 'Farmgate': 'Farmgate, Dhaka'}.get(p.location, p.location)
            p.save()
            if pic: self.picture(p, 'cover_image', pic)
        m.ProjectCategory.objects.exclude(name__in=set(CATS.values())).update(active=False)
        for n, (slug, name, group, model, line, full, feats, uses, svc, projs) in enumerate(P, 1):
            x, _ = m.Product.objects.update_or_create(slug=slug, defaults=dict(name=name, group=group, model_3d=model, summary=line, description=f'<p>{full}</p>',
                                                      features=feats, uses=uses, order=n * 10, service=m.SubService.objects.filter(slug=names[svc]).first()))
            x.projects.set(m.Project.objects.filter(slug__in=projs))
        for n, (name, role, text) in enumerate(TEAM, 1):
            x = m.TeamMember.objects.filter(name__in=[name, 'Architect ' + name]).first()
            if x: x.name, x.designation, x.details, x.order, x.published = name, role, text, n, True; x.save()
        for old, new in CLIENTS.items(): m.Client.objects.filter(name=old).update(name=new)
        self.stdout.write(f'Services {m.SubService.objects.filter(active=True).count()}, products {m.Product.objects.count()}, projects {m.Project.objects.filter(active=True).count()}, team {m.TeamMember.objects.filter(published=True).count()}')

    def picture(self, obj, field, name):
        done = json.loads(DONE.read_text()) if DONE.exists() else []
        if obj.slug in done: return                      # a picture changed later in the admin panel is kept
        with (IMG / name).open('rb') as h:
            setattr(obj, field, File(h, name=name)); obj.save()
        DONE.write_text(json.dumps(done + [obj.slug]))
