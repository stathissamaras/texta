from allauth.account.adapter import DefaultAccountAdapter
from django.urls import reverse


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request):
        """Δεν υπάρχει εγγραφή: τους χρήστες τους φτιάχνει μόνο ο superuser."""
        return False

    def get_login_redirect_url(self, request):
        if request.user.has_perm("backoffice.access_backoffice"):
            return reverse("backoffice:dashboard")
        return super().get_login_redirect_url(request)