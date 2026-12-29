from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import transaction
from django.utils.text import Truncator
from django.utils.translation import gettext_lazy as _

from sitecontent.models import SiteText, Swatch
from sitecontent.texts import LANGUAGES, SECTIONS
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
        ] + ["badge"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Η δερματίνη δεν υπάρχει στο μενού, άρα δεν έχει ετικέτα
        if self.instance.slug == "pvc-leatherette":
            del self.fields["badge"]
        else:
            self.fields["badge"].choices = [("", _("Χωρίς ετικέτα")), *Category.Badge.choices]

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


class TextSectionForm(forms.Form):
    """Τα κείμενα μιας ενότητας του sitecontent/texts.py."""

    LANGUAGE_LABELS = {"el": _("Ελληνικά"), "en": _("Αγγλικά")}

    def __init__(self, *args, section, **kwargs):
        super().__init__(*args, **kwargs)
        self.section = section
        stored = SiteText.objects.in_bulk(
            [text.key for text in section.texts], field_name="key"
        )
        for text in section.texts:
            for lang in LANGUAGES:
                value = getattr(stored.get(text.key), f"text_{lang}", "") or text.original(lang)
                limit = max(text.limit(lang), len(value))
                help_text = _("Έως %(limit)s χαρακτήρες") % {"limit": limit}
                if text.coloured:
                    help_text = _("%(help)s. Όποια λέξη βάλετε σε *αστεράκια* φαίνεται με χρώμα.") % {"help": help_text}
                long = text.multiline or len(value) > 70
                widget = forms.Textarea(attrs={"rows": 4}) if long else forms.TextInput()
                self.fields[f"{text.key}_{lang}"] = forms.CharField(
                    label=self.LANGUAGE_LABELS[lang],
                    initial="\r\n".join(value.splitlines()),
                    max_length=limit,
                    widget=widget,
                    help_text=help_text,
                )

    def clean(self):
        """Όχι περισσότερες γραμμές από όσες είχε το αρχικό κείμενο."""
        cleaned = super().clean()
        for text in self.section.texts:
            if not text.multiline:
                continue
            for lang in LANGUAGES:
                name = f"{text.key}_{lang}"
                used = [line for line in cleaned.get(name, "").splitlines() if line.strip()]
                if len(used) > text.lines(lang):
                    self.add_error(name, _("Έως %(lines)s γραμμές.") % {"lines": text.lines(lang)})
        return cleaned

    def pairs(self):
        """Για το template: τίτλος, ελληνικό πεδίο, αγγλικό πεδίο."""
        for text in self.section.texts:
            yield self._title(text), self[f"{text.key}_el"], self[f"{text.key}_en"]

    @staticmethod
    def _title(text):
        return Truncator(text.original("el").replace("*", "")).chars(60)

    def _value(self, text, lang):
        """Μόνο τα κείμενα που είχαν <br> κρατούν αλλαγές γραμμής."""
        lines = self.cleaned_data[f"{text.key}_{lang}"].splitlines()
        lines = [" ".join(line.split()) for line in lines if line.strip()]
        return ("\n" if text.multiline else " ").join(lines)

    def save(self, user):
        """Αποθηκεύει μόνο όσα διαφέρουν από τα αρχικά κείμενα της ιστοσελίδας."""
        with transaction.atomic():
            for text in self.section.texts:
                values = {}
                for lang in LANGUAGES:
                    value = self._value(text, lang)
                    values[f"text_{lang}"] = "" if value == text.original(lang) else value
                if any(values.values()):
                    SiteText.objects.update_or_create(
                        key=text.key, defaults={**values, "updated_by": user}
                    )
                else:
                    SiteText.objects.filter(key=text.key).delete()

    def untranslated(self):
        """Κείμενα που άλλαξαν στα ελληνικά αλλά όχι στα αγγλικά."""
        return [
            self._title(text) for text in self.section.texts
            if f"{text.key}_el" in self.changed_data and f"{text.key}_en" not in self.changed_data
        ]


def collection_choices():
    """Οι συλλογές δειγμάτων, με τα ονόματα που έχουν οι καρτέλες εποχών στην ιστοσελίδα."""
    seasons = dict(zip(("spring", "summer", "autumn", "winter"), SECTIONS["home-seasons"].texts))
    stored = SiteText.objects.in_bulk([text.key for text in seasons.values()], field_name="key")
    choices = []
    for value, label in Swatch.Collection.choices:
        renamed = stored.get(seasons[value].key) if value in seasons else None
        if renamed and renamed.text_el:
            label = f"Jacquard - {renamed.text_el}"
        choices.append((value, label))
    return choices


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
            (value, label) for value, label in collection_choices()
            if (value == suede) == is_suede
        ]