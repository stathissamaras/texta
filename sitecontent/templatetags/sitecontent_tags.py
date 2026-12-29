from django import template
from django.templatetags.static import static
from django.utils.html import format_html

from ..images import SMALL_WIDTH
from ..models import SiteImage
from ..slots import SLOTS

register = template.Library()


def _site_images(context):
    """Όλες οι φωτογραφίες του πελάτη με ένα query ανά σελίδα."""
    request = context.get("request")
    if request is None:
        return {}
    if not hasattr(request, "_site_images"):
        request._site_images = SiteImage.objects.exclude(image="").in_bulk(field_name="key")
    return request._site_images


@register.simple_tag(takes_context=True)
def image_url(context, key):
    """Μόνο η διεύθυνση, για φόντα. Χωρίς φωτογραφία πελάτη δίνει την αρχική."""
    slot = SLOTS[key]
    site_image = _site_images(context).get(key)
    return site_image.image.url if site_image else static(slot.static)


@register.simple_tag(takes_context=True)
def image_attrs(context, key, sizes="(min-width: 992px) 60vw, 100vw"):
    """Τα src/srcset ενός <img>. Ο browser διαλέγει μεγάλη ή μικρή έκδοση."""
    slot = SLOTS[key]
    site_image = _site_images(context).get(key)
    if site_image is None:
        return format_html('src="{}"', static(slot.static))
    if not site_image.image_small:
        return format_html('src="{}"', site_image.image.url)
    return format_html(
        'src="{}" srcset="{} {}w, {} {}w" sizes="{}"',
        site_image.image.url, site_image.image_small.url, SMALL_WIDTH,
        site_image.image.url, slot.width, sizes,
    )