"""Μικραίνει τις πολύ βαριές φωτογραφίες των κατηγοριών.

    python manage.py shrink_category_photos

Τρέχει μία φορά τοπικά και μία στον server. Αν ξανατρέξει, προσπερνάει όσες
είναι ήδη ελαφριές. Τα παλιά αρχεία μένουν στον φάκελο media.
"""

from django.core.management.base import BaseCommand

from backoffice.services import save_image
from backoffice.views.categories import PHOTOS, photo_size
from textapp.models import Category

LIMIT = 1_000_000   # bytes - μόνο όσες ξεπερνούν το 1 MB


class Command(BaseCommand):
    help = "Μικραίνει τις φωτογραφίες κατηγοριών που ξεπερνούν το 1 MB."

    def handle(self, *args, **options):
        done = 0
        for category in Category.objects.all():
            for field, _label in PHOTOS.values():
                image = getattr(category, field)
                if not image or not image.storage.exists(image.name) or image.size < LIMIT:
                    continue
                before, size = image.size, photo_size(image)
                with image.storage.open(image.name) as file:
                    save_image(image, file, size, "center", category.slug)
                category.save(update_fields=[field, "updated_at"])
                done += 1
                self.stdout.write(
                    f"{category.slug} {field}: {before / 1e6:.1f} MB -> {image.size / 1e6:.1f} MB"
                )
        self.stdout.write(self.style.SUCCESS(f"Μίκρυναν {done} φωτογραφίες"))