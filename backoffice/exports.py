import csv
import re

from django.http import HttpResponse
from django.utils import timezone

PHONE_RE = re.compile(r"^\+[\d\s().-]+$")


def _safe(value):
    """Κείμενο επισκέπτη που αρχίζει με = + - @ το Excel θα το εκτελούσε ως τύπο."""
    if value is None:
        return ""
    if hasattr(value, "strftime"):
        return timezone.localtime(value).strftime("%d/%m/%Y %H:%M")
    text = str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")) and not PHONE_RE.match(text):
        return f"'{text}"
    return text


class CsvExportMixin:
    """Προσθέτει ?export=csv σε λίστα με φίλτρα: εξάγει όσα δείχνει το φίλτρο."""

    export_filename = "export"
    export_fields = ()      # (τίτλος στήλης, όνομα πεδίου)

    def render_to_response(self, context, **response_kwargs):
        if self.request.GET.get("export") != "csv":
            return super().render_to_response(context, **response_kwargs)

        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{self.export_filename}.csv"'
        response.write("\ufeff")                        # BOM, για τα ελληνικά στο Excel
        writer = csv.writer(response, delimiter=";")    # έτσι διαβάζει το ελληνικό Excel
        writer.writerow([str(title) for title, _field in self.export_fields])
        for obj in self.object_list:
            writer.writerow([_safe(getattr(obj, field)) for _title, field in self.export_fields])
        return response