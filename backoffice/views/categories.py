from django.contrib import messages
from django.db.models import Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.generic import FormView, ListView, UpdateView

from sitecontent.images import ImageRejected
from textapp.models import Category

from ..forms import CategoryForm, ImageUploadForm
from ..mixins import BackofficeAccessMixin
from ..services import save_image

# Οι φωτογραφίες που δείχνει η σελίδα κάθε κατηγορίας
PHOTOS = {
    "main": ("image_main", gettext_lazy("Κύρια φωτογραφία")),
    "second": ("image_2", gettext_lazy("Δεύτερη φωτογραφία")),
    "third": ("image_3", gettext_lazy("Τρίτη φωτογραφία")),
}
DEFAULT_SIZE = (1600, 900)
MAX_WIDTH = 1600


def photo_size(field_file):
    """Κρατά το σχήμα της τωρινής φωτογραφίας, ώστε να μην αλλάζει η σελίδα."""
    try:
        width, height = field_file.width, field_file.height
    except (ValueError, OSError, TypeError):    # χωρίς φωτογραφία ή λείπει το αρχείο
        return DEFAULT_SIZE
    new_width = min(width, MAX_WIDTH)
    return new_width, round(new_width * height / width)


class CategoryListView(BackofficeAccessMixin, ListView):
    permission_required = ("backoffice.access_backoffice", "textapp.view_category")
    queryset = Category.objects.annotate(total=Count("products"))
    template_name = "backoffice/categories/category_list.html"
    context_object_name = "categories"
    extra_context = {"menu": "categories"}


class CategoryUpdateView(BackofficeAccessMixin, UpdateView):
    """Κείμενα κατηγορίας και σύνδεσμοι για τις φωτογραφίες της."""

    permission_required = ("backoffice.access_backoffice", "textapp.change_category")
    model = Category
    form_class = CategoryForm
    template_name = "backoffice/categories/category_form.html"
    context_object_name = "category"
    extra_context = {"menu": "categories"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["photos"] = [
            {"key": key, "label": label, "image": getattr(self.object, field)}
            for key, (field, label) in PHOTOS.items()
        ]
        return context

    def form_valid(self, form):
        form.save()
        messages.success(self.request, _("Τα κείμενα αποθηκεύτηκαν."))
        untranslated = form.untranslated()
        if untranslated:
            messages.warning(
                self.request,
                _("Ελέγξτε και τα αγγλικά, δεν άλλαξαν: %(fields)s")
                % {"fields": ", ".join(untranslated)},
            )
        return redirect("backoffice:category_update", pk=self.object.pk)


class CategoryImageView(BackofficeAccessMixin, FormView):
    """Αλλαγή μίας από τις φωτογραφίες της κατηγορίας."""

    permission_required = ("backoffice.access_backoffice", "textapp.change_category")
    form_class = ImageUploadForm
    template_name = "backoffice/categories/category_image_form.html"
    extra_context = {"menu": "categories"}

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        if kwargs["photo"] not in PHOTOS:
            raise Http404
        self.category = get_object_or_404(Category, pk=kwargs["pk"])
        self.field, self.label = PHOTOS[kwargs["photo"]]
        self.image = getattr(self.category, self.field)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        context["label"] = self.label
        context["width"], context["height"] = photo_size(self.image)
        context["current_url"] = self.image.url if self.image else ""
        return context

    def form_valid(self, form):
        try:
            save_image(self.image, form.cleaned_data["image"], photo_size(self.image),
                        form.cleaned_data["focus"], self.category.slug)
        except ImageRejected as exc:
            form.add_error("image", str(exc))
            return self.form_invalid(form)
        self.category.save(update_fields=[self.field, "updated_at"])
        messages.success(self.request, _("Η φωτογραφία άλλαξε."))
        return redirect(self.request.path)