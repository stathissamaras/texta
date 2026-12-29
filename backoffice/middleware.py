import re

from allauth.mfa.utils import is_mfa_enabled
from django.conf import settings
from django.shortcuts import redirect

_languages = "|".join(code for code, _name in settings.LANGUAGES)

# Σελίδες που δεν εμφανίζονται στη Google
NOINDEX_RE = re.compile(rf"^/(?:(?:{_languages})/)?(?:backoffice|accounts)/")


class StaffMFARequiredMiddleware:
    """
    Κανόνες για όποιον μπαίνει στο backoffice ή στο Django admin:
    1. Η σύνδεση λήγει με το κλείσιμο του browser.
    2. Χωρίς ενεργό authenticator ανοίγουν ΜΟΝΟ οι σελίδες λογαριασμού
        (ρύθμιση 2FA, αποσύνδεση) - όλα τα άλλα ανακατευθύνονται στη ρύθμιση.
    """

    ALLOWED_PREFIXES = ("/accounts/", "/i18n/")

    def __init__(self, get_response):
        self.get_response = get_response
        # Επιτρέπονται και με πρόθεμα γλώσσας (π.χ. /en/accounts/) και τα static
        lang_prefixes = [f"/{code}" for code, _name in settings.LANGUAGES]
        self.allowed = (
            self.ALLOWED_PREFIXES
            + tuple(lang + prefix for lang in lang_prefixes for prefix in self.ALLOWED_PREFIXES)
            + ("/" + settings.STATIC_URL.lstrip("/"),)
        )

    def __call__(self, request):
        user = request.user
        if user.is_authenticated and (
            user.is_staff or user.has_perm("backoffice.access_backoffice")
        ):
            if not request.session.get_expire_at_browser_close():
                request.session.set_expiry(0)
            if not is_mfa_enabled(user) and not request.path.startswith(self.allowed):
                return redirect("mfa_activate_totp")

        return self.get_response(request)


class NoIndexMiddleware:
    """Header X-Robots-Tag: noindex στο backoffice και στις σελίδες σύνδεσης."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if NOINDEX_RE.match(request.path):
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response