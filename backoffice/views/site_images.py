from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.generic import FormView, TemplateView, View

from sitecontent.images import ImageRejected
from sitecontent.models import SiteImage
from sitecontent.slots import SLOTS

from ..forms import ImageUploadForm
from ..mixins import BackofficeAccessMixin


class SiteImageListView(BackofficeAccessMixin, TemplateView):
    """Όλες οι θέσεις φωτογραφιών, ομαδοποιημένες ανά σελίδα."""

    permission_required = ("backoffice.access_backoffice", "sitecontent.view_siteimage")
    template_name = "backoffice/images/site_image_list.html"
    extra_context = {"menu": "site_images"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        site_images = SiteImage.objects.in_bulk(field_name="key")
        pages = {}
        for slot in SLOTS.values():
            site_image = site_images.get(slot.key)
            has_custom = bool(site_image and site_image.image)
            pages.setdefault(str(slot.page), []).append({
                "slot": slot,
                "site_image": site_image,
                "has_custom": has_custom,
                "url": site_image.thumb.url if has_custom else static(slot.static),
                "can_restore": bool(site_image and (site_image.image or site_image.previous_image)),
            })
        context["pages"] = pages
        return context


class SiteImageMixin(BackofficeAccessMixin):
    """Κοινά για όσες οθόνες αλλάζουν μία θέση. Άγνωστη θέση -> 404."""

    permission_required = ("backoffice.access_backoffice", "sitecontent.change_siteimage")

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        key = kwargs["key"]
        if key not in SLOTS:
            raise Http404
        self.site_image = SiteImage.objects.filter(key=key).first() or SiteImage(key=key)

    def get_success_url(self):
        # Μένει στην ίδια οθόνη: φαίνεται το μήνυμα μαζί με τη νέα φωτογραφία
        return reverse("backoffice:site_image_update", args=[self.site_image.key])


class SiteImageUpdateView(SiteImageMixin, FormView):
    """Αλλαγή φωτογραφίας μιας θέσης."""

    form_class = ImageUploadForm
    template_name = "backoffice/images/site_image_form.html"
    extra_context = {"menu": "site_images"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        slot = self.site_image.slot
        context["slot"] = slot
        context["current_url"] = (
            self.site_image.image.url if self.site_image.image else static(slot.static)
        )
        context["can_restore"] = bool(self.site_image.image or self.site_image.previous_image)
        return context

    def form_valid(self, form):
        try:
            self.site_image.replace(
                form.cleaned_data["image"], form.cleaned_data["focus"], self.request.user
            )
        except ImageRejected as exc:
            form.add_error("image", str(exc))
            return self.form_invalid(form)
        messages.success(self.request, _("Η φωτογραφία άλλαξε."))
        return super().form_valid(form)


class SiteImageRestoreView(SiteImageMixin, View):
    """Επαναφορά της προηγούμενης φωτογραφίας - μόνο με POST."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        if self.site_image.pk:
            self.site_image.restore_previous(request.user)
            messages.success(request, _("Έγινε επαναφορά της προηγούμενης φωτογραφίας."))
        return redirect(self.get_success_url())