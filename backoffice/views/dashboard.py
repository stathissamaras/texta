from datetime import timedelta

from django.db.models import Count
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.generic import TemplateView

from textapp.models import Category, ContactMessage, ItemView, Product, Subscriber

from ..mixins import BackofficeAccessMixin

PERIOD = timedelta(days=30)


class DashboardView(BackofficeAccessMixin, TemplateView):
    """Πίνακας: βασικά νούμερα, τελευταία μηνύματα, δημοφιλή είδη."""

    template_name = "backoffice/dashboard.html"
    extra_context = {"menu": "dashboard"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        since = timezone.now() - PERIOD
        views = ItemView.objects.filter(kind=ItemView.Kind.CATEGORY, created_at__gte=since)

        context["cards"] = [
            {
                "label": _("Νέα μηνύματα"), "icon": "bi-inbox", "color": "primary",
                "value": ContactMessage.objects.filter(is_handled=False).count(),
                "url": reverse("backoffice:message_list") + "?status=new",
            },
            {
                "label": _("Προβολές ειδών, 30 ημέρες"), "icon": "bi-eye", "color": "info",
                "value": views.count(),
                "url": reverse("backoffice:stats"),
            },
            {
                "label": _("Συνδρομητές newsletter"), "icon": "bi-envelope-check",
                "color": "success",
                "value": Subscriber.objects.filter(
                    confirmed_at__isnull=False, unsubscribed_at__isnull=True
                ).count(),
                "url": reverse("backoffice:subscriber_list") + "?status=active",
            },
            {
                "label": _("Ενεργά προϊόντα"), "icon": "bi-box-seam", "color": "warning",
                "value": Product.objects.filter(is_active=True).count(),
                "url": reverse("backoffice:product_list"),
            },
        ]
        context["latest_messages"] = ContactMessage.objects.all()[:10]

        # Το ItemView κρατά το slug - το όνομα έρχεται από την κατηγορία
        names = {c.slug: c.name for c in Category.objects.all()}
        context["top_categories"] = [
            {"name": names.get(row["item"], row["item"]), "total": row["total"]}
            for row in views.values("item").annotate(total=Count("id")).order_by("-total")[:6]
        ]
        return context