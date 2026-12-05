from pathlib import Path

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.db import transaction

from greek.models import CityDetail as GreekCity
from web.models import CityDetail, Feeddback, Image

ASSETS = Path(__file__).resolve().parents[2] / "demo_assets"

GALLERY = (
    "Vineyard at harvest", "Golden-hour wine", "Bottle and glass",
    "Red wine in the cellar", "Wine and grapes", "Glasses and grapes",
    "Bottle in low light", "Wine glasses by the barrel",
)
CITIES = (
    ("Lisbon", "Λισαβόνα"), ("San Francisco", "Σαν Φρανσίσκο"),
    ("Berlin", "Βερολίνο"), ("London", "Λονδίνο"),
)
TESTIMONIALS = (
    ("4.jpg", "Avery", "Example", "I enjoyed browsing the gallery and selecting a wine."),
    ("45.jpg", "Robin", "Example", "The order form was easy to use."),
    ("67_1.jpg", "Jamie", "Example", "I liked being able to switch languages."),
)


def seed_file(source, destination):
    if default_storage.exists(destination):
        return destination
    return default_storage.save(destination, ContentFile((ASSETS / source).read_bytes()))


class Command(BaseCommand):
    help = "Add fictional portfolio content. Creates no users, orders, or passwords."

    @transaction.atomic
    def handle(self, *args, **options):
        for number, title in enumerate(GALLERY, 1):
            path = seed_file(f"images/{number}.jpg", f"images/sample-{number}.jpg")
            Image.objects.get_or_create(image=path, defaults={"title": title})

        for number, (english, greek) in enumerate(CITIES, 1):
            path = seed_file(f"cities/{number}.jpg", f"cities/sample-{number}.jpg")
            for model, name in ((CityDetail, english), (GreekCity, greek)):
                model.objects.get_or_create(city_name=name, defaults={
                    "city_photo": path,
                    "person_clients": "Portfolio sample",
                    "top_chefs": "DioniWines",
                    "twitter": "",
                })

        for number, (source, first, last, words) in enumerate(TESTIMONIALS, 1):
            path = seed_file(f"portraits/{source}", f"customer/sample-testimonial-{number}.jpg")
            Feeddback.objects.get_or_create(customer_photo=path, defaults={
                "customer_first_name": first,
                "customer_second_name": last,
                "feedback_description": "Fictional sample testimonial",
                "feedback": f"Sample testimonial / Ενδεικτική κριτική. {words}",
                "show": True,
                "deleted": False,
            })

        self.stdout.write(self.style.SUCCESS("Synthetic demo content is ready."))
