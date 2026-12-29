from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.utils.translation import gettext_lazy as _

from sitecontent.models import Swatch
from textapp.models import Category, Product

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


class ProductForm(forms.ModelForm, ImageUploadForm):
    """Τα στοιχεία προϊόντος που εμφανίζονται στην ιστοσελίδα."""

    class Meta:
        model = Product
        fields = ("code", "category", "is_active")
        labels = {"category": _("Κατηγορία"), "is_active": _("Εμφάνιση στην ιστοσελίδα")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["image"].required = self.instance.pk is None


class CategoryForm(forms.ModelForm):
    """Κείμενα κατηγορίας, ελληνικά και αγγλικά δίπλα δίπλα.
    Το slug και το «Ενεργό» δεν αλλάζουν από εδώ: η σελίδα θα έβγαζε 404."""

    # Πεδίο, τίτλος, όριο χαρακτήρων, γραμμές
    TEXTS = (
        ("name", _("Όνομα"), 60, 1),
        ("subtitle", _("Τίτλος κύριου κειμένου"), 80, 1),
        ("intro", _("Κύριο κείμενο"), 900, 7),
        ("intro3", _("Χαρακτηριστικό 1"), 120, 2),
        ("intro4", _("Χαρακτηριστικό 2"), 120, 2),
        ("intro5", _("Χαρακτηριστικό 3"), 120, 2),
        ("intro6", _("Χαρακτηριστικό 4"), 120, 2),
        ("intro2", _("Δεύτερο κείμενο, κάτω από τις φωτογραφίες"), 900, 7),
        ("intro8", _("Όνομα στη λίστα ειδών"), 40, 1),
        ("meta_description", _("Περιγραφή για τη Google"), 160, 3),
    )

    class Meta:
        model = Category
        fields = [
            f"{name}_{lang}"
            for name in ("name", "subtitle", "intro", "intro2", "intro3", "intro4",
                         "intro5", "intro6", "intro8", "meta_description")
            for lang in ("el", "en")
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Το 4ο χαρακτηριστικό υπάρχει μόνο σε όσες σελίδες το δείχνουν
        if not self.instance.intro6_el:
            del self.fields["intro6_el"], self.fields["intro6_en"]

        for name, label, limit, rows in self.TEXTS:
            for lang, language in (("el", _("Ελληνικά")), ("en", _("Αγγλικά"))):
                field = self.fields.get(f"{name}_{lang}")
                if field is None:
                    continue
                # Ο browser στέλνει τις αλλαγές γραμμής ως \r\n - ίδια μορφή, για σωστή σύγκριση
                current = "\r\n".join(getattr(self.instance, f"{name}_{lang}").strip().splitlines())
                self.initial[f"{name}_{lang}"] = current
                # Όριο για να μη χαλάει η διάταξη - ποτέ μικρότερο από το σημερινό κείμενο
                limit_now = max(limit, len(current))
                field.label = language
                field.required = bool(current)
                field.help_text = _("Έως %(limit)s χαρακτήρες") % {"limit": limit_now}
                field.validators.append(MaxLengthValidator(limit_now))
                if rows > 1:
                    field.widget = forms.Textarea(attrs={"rows": rows})
                else:
                    field.widget = forms.TextInput()
                field.widget.attrs["maxlength"] = limit_now

    def pairs(self):
        """Για το template: τίτλος, ελληνικό πεδίο, αγγλικό πεδίο."""
        for name, label, _limit, _rows in self.TEXTS:
            if f"{name}_el" in self.fields:
                yield label, self[f"{name}_el"], self[f"{name}_en"]

    def clean(self):
        cleaned = super().clean()
        for name, *_rest in self.TEXTS:
            greek, english = f"{name}_el", f"{name}_en"
            if greek in self.changed_data and cleaned.get(greek) and not cleaned.get(english):
                if english not in self.errors:
                    self.add_error(english, _("Συμπληρώστε και το αγγλικό κείμενο."))
        return cleaned

    def untranslated(self):
        """Κείμενα που άλλαξαν στα ελληνικά αλλά όχι στα αγγλικά."""
        return [
            str(label) for name, label, *_rest in self.TEXTS
            if f"{name}_el" in self.changed_data and f"{name}_en" not in self.changed_data
        ]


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