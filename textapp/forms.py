import json
import logging
from urllib import error as urlerror, parse as urlparse, request as urlrequest

from django import forms
from django.conf import settings
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)

TURNSTILE_VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


class TurnstileMixin:
    """Επαληθεύει το token του Cloudflare Turnstile στον server.

    Το widget προσθέτει μόνο του στη φόρμα κρυφό πεδίο cf-turnstile-response.
    Αν δεν υπάρχει μυστικό κλειδί στο .env, ο έλεγχος παρακάμπτεται, ώστε να
    δουλεύει η τοπική ανάπτυξη χωρίς ρύθμιση.
    """

    def clean(self):
        cleaned_data = super().clean()
        secret = getattr(settings, "TURNSTILE_SECRET", "")
        if not secret:
            return cleaned_data

        token = self.data.get("cf-turnstile-response", "")
        if not self._turnstile_ok(secret, token):
            raise forms.ValidationError(
                _("Η επαλήθευση ασφαλείας δεν ολοκληρώθηκε. "
                    "Ανανεώστε τη σελίδα και δοκιμάστε ξανά.")
            )
        return cleaned_data

    @staticmethod
    def _turnstile_ok(secret, token):
        """True αν το Cloudflare δεχτεί το token. Τα token είναι μιας χρήσης."""
        if not token or len(token) > 2048:
            return False

        payload = urlparse.urlencode({"secret": secret, "response": token}).encode()
        try:
            with urlrequest.urlopen(TURNSTILE_VERIFY_URL, payload, timeout=10) as answer:
                return json.load(answer).get("success") is True
        except (urlerror.URLError, OSError, ValueError):
            # Αν το Cloudflare δεν απαντήσει, δεν μπλοκάρουμε τον επισκέπτη
            logger.exception("Αποτυχία επικοινωνίας με το Cloudflare Turnstile")
            return True


class ContactForm(TurnstileMixin, forms.Form):
    """Η φόρμα επικοινωνίας της αρχικής."""

    name = forms.CharField(
        max_length=120, label=_("Επωνυμία"),
        widget=forms.TextInput(attrs={"placeholder": _("Επωνυμία")}),
        error_messages={"required": _("Συμπληρώστε την επωνυμία σας.")},
    )
    phone = forms.CharField(
        max_length=40, required=False, label=_("Τηλέφωνο"),
        widget=forms.TextInput(attrs={"type": "tel", "placeholder": _("Τηλέφωνο")}),
    )
    email = forms.EmailField(
        label=_("Email"),
        widget=forms.EmailInput(attrs={"placeholder": _("Το email σας")}),
        error_messages={
            "required": _("Συμπληρώστε το email σας."),
            "invalid": _("Το email δεν φαίνεται σωστό."),
        },
    )
    subject = forms.CharField(
        max_length=150, required=False, label=_("Θέμα"),
        widget=forms.TextInput(attrs={"placeholder": _("Θέμα")}),
    )
    message = forms.CharField(
        max_length=4000, label=_("Μήνυμα"),
        widget=forms.Textarea(attrs={"placeholder": _("Το μήνυμά σας")}),
        error_messages={"required": _("Γράψτε μας το μήνυμά σας.")},
    )

    # Παγίδα για τα ρομπότ: κρύβεται με CSS, όχι με type=hidden.
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError(_("Η υποβολή απορρίφθηκε."))
        return ""


class NewsletterForm(TurnstileMixin, forms.Form):
    """Εγγραφή στο newsletter. Μόνο email - ό,τι άλλο ζητήσεις μειώνει τις εγγραφές."""

    email = forms.EmailField(
        label=_("Email"),
        widget=forms.EmailInput(attrs={
            "placeholder": _("Email Here"),
            "autocomplete": "email",
        }),
        error_messages={
            "required": _("Συμπληρώστε το email σας."),
            "invalid": _("Το email δεν φαίνεται σωστό."),
        },
    )

    # Παγίδα για τα ρομπότ - κρύβεται με CSS, όχι με type=hidden.
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError(_("Η υποβολή απορρίφθηκε."))
        return ""