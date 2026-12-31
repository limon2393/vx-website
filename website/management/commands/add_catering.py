"""Catering and hospitality: full page, first in the facility management list. Safe to run again; keeps edits made in the admin after the first run."""
from django.core.management.base import BaseCommand

from website import models as m

LINE = 'Corporate cafeterias that serve breakfast, lunch and afternoon snacks to over 1,600 people a day.'
TEXT = (
    '<p>VX runs corporate food services for large companies, from the kitchen to the serving counter. Our cafeterias are:</p>'
    '<ul><li>GP House cafeteria</li><li>Hameem Group cafeteria</li></ul>'
    '<p>Every day we serve over 1,600 people across three meals: breakfast, lunch and afternoon snacks.</p>'
    '<h3>On the menu</h3><ul><li>Corporate lunch menus</li><li>Traditional and homestyle Bangla meals</li><li>Continental and foreign cuisines</li><li>Popular fast food</li>'
    '<li>Salad station</li><li>Premium yogurt and sweets</li><li>Snacks and finger foods</li><li>Soft drinks, juices and hot beverages</li></ul>'
    '<h3>What you can count on</h3><ul><li>Chefs with corporate catering experience</li><li>Ingredients from established brands</li>'
    '<li>Kitchens and dining areas cleaned and inspected as part of the daily routine</li><li>The same quality and service every working day</li></ul>')


class Command(BaseCommand):
    def handle(self, **o):
        s = m.SubService.objects.filter(slug='food-and-catering').first()
        if not s:
            self.stdout.write('Already in place'); return
        s.name, s.slug, s.order = 'Catering and hospitality', 'catering-and-hospitality', 5
        s.summary = LINE
        s.description = TEXT; s.save(); self.stdout.write('Catering and hospitality is ready')
