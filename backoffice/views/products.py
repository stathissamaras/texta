from django.contrib import messages
from django.db.models import Count, Max
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext as _
from django.views.generic import CreateView, DeleteView, ListView, UpdateView, View

from sitecontent.images import ImageRejected
from textapp.models import Category, Product

from ..forms import ProductForm
from ..mixins import BackofficeAccessMixin
from ..services import move_item, save_image

PRODUCT_SIZE = (1000, 1000)


def list_url(category_id):
    return f"{reverse('backoffice:product_list')}?category={category_id}"


def unique_slug(code):
    base = slugify(code) or "product"
    slug, number = base, 2
    while Product.objects.filter(slug=slug).exists():
        slug = f"{base}-{number}"
        number += 1
    return slug


class ProductListView(BackofficeAccessMixin, ListView):
    """Τα προϊόντα μιας κατηγορίας, με τη σειρά που εμφανίζονται στο site."""

    permission_required = ("backoffice.access_backoffice", "textapp.view_product")
    template_name = "backoffice/products/product_list.html"
    context_object_name = "products"
    extra_context = {"menu": "products"}

    def get_queryset(self):
        self.categories = Category.objects.annotate(total=Count("products"))
        selected = self.request.GET.get("category", "")
        self.category = next(
            (c for c in self.categories if str(c.pk) == selected), None
        ) or self.categories.first()
        return Product.objects.filter(category=self.category)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = self.categories
        context["category"] = self.category
        return context


class ProductFormMixin(BackofficeAccessMixin):
    form_class = ProductForm
    template_name = "backoffice/products/product_form.html"
    extra_context = {"menu": "products"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = context["form"].instance
        context["product"] = product
        context["width"], context["height"] = PRODUCT_SIZE
        context["current_url"] = product.image_main.url if product.image_main else ""
        context["list_url"] = list_url(product.category_id or "")
        return context

    def form_valid(self, form):
        product = form.save(commit=False)
        image = form.cleaned_data["image"]
        if product.pk is None:
            product.slug = unique_slug(product.code)
            product.name_el = product.category.name_el
            product.name_en = product.category.name_en
        if image:
            try:
                save_image(product.image_main, image, PRODUCT_SIZE,
                           form.cleaned_data["focus"], product.slug)
            except ImageRejected as exc:
                form.add_error("image", str(exc))
                return self.form_invalid(form)
        # Νέο προϊόν ή αλλαγή κατηγορίας: μπαίνει τελευταίο
        if product.pk is None or "category" in form.changed_data:
            last = Product.objects.filter(category=product.category).aggregate(
                last=Max("order"))["last"]
            product.order = (last or 0) + 1
        product.save()
        messages.success(
            self.request, _("Το προϊόν %(code)s αποθηκεύτηκε.") % {"code": product.code}
        )
        return redirect("backoffice:product_update", pk=product.pk)


class ProductCreateView(ProductFormMixin, CreateView):
    permission_required = ("backoffice.access_backoffice", "textapp.add_product")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        category = get_object_or_404(Category, pk=self.kwargs["category"])
        kwargs["instance"] = Product(category=category)
        return kwargs


class ProductUpdateView(ProductFormMixin, UpdateView):
    permission_required = ("backoffice.access_backoffice", "textapp.change_product")
    model = Product


class ProductDeleteView(BackofficeAccessMixin, DeleteView):
    permission_required = ("backoffice.access_backoffice", "textapp.delete_product")
    model = Product
    template_name = "backoffice/confirm_delete.html"
    extra_context = {"menu": "products"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse("backoffice:product_update", args=[self.object.pk])
        return context

    def get_success_url(self):
        messages.success(self.request, _("Το προϊόν διαγράφηκε."))
        return list_url(self.object.category_id)


class ProductMoveView(BackofficeAccessMixin, View):
    """Μία θέση αριστερά ή δεξιά - μόνο με POST."""

    permission_required = ("backoffice.access_backoffice", "textapp.change_product")
    http_method_names = ["post"]
    steps = {"previous": -1, "next": 1}

    def post(self, request, pk, direction):
        if direction not in self.steps:
            raise Http404
        product = get_object_or_404(Product, pk=pk)
        siblings = Product.objects.filter(category=product.category_id)
        move_item(siblings, product, self.steps[direction])
        return redirect(f"{list_url(product.category_id)}#product-{product.pk}")