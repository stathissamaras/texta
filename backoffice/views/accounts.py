from django.http import Http404


def disabled_page(request, *args, **kwargs):
    """Σελίδες του allauth που δεν χρησιμοποιούμε (εγγραφή, email, συνθηματικό) - 404."""
    raise Http404