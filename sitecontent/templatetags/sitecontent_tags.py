import re

from django import template
from django.templatetags.i18n import do_block_translate, do_translate
from django.templatetags.static import static
from django.utils.html import escape, format_html
from django.utils.safestring import mark_safe
from django.utils.text import unescape_string_literal
from django.utils.translation import get_language

from textapp.models import Category

from ..images import SMALL_WIDTH
from ..models import SiteImage, SiteText
from ..slots import SLOTS
from ..texts import EDITABLE, LANGUAGES, SPAN_RE, text_key

register = template.Library()

STAR_RE = re.compile(r"\*([^*\n]+)\*")


def site_text_html(value, msgid):
    """Το κείμενο του πελάτη σε HTML. Το *λέξη* παίρνει το χρωματιστό <span> του αρχικού."""
    html = escape(value)
    span = SPAN_RE.search(msgid)
    if span:
        html = STAR_RE.sub(lambda match: f"{span[1]}{match[1]}</span>", html).replace("*", "")
    # Κενό πριν το <br>: στο κινητό κρύβεται και οι λέξεις θα κολλούσαν
    return mark_safe(html.replace("\n", " <br>"))


def _site_texts(context):
    """Τα κείμενα που έχει αλλάξει ο πελάτης, στη γλώσσα της σελίδας - ένα query ανά σελίδα."""
    request = context.get("request")
    if request is None:
        return {}
    if not hasattr(request, "_site_texts"):
        lang = (get_language() or "el")[:2]
        field = f"text_{lang}" if lang in LANGUAGES else "text_el"
        request._site_texts = dict(
            SiteText.objects.exclude(**{field: ""}).values_list("key", field)
        )
    return request._site_texts


class SiteTextNode(template.Node):
    """Δείχνει το κείμενο του πελάτη. Αν δεν υπάρχει, το κανονικό {% trans %}."""

    def __init__(self, node, msgid):
        self.node = node
        self.msgid = msgid

    def render(self, context):
        texts = _site_texts(context)
        if texts:
            # Προηγείται το κείμενο της συγκεκριμένης φωτογραφίας slider ή κατηγορίας
            scope = context.get("text_scope") or getattr(context.get("category"), "slug", "")
            value = texts.get(text_key(self.msgid, scope)) or texts.get(text_key(self.msgid))
            if value:
                return site_text_html(value, self.msgid)
        return self.node.render(context)


@register.tag("trans")
@register.tag("translate")
def site_trans(parser, token):
    """Το {% trans %} του Django. Αλλάζει μόνο για όσα κείμενα είναι στο texts.py.
    Προϋπόθεση: το sitecontent_tags φορτώνεται ΜΕΤΑ το i18n."""
    node = do_translate(parser, token)
    bits = token.split_contents()
    if len(bits) == 2 and bits[1][0] in "\"'":
        msgid = unescape_string_literal(bits[1])
        if text_key(msgid) in EDITABLE:
            return SiteTextNode(node, msgid)
    return node


@register.tag("blocktrans")
@register.tag("blocktranslate")
def site_blocktrans(parser, token):
    node = do_block_translate(parser, token)
    msgid, variables = node.render_token_list(node.singular)
    msgid = msgid.replace("%%", "%")
    if not variables and not node.plural and text_key(msgid) in EDITABLE:
        return SiteTextNode(node, msgid)
    return node


@register.simple_tag(takes_context=True)
def category_badge(context, slug, css=""):
    """Η ετικέτα ενός είδους στο μενού (New, Popular…) - ένα query για όλο το μενού."""
    request = context.get("request")
    if request is None:
        return ""
    if not hasattr(request, "_category_badges"):
        request._category_badges = {
            category.slug: category.get_badge_display()
            for category in Category.objects.exclude(badge="").only("slug", "badge")
        }
    label = request._category_badges.get(slug)
    if not label:
        return ""
    return format_html('<span class="tmp-badge-card{}">{}</span>', css, label)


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


# Σκίαση πάνω από φωτογραφία πελάτη, για να διαβάζονται τα λευκά γράμματα
SHADES = {
    "dark": "linear-gradient(rgba(0, 0, 0, 0.55), rgba(0, 0, 0, 0.55)), ",
    "left": "linear-gradient(90deg, var(--color-primary) 40%, transparent 80%), ",
}


@register.simple_tag(takes_context=True)
def image_shade(context, key, shade):
    """Μόνο για φωτογραφία πελάτη - οι αρχικές έχουν ήδη τη σκίαση μέσα τους."""
    return mark_safe(SHADES[shade]) if key in _site_images(context) else ""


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