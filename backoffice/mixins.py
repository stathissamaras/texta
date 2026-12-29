from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin


class BackofficeAccessMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Κάθε σελίδα του backoffice: σύνδεση + δικαίωμα πρόσβασης.
    Χωρίς σύνδεση -> σελίδα σύνδεσης. Συνδεδεμένος χωρίς δικαίωμα -> 403."""

    permission_required = "backoffice.access_backoffice"