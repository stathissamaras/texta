from django.contrib import messages
from django.db.models import Count, Max
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.generic import CreateView, DeleteView, ListView, UpdateView, View

from sitecontent.images import ImageRejected
from sitecontent.models import Swatch

from ..forms import SwatchForm, collection_choices
from ..mixins import BackofficeAccessMixin


def list_url(collection):
    return f"{reverse('backoffice:swatch_list')}?collection={collection}"


class SwatchListView(BackofficeAccessMixin, ListView):
    """Τα δείγματα μιας συλλογής, με τη σειρά που εμφανίζονται στο site."""

    permission_required = ("backoffice.access_backoffice", "sitecontent.view_swatch")
    template_name = "backoffice/swatches/swatch_list.html"
    context_object_name = "swatches"
    extra_context = {"menu": "swatches"}

    def get_queryset(self):
        collection = self.request.GET.get("collection")
        if collection not in Swatch.Collection.values:
            collection = Swatch.Collection.SPRING.value
        self.collection = collection
        return Swatch.objects.filter(collection=collection)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        counts = dict(
            Swatch.objects.order_by().values_list("collection").annotate(total=Count("pk"))
        )
        context["collection"] = self.collection
        context["tabs"] = [
            {"value": value, "label": label, "count": counts.get(value, 0)}
            for value, label in collection_choices()
        ]
        return context


class SwatchFormMixin(BackofficeAccessMixin):
    """Κοινά για νέο δείγμα και αλλαγή δείγματος."""

    form_class = SwatchForm
    template_name = "backoffice/swatches/swatch_form.html"
    context_object_name = "swatch"
    extra_context = {"menu": "swatches"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        swatch = context["form"].instance
        context["swatch"] = swatch
        context["width"], context["height"] = swatch.size
        context["current_url"] = swatch.image.url if swatch.image else ""
        context["list_url"] = list_url(swatch.collection)
        return context

    def form_valid(self, form):
        swatch = form.save(commit=False)
        # Νέο δείγμα ή αλλαγή συλλογής: μπαίνει τελευταίο στη συλλογή του
        if swatch.pk is None or "collection" in form.changed_data:
            last = Swatch.objects.filter(collection=swatch.collection).aggregate(
                last=Max("order"))["last"]
            swatch.order = (last or 0) + 1

        image = form.cleaned_data["image"]
        if image:
            try:
                swatch.set_image(image, form.cleaned_data["focus"], self.request.user)
            except ImageRejected as exc:
                form.add_error("image", str(exc))
                return self.form_invalid(form)
        else:
            swatch.updated_by = self.request.user
            swatch.save()

        messages.success(self.request, _("Το δείγμα %(code)s αποθηκεύτηκε.") % {"code": swatch.code})
        return redirect("backoffice:swatch_update", pk=swatch.pk)


class SwatchCreateView(SwatchFormMixin, CreateView):
    permission_required = ("backoffice.access_backoffice", "sitecontent.add_swatch")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        collection = self.kwargs["collection"]
        if collection not in Swatch.Collection.values:
            raise Http404
        kwargs["instance"] = Swatch(collection=collection)
        return kwargs


class SwatchUpdateView(SwatchFormMixin, UpdateView):
    permission_required = ("backoffice.access_backoffice", "sitecontent.change_swatch")
    model = Swatch


class SwatchDeleteView(BackofficeAccessMixin, DeleteView):
    permission_required = ("backoffice.access_backoffice", "sitecontent.delete_swatch")
    model = Swatch
    template_name = "backoffice/confirm_delete.html"
    extra_context = {"menu": "swatches"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse("backoffice:swatch_update", args=[self.object.pk])
        return context

    def get_success_url(self):
        messages.success(self.request, _("Το δείγμα διαγράφηκε."))
        return list_url(self.object.collection)


class SwatchMoveView(BackofficeAccessMixin, View):
    """Μία θέση αριστερά ή δεξιά - μόνο με POST."""

    permission_required = ("backoffice.access_backoffice", "sitecontent.change_swatch")
    http_method_names = ["post"]
    steps = {"previous": -1, "next": 1}

    def post(self, request, pk, direction):
        if direction not in self.steps:
            raise Http404
        swatch = get_object_or_404(Swatch, pk=pk)
        swatch.move(self.steps[direction])
        return redirect(f"{list_url(swatch.collection)}#swatch-{swatch.pk}")