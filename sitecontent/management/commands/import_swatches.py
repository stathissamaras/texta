"""Περνάει στη βάση τα 49 δείγματα που ήταν γραμμένα στο home.html.

Τρέχει μία φορά τοπικά και μία στον server. Αν ξανατρέξει, προσπερνάει όσα
υπάρχουν ήδη, άρα δεν αλλάζει ό,τι έχει ανεβάσει ο πελάτης.
"""

from pathlib import Path

from django.contrib.staticfiles import finders
from django.core.management.base import BaseCommand, CommandError

from sitecontent.models import Swatch

C = Swatch.Collection

# Με τη σειρά που εμφανίζονται στην αρχική. Ο κωδικός είναι και το όνομα αρχείου.
JACQUARD = {
    C.SPRING: "6-751 016 021 025 D017 D020 D026 K642 064 073 076 086",
    C.SUMMER: "003 015 018 022 028 030 044 004 008 034 035 051",
    C.AUTUMN: "002 014 019 023 027 029 041 017 020 040 048 410-5",
    C.WINTER: "039 071 078 087 K622 K627",
}
SUEDE = "170 167 169 172 173 168 171"


def swatch_rows():
    """Συλλογή, κωδικός, σειρά και αρχείο για κάθε δείγμα."""
    for collection, codes in JACQUARD.items():
        for order, code in enumerate(codes.split(), start=1):
            yield collection, code, order, f"images/fabric/fabric/{code}.png"
    for order, number in enumerate(SUEDE.split(), start=1):
        yield C.SUEDE, f"SK {number}", order, f"images/brand/SK_{number}.webp"


class Command(BaseCommand):
    help = "Περνάει τα δείγματα υφασμάτων της αρχικής στη βάση."

    def handle(self, *args, **options):
        rows = list(swatch_rows())

        # Έλεγχος πριν από οποιαδήποτε εγγραφή: ή όλα τα αρχεία ή κανένα
        paths = {static: finders.find(static) for *_, static in rows}
        missing = [static for static, path in paths.items() if not path]
        if missing:
            raise CommandError("Λείπουν αρχεία: " + ", ".join(missing))

        created = skipped = before = after = 0
        for collection, code, order, static in rows:
            if Swatch.objects.filter(collection=collection, code=code).exists():
                skipped += 1
                continue
            swatch = Swatch(collection=collection, code=code, order=order)
            path = Path(paths[static])
            with path.open("rb") as file:
                # Οι τωρινές είναι λίγο μικρότερες από το όριο - τις δεχόμαστε
                swatch.set_image(file, strict=False)
            created += 1
            before += path.stat().st_size
            after += swatch.image.size

        self.stdout.write(self.style.SUCCESS(
            f"Νέα δείγματα: {created}, υπήρχαν ήδη: {skipped}"
        ))
        if created:
            self.stdout.write(f"Μέγεθος: {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")