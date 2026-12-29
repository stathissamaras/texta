from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from sitecontent.models import Swatch

MAX_UPLOAD_MB = 25


def validate_upload_size(file):
    if file.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError(
            _("Το αρχείο είναι πολύ μεγάλο. Επιτρέπονται έως %(max)s MB."),
            params={"max": MAX_UPLOAD_MB},
        )


class ImageUploadForm(forms.Form):
    """Ανέβασμα φωτογραφίας. Τις διαστάσεις τις ελέγχει το sitecontent/images.py."""

    image = forms.ImageField(
        label=_("Νέα φωτογραφία"),
        validators=[validate_upload_size],
        widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        help_text=_("JPG, PNG ή WebP. Η περικοπή και η σμίκρυνση γίνονται αυτόματα."),
    )
    focus = forms.ChoiceField(
        label=_("Μέρος που φαίνεται"),
        # Με αυτή τη σειρά στα κουμπιά - το image-preview.js κρύβει όσα δεν έχουν νόημα
        choices=[
            ("top", _("Πάνω")),
            ("left", _("Αριστερά")),
            ("center", _("Κέντρο")),
            ("right", _("Δεξιά")),
            ("bottom", _("Κάτω")),
        ],
        initial="center",
        widget=forms.RadioSelect,
    )


class SwatchForm(forms.ModelForm, ImageUploadForm):
    """Στοιχεία δείγματος μαζί με το ανέβασμα της φωτογραφίας του."""

    class Meta:
        model = Swatch
        fields = ("code", "collection", "is_active")
        labels = {"is_active": _("Εμφάνιση στην ιστοσελίδα")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Σε υπάρχον δείγμα η φωτογραφία αλλάζει μόνο αν επιλεγεί νέα
        self.fields["image"].required = self.instance.pk is None

        # Suede και Jacquard έχουν άλλες διαστάσεις - δεν ανακατεύονται
        suede = Swatch.Collection.SUEDE
        is_suede = self.instance.collection == suede
        self.fields["collection"].choices = [
            (value, label) for value, label in Swatch.Collection.choices
            if (value == suede) == is_suede
        ]