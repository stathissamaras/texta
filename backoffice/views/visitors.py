from datetime import timedelta

from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.translation import gettext_lazy
from django.views.generic import DeleteView, DetailView, TemplateView, View
from django_filters.views import FilterView

from textapp.models import Category, ContactMessage, ItemView, Subscriber

from ..exports import CsvExportMixin
from ..filters import ContactMessageFilter, SubscriberFilter
from ..mixins import BackofficeAccessMixin


class MessageListView(BackofficeAccessMixin, CsvExportMixin, FilterView):
    permission_required = ("backoffice.access_backoffice", "textapp.view_contactmessage")
    queryset = ContactMessage.objects.all()
    filterset_class = ContactMessageFilter
    template_name = "backoffice/visitors/message_list.html"
    context_object_name = "contact_messages"
    paginate_by = 20
    extra_context = {"menu": "messages"}
    export_filename = "minymata"
    export_fields = (
        (gettext_lazy("Ημερομηνία"), "created_at"),
        (gettext_lazy("Επωνυμία"), "name"),
        (gettext_lazy("Email"), "email"),
        (gettext_lazy("Τηλέφωνο"), "phone"),
        (gettext_lazy("Θέμα"), "subject"),
        (gettext_lazy("Μήνυμα"), "message"),
        (gettext_lazy("Χώρα"), "country"),
    )


class MessageDetailView(BackofficeAccessMixin, DetailView):
    permission_required = ("backoffice.access_backoffice", "textapp.view_contactmessage")
    model = ContactMessage
    template_name = "backoffice/visitors/message_detail.html"
    context_object_name = "contact"
    extra_context = {"menu": "messages"}


class MessageHandledView(BackofficeAccessMixin, View):
    """Νέο <-> Ολοκληρωμένο - μόνο με POST."""

    permission_required = ("backoffice.access_backoffice", "textapp.change_contactmessage")
    http_method_names = ["post"]

    def post(self, request, pk):
        contact = get_object_or_404(ContactMessage, pk=pk)
        contact.is_handled = not contact.is_handled
        contact.save(update_fields=["is_handled"])
        return redirect("backoffice:message_detail", pk=pk)


class MessageDeleteView(BackofficeAccessMixin, DeleteView):
    permission_required = ("backoffice.access_backoffice", "textapp.delete_contactmessage")
    model = ContactMessage
    template_name = "backoffice/confirm_delete.html"
    success_url = reverse_lazy("backoffice:message_list")
    extra_context = {"menu": "messages", "cannot_hide": True}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse("backoffice:message_detail", args=[self.object.pk])
        return context


class SubscriberListView(BackofficeAccessMixin, CsvExportMixin, FilterView):
    permission_required = ("backoffice.access_backoffice", "textapp.view_subscriber")
    queryset = Subscriber.objects.all()
    filterset_class = SubscriberFilter
    template_name = "backoffice/visitors/subscriber_list.html"
    context_object_name = "subscribers"
    paginate_by = 30
    extra_context = {"menu": "newsletter"}
    export_filename = "newsletter"
    export_fields = (
        (gettext_lazy("Email"), "email"),
        (gettext_lazy("Γλώσσα"), "language"),
        (gettext_lazy("Εγγραφή"), "created_at"),
        (gettext_lazy("Επιβεβαίωση"), "confirmed_at"),
        (gettext_lazy("Διαγραφή"), "unsubscribed_at"),
    )


class SubscriberDeleteView(BackofficeAccessMixin, DeleteView):
    permission_required = ("backoffice.access_backoffice", "textapp.delete_subscriber")
    model = Subscriber
    template_name = "backoffice/confirm_delete.html"
    success_url = reverse_lazy("backoffice:subscriber_list")
    extra_context = {
        "menu": "newsletter", "cannot_hide": True, "cancel_url": success_url,
    }


class StatsView(BackofficeAccessMixin, TemplateView):
    """Προβολές ειδών, επισκέπτες και επικοινωνία για μια περίοδο."""

    permission_required = ("backoffice.access_backoffice", "textapp.view_itemview")
    template_name = "backoffice/visitors/stats.html"
    extra_context = {"menu": "stats"}
    periods = (7, 30, 90, 365)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requested = self.request.GET.get("days", "")
        days = int(requested) if requested in map(str, self.periods) else 30
        since = timezone.now() - timedelta(days=days)
        views = ItemView.objects.filter(
            kind=ItemView.Kind.CATEGORY, created_at__gte=since
        ).order_by()

        names = {c.slug: c.name for c in Category.objects.all()}
        by_category = [
            {"name": names.get(row["item"], row["item"]), "total": row["total"]}
            for row in views.values("item").annotate(total=Count("pk")).order_by("-total")
        ]
        context.update({
            "periods": self.periods,
            "days": days,
            "total_views": sum(row["total"] for row in by_category),
            "visitors": views.values("ip_address").distinct().count(),
            "new_messages": ContactMessage.objects.filter(created_at__gte=since).count(),
            "new_subscribers": Subscriber.objects.filter(confirmed_at__gte=since).count(),
            "by_category": by_category,
            "by_language": views.values("language").annotate(total=Count("pk")).order_by("-total"),
        })
        return context