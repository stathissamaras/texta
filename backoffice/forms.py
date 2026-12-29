from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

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