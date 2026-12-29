from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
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

        context["stats"] = {
            "messages": ContactMessage.objects.filter(created_at__gte=since).count(),
            "subscribers": Subscriber.objects.filter(
                confirmed_at__isnull=False, unsubscribed_at__isnull=True
            ).count(),
            "products": Product.objects.filter(is_active=True).count(),
            "views": views.count(),
        }
        context["latest_messages"] = ContactMessage.objects.all()[:10]

        # Το ItemView κρατά το slug - το όνομα έρχεται από την κατηγορία
        categories = Category.objects.in_bulk(field_name="slug")
        top = views.values("item").annotate(total=Count("id")).order_by("-total")[:6]
        context["top_categories"] = [
            {"name": getattr(categories.get(row["item"]), "name", row["item"]),
                "total": row["total"]}
            for row in top
        ]
        return context