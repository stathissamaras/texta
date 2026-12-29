"""Αναζήτηση στα κείμενα της ιστοσελίδας, χωρίς διάκριση τόνων και κεφαλαίων."""

import unicodedata

from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext as _

from sitecontent.models import SiteText
from sitecontent.texts import LANGUAGES, SECTIONS
from textapp.models import Category

from .forms import CategoryForm

CONTEXT = 70    # πόσοι χαρακτήρες φαίνονται πριν και μετά από αυτό που βρέθηκε


def normalize(value):
    """Ένα γράμμα για κάθε γράμμα, ώστε οι θέσεις να ταιριάζουν με το αρχικό κείμενο."""
    return "".join(
        unicodedata.normalize("NFD", char.lower())[0] for char in value
    ).replace("ς", "σ")


def highlight(value, query):
    """Το σημείο που βρέθηκε, με <mark>. None αν δεν υπάρχει."""
    value = " ".join(value.replace("*", "").split())
    start = normalize(value).find(query)
    if start < 0:
        return None
    end = start + len(query)
    before, after = value[:start], value[end:]
    if len(before) > CONTEXT:
        before = "…" + before[-CONTEXT:]
    if len(after) > CONTEXT:
        after = after[:CONTEXT] + "…"
    return format_html("{}<mark>{}</mark>{}", before, value[start:end], after)


def _page_texts():
    stored = SiteText.objects.in_bulk(field_name="key")
    for section in SECTIONS.values():
        for text in section.texts:
            values = {
                lang: getattr(stored.get(text.key), f"text_{lang}", "") or text.original(lang)
                for lang in LANGUAGES
            }
            url = reverse("backoffice:text_section", args=[section.key])
            yield f"{section.page} - {section.title}", values, f"{url}#id_{text.key}_"


def _category_texts():
    """Τα κείμενα που βρίσκονται στην οθόνη Κατηγορίες."""
    for category in Category.objects.all():
        url = reverse("backoffice:category_update", args=[category.pk])
        for name, label, *_rest in CategoryForm.TEXTS:
            values = {lang: getattr(category, f"{name}_{lang}") for lang in LANGUAGES}
            yield f"{_('Κατηγορίες')} - {category.name} - {label}", values, f"{url}#id_{name}_"


def search_texts(query):
    query = normalize(" ".join(query.split()))
    results = []
    for source in (_page_texts(), _category_texts()):
        for place, values, url in source:
            for lang in LANGUAGES:
                found = highlight(values[lang], query)
                if found:
                    results.append({"place": place, "text": found, "url": f"{url}{lang}"})
                    break       # αρκεί μία γλώσσα - ανοίγουν και οι δύο μαζί
    return results