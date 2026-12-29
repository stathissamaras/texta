"""Επεξεργασία φωτογραφιών: περικοπή στην αναλογία της θέσης, σμίκρυνση, WebP."""

from dataclasses import dataclass
from io import BytesIO

from django.utils.translation import gettext as _
from PIL import Image, ImageCms, ImageOps

SMALL_WIDTH = 800       # πλάτος της έκδοσης για κινητά
QUALITY = 85

# Ποιο μέρος κρατάμε όταν περισσεύει ύψος: 0 = πάνω, 0.5 = κέντρο, 1 = κάτω
FOCUS = {"top": 0.0, "center": 0.5, "bottom": 1.0}


class ImageRejected(ValueError):
    """Η φωτογραφία δεν γίνεται δεκτή. Το μήνυμα το βλέπει ο χρήστης."""


@dataclass(frozen=True)
class ProcessedImage:
    large: bytes
    small: bytes | None     # None όταν η μεγάλη είναι ήδη μικρή


def _to_srgb(img):
    """Σωστά χρώματα: τα κινητά γράφουν συχνά σε Display P3, όχι σε sRGB."""
    profile = img.info.get("icc_profile")
    if profile and img.mode in ("RGB", "CMYK"):
        try:
            return ImageCms.profileToProfile(
                img, ImageCms.ImageCmsProfile(BytesIO(profile)),
                ImageCms.createProfile("sRGB"), outputMode="RGB",
            )
        except ImageCms.PyCMSError:
            pass            # χαλασμένο προφίλ - συνεχίζουμε χωρίς αυτό
    if img.has_transparency_data:
        img = img.convert("RGBA")
        white = Image.new("RGBA", img.size, "white")
        return Image.alpha_composite(white, img).convert("RGB")
    return img.convert("RGB")


def _webp(img):
    buffer = BytesIO()
    img.save(buffer, "WEBP", quality=QUALITY, method=6)
    return buffer.getvalue()


def process_image(file, width, height, focus="center", strict=True):
    """Επιστρέφει τη φωτογραφία έτοιμη για θέση width x height.

    strict=True: απορρίπτει όσες είναι μικρότερες από τη θέση.
    strict=False: τις δέχεται, αλλά δεν τις μεγεθύνει ποτέ.
    """
    try:
        img = Image.open(file)
        img = ImageOps.exif_transpose(img)      # όρθια, όπως τη βλέπει στο κινητό
        img.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as exc:
        raise ImageRejected(_("Το αρχείο δεν είναι έγκυρη φωτογραφία.")) from exc

    if strict and (img.width < width or img.height < height):
        raise ImageRejected(
            _("Η φωτογραφία είναι μικρή: %(w)s x %(h)s. "
                "Χρειάζεται τουλάχιστον %(min_w)s x %(min_h)s.")
            % {"w": img.width, "h": img.height, "min_w": width, "min_h": height}
        )

    img = _to_srgb(img)
    scale = min(1, img.width / width, img.height / height)
    size = (max(1, round(width * scale)), max(1, round(height * scale)))
    large = ImageOps.fit(img, size, Image.Resampling.LANCZOS,
                        centering=(0.5, FOCUS[focus]))

    small = None
    if large.width > SMALL_WIDTH:
        small_height = round(large.height * SMALL_WIDTH / large.width)
        small = _webp(large.resize((SMALL_WIDTH, small_height),
                                    Image.Resampling.LANCZOS))
    return ProcessedImage(large=_webp(large), small=small)