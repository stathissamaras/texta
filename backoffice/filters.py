import django_filters
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from textapp.models import ContactMessage, Subscriber


class ContactMessageFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(label=_("Αναζήτηση"), method="filter_q")
    status = django_filters.ChoiceFilter(
        label=_("Κατάσταση"), method="filter_status", empty_label=_("Όλα"),
        choices=[("new", _("Νέα")), ("done", _("Ολοκληρωμένα"))],
    )

    class Meta:
        model = ContactMessage
        fields = ()

    def filter_q(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value) | Q(email__icontains=value)
            | Q(phone__icontains=value) | Q(message__icontains=value)
        )

    def filter_status(self, queryset, name, value):
        return queryset.filter(is_handled=value == "done")


class SubscriberFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(label=_("Email"), field_name="email", lookup_expr="icontains")
    status = django_filters.ChoiceFilter(
        label=_("Κατάσταση"), method="filter_status", empty_label=_("Όλοι"),
        choices=[
            ("active", _("Ενεργοί")),
            ("pending", _("Χωρίς επιβεβαίωση")),
            ("unsubscribed", _("Διαγραμμένοι")),
        ],
    )

    class Meta:
        model = Subscriber
        fields = ()

    def filter_status(self, queryset, name, value):
        if value == "unsubscribed":
            return queryset.filter(unsubscribed_at__isnull=False)
        return queryset.filter(
            unsubscribed_at__isnull=True, confirmed_at__isnull=value == "pending"
        )