from django.db import models
from django.utils.translation import gettext_lazy as _


class BackofficeAccess(models.Model):
    """Δεν έχει πίνακα στη βάση - υπάρχει μόνο για να δηλώνει το δικαίωμα πρόσβασης."""

    class Meta:
        managed = False
        default_permissions = ()
        permissions = [("access_backoffice", _("Πρόσβαση στο backoffice"))]