from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import models, transaction
from django.utils.translation import gettext_lazy as _

from .images import process_image
from .slots import SLOTS


def image_path(instance, filename):
    """Μοναδικό όνομα σε κάθε ανέβασμα: δεν σβήνει άλλη φωτογραφία
    και ο browser δεν δείχνει την παλιά από την cache."""
    return f"sitecontent/{instance.file_prefix}-{Path(filename).stem}-{uuid4().hex[:8]}.webp"


def _delete_after_commit(*files):
    """Σβήνει τα αρχεία μόνο αφού η αλλαγή γραφτεί οριστικά στη βάση."""
    for file in files:
        if file:
            transaction.on_commit(
                lambda storage=file.storage, name=file.name: storage.delete(name)
            )


class ManagedImage(models.Model):
    """Κοινή βάση: κάθε φωτογραφία έχει μεγάλη και μικρή έκδοση."""

    image = models.ImageField(_("Φωτογραφία"), upload_to=image_path, blank=True)
    image_small = models.ImageField(_("Φωτογραφία για κινητά"),
                                    upload_to=image_path, blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name=_("Χρήστης"),
                                    on_delete=models.SET_NULL, null=True, blank=True,
                                    editable=False, related_name="+")
    updated_at = models.DateTimeField(_("Τελευταία αλλαγή"), auto_now=True)

    class Meta:
        abstract = True

    @property
    def thumb(self):
        """Η μικρή έκδοση, ή η μεγάλη όταν δεν υπάρχει μικρή."""
        return self.image_small or self.image

    def _store(self, processed):
        self.image.save("large.webp", ContentFile(processed.large), save=False)
        if processed.small:
            self.image_small.save("small.webp", ContentFile(processed.small), save=False)
        else:
            self.image_small = ""


class SiteImage(ManagedImage):
    """Η φωτογραφία μιας σταθερής θέσης του site (slots.py).
    Αν δεν υπάρχει εγγραφή ή φωτογραφία, το site δείχνει την αρχική."""

    key = models.SlugField(_("Θέση"), max_length=60, unique=True)
    previous_image = models.ImageField(_("Προηγούμενη"), upload_to=image_path,
                                        blank=True, editable=False)
    previous_small = models.ImageField(_("Προηγούμενη για κινητά"),
                                        upload_to=image_path, blank=True, editable=False)

    class Meta:
        verbose_name = _("Φωτογραφία σελίδας")
        verbose_name_plural = _("Φωτογραφίες σελίδων")
        ordering = ["key"]

    def __str__(self):
        return self.key

    @property
    def slot(self):
        return SLOTS[self.key]

    @property
    def file_prefix(self):
        return self.key

    def replace(self, file, focus="center", user=None):
        """Νέα φωτογραφία. Η τωρινή γίνεται «προηγούμενη», η πιο παλιά σβήνεται."""
        # Πρώτα η επεξεργασία: αν απορριφθεί, δεν έχει αλλάξει τίποτα
        processed = process_image(file, self.slot.width, self.slot.height, focus)
        with transaction.atomic():
            _delete_after_commit(self.previous_image, self.previous_small)
            self.previous_image = self.image.name
            self.previous_small = self.image_small.name
            self._store(processed)
            self.updated_by = user
            self.save()

    def restore_previous(self, user=None):
        """Εναλλαγή τωρινής και προηγούμενης. Κενή προηγούμενη = αρχική του site."""
        self.image, self.previous_image = self.previous_image.name, self.image.name
        self.image_small, self.previous_small = (self.previous_small.name,
                                                    self.image_small.name)
        self.updated_by = user
        self.save()


class SiteText(models.Model):
    """Κείμενο σελίδας που άλλαξε από το backoffice (texts.py).
    Κενή γλώσσα = δείχνει το αρχικό κείμενο της ιστοσελίδας."""

    key = models.CharField(_("Κλειδί"), max_length=12, unique=True)
    text_el = models.TextField(_("Κείμενο (ΕΛ)"), blank=True)
    text_en = models.TextField(_("Κείμενο (ΕΝ)"), blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name=_("Χρήστης"),
                                    on_delete=models.SET_NULL, null=True, blank=True,
                                    editable=False, related_name="+")
    updated_at = models.DateTimeField(_("Τελευταία αλλαγή"), auto_now=True)

    class Meta:
        verbose_name = _("Κείμενο σελίδας")
        verbose_name_plural = _("Κείμενα σελίδων")
        ordering = ["key"]

    def __str__(self):
        return self.text_el[:60] or self.key


class Swatch(ManagedImage):
    """Ένα δείγμα υφάσματος στο δειγματολόγιο της αρχικής."""

    class Collection(models.TextChoices):
        SPRING = "spring", _("Jacquard - Άνοιξη")
        SUMMER = "summer", _("Jacquard - Καλοκαίρι")
        AUTUMN = "autumn", _("Jacquard - Φθινόπωρο")
        WINTER = "winter", _("Jacquard - Χειμώνας")
        SUEDE = "suede", _("Suede Collection")

    JACQUARD_SIZE = (800, 450)
    SUEDE_SIZE = (1580, 1580)

    collection = models.CharField(_("Συλλογή"), max_length=10, choices=Collection.choices)
    code = models.CharField(_("Κωδικός"), max_length=30)
    order = models.PositiveSmallIntegerField(_("Σειρά"), default=0)
    is_active = models.BooleanField(_("Ενεργό"), default=True)

    class Meta:
        verbose_name = _("Δείγμα υφάσματος")
        verbose_name_plural = _("Δείγματα υφασμάτων")
        ordering = ["collection", "order", "code"]
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "code"], name="unique_swatch_code",
                violation_error_message=_("Ο κωδικός υπάρχει ήδη σε αυτή τη συλλογή."),
            ),
        ]

    def __str__(self):
        return f"{self.get_collection_display()} {self.code}"

    @property
    def size(self):
        return self.SUEDE_SIZE if self.collection == self.Collection.SUEDE else self.JACQUARD_SIZE

    @property
    def file_prefix(self):
        return f"swatch-{self.collection}"

    def delete(self, *args, **kwargs):
        """Μαζί με το δείγμα φεύγουν και τα αρχεία του."""
        with transaction.atomic():
            _delete_after_commit(self.image, self.image_small)
            return super().delete(*args, **kwargs)

    def move(self, step):
        """Μετακίνηση μέσα στη συλλογή: -1 προς την αρχή, 1 προς το τέλος."""
        with transaction.atomic():
            swatches = list(
                Swatch.objects.select_for_update().filter(collection=self.collection)
            )
            index = swatches.index(self)
            target = index + step
            if not 0 <= target < len(swatches):
                return
            swatches[index], swatches[target] = swatches[target], swatches[index]
            for order, swatch in enumerate(swatches, start=1):
                swatch.order = order
            Swatch.objects.bulk_update(swatches, ["order"])

    def set_image(self, file, focus="center", user=None, strict=True):
        """Νέα φωτογραφία δείγματος. Η παλιά σβήνεται."""
        processed = process_image(file, *self.size, focus, strict)
        with transaction.atomic():
            _delete_after_commit(self.image, self.image_small)
            self._store(processed)
            self.updated_by = user
            self.save()