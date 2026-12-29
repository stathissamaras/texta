from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.utils.translation import gettext as _
from django.views.generic import FormView, TemplateView, View

from sitecontent.models import SiteText
from sitecontent.texts import SECTIONS

from ..forms import TextSectionForm
from ..mixins import BackofficeAccessMixin
from ..search import search_texts


class TextListView(BackofficeAccessMixin, TemplateView):
    """Οι ενότητες κειμένων ανά σελίδα ή τα αποτελέσματα της αναζήτησης."""

    permission_required = ("backoffice.access_backoffice", "sitecontent.view_sitetext")
    template_name = "backoffice/texts/text_list.html"
    extra_context = {"menu": "texts"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip()[:100]
        if len(query) >= 2:
            context["query"] = query
            context["results"] = search_texts(query)
            return context

        changed = dict(SiteText.objects.values_list("key", "text_el"))
        pages = {}
        for section in SECTIONS.values():
            pages.setdefault(str(section.page), []).append({
                "section": section,
                "preview": [
                    (changed.get(t.key) or t.original("el")).replace("*", "")
                    for t in section.texts[:3]
                ],
                "changed": sum(text.key in changed for text in section.texts),
            })
        context["pages"] = pages
        return context


class TextSectionMixin(BackofficeAccessMixin):
    permission_required = ("backoffice.access_backoffice", "sitecontent.change_sitetext")

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.section = SECTIONS.get(kwargs["section"])
        if self.section is None:
            raise Http404


class TextSectionView(TextSectionMixin, FormView):
    """Τα κείμενα μιας ενότητας, ελληνικά και αγγλικά δίπλα δίπλα."""

    form_class = TextSectionForm
    template_name = "backoffice/texts/text_section.html"
    extra_context = {"menu": "texts"}

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "section": self.section}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["section"] = self.section
        context["has_changes"] = SiteText.objects.filter(
            key__in=[text.key for text in self.section.texts]
        ).exists()
        return context

    def form_valid(self, form):
        form.save(self.request.user)
        messages.success(self.request, _("Τα κείμενα αποθηκεύτηκαν."))
        untranslated = form.untranslated()
        if untranslated:
            messages.warning(
                self.request,
                _("Ελέγξτε και τα αγγλικά, δεν άλλαξαν: %(fields)s")
                % {"fields": ", ".join(untranslated)},
            )
        return redirect("backoffice:text_section", section=self.section.key)


class TextSectionResetView(TextSectionMixin, View):
    """Επαναφορά όλης της ενότητας στα αρχικά κείμενα - μόνο με POST."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        SiteText.objects.filter(key__in=[text.key for text in self.section.texts]).delete()
        messages.success(request, _("Έγινε επαναφορά των αρχικών κειμένων."))
        return redirect("backoffice:text_section", section=self.section.key)