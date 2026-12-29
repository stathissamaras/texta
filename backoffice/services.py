from uuid import uuid4

from django.core.files.base import ContentFile
from django.db import transaction

from sitecontent.images import process_image


def save_image(field_file, file, size, focus, prefix):
    """Επεξεργασία και αποθήκευση σε πεδίο εικόνας του textapp (χωρίς save στη βάση).
    Το όνομα είναι μοναδικό, γιατί το OverwriteStorage σβήνει αρχείο με ίδιο όνομα."""
    processed = process_image(file, *size, focus)
    field_file.save(f"{prefix}-{uuid4().hex[:8]}.webp", ContentFile(processed.large), save=False)


def move_item(queryset, item, step):
    """Μετακίνηση κατά μία θέση: -1 προς την αρχή, 1 προς το τέλος."""
    with transaction.atomic():
        items = list(queryset.select_for_update())
        index = items.index(item)
        target = index + step
        if not 0 <= target < len(items):
            return
        items[index], items[target] = items[target], items[index]
        for order, obj in enumerate(items, start=1):
            obj.order = order
        queryset.model.objects.bulk_update(items, ["order"])