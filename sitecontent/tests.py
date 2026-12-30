from io import BytesIO

from django.conf import settings
from django.contrib.staticfiles import finders
from django.template.loader import get_template
from django.test import SimpleTestCase
from PIL import Image

from .images import ImageRejected, process_image
from .slots import _SLOTS, SLOTS
from .templatetags.sitecontent_tags import site_text_html
from .texts import SECTIONS


def photo(width, height, fmt="JPEG", mode="RGB", **kwargs):
    buffer = BytesIO()
    Image.new(mode, (width, height)).save(buffer, fmt, **kwargs)
    buffer.seek(0)
    return buffer


def opened(data):
    return Image.open(BytesIO(data))


class ProcessImageTests(SimpleTestCase):
    def test_vertical_photo_fits_wide_slot(self):
        result = process_image(photo(3024, 4032), 1920, 860)
        self.assertEqual(opened(result.large).size, (1920, 860))
        self.assertEqual(opened(result.small).size, (800, 358))
        self.assertEqual(opened(result.large).format, "WEBP")

    def test_small_photo_is_rejected(self):
        with self.assertRaises(ImageRejected):
            process_image(photo(600, 400), 1920, 860)

    def test_not_strict_never_enlarges(self):
        result = process_image(photo(716, 403), 800, 450, strict=False)
        self.assertLessEqual(opened(result.large).width, 716)
        self.assertIsNone(result.small)

    def test_rotated_phone_photo(self):
        exif = Image.Exif()
        exif[0x0112] = 6    # το κινητό τραβήχτηκε όρθιο
        result = process_image(photo(4032, 3024, exif=exif), 1600, 2180)
        self.assertEqual(opened(result.large).size, (1600, 2180))

    def test_transparent_png(self):
        result = process_image(photo(900, 900, "PNG", "RGBA"), 608, 608)
        self.assertEqual(opened(result.large).getpixel((5, 5)), (255, 255, 255))

    def test_focus_keeps_the_chosen_side(self):
        img = Image.new("RGB", (3000, 1000), "red")
        img.paste("blue", (1500, 0, 3000, 1000))
        for focus, channel in (("left", 0), ("right", 2)):
            buffer = BytesIO()
            img.save(buffer, "PNG")
            buffer.seek(0)
            pixel = opened(process_image(buffer, 900, 900, focus).large).getpixel((450, 450))
            self.assertGreater(pixel[channel], 200)

    def test_not_an_image(self):
        with self.assertRaises(ImageRejected):
            process_image(BytesIO(b"no image"), 608, 608)


class TextTests(SimpleTestCase):
    def test_every_text_exists_in_the_templates(self):
        """Αν αλλάξει κείμενο σε template, πρέπει να αλλάξει και στο texts.py."""
        folder = settings.BASE_DIR / "templates"
        source = " ".join(
            " ".join(path.read_text(encoding="utf-8").split())
            for path in folder.rglob("*.html")
        )
        for section in SECTIONS.values():
            for text in section.texts:
                with self.subTest(text=text.msgid):
                    self.assertIn(" ".join(text.msgid.split()), source)

    def test_keys_are_unique(self):
        keys = [text.key for section in SECTIONS.values() for text in section.texts]
        self.assertEqual(len(keys), len(set(keys)))


class ColouredTextTests(SimpleTestCase):
    def test_stars_become_coloured_words(self):
        title = SECTIONS["home-slide-1"].texts[1]
        html = site_text_html("Νέα *υλικά*\n<b>2027</b>", title.msgid)
        self.assertEqual(html, "Νέα <span>υλικά</span> <br>&lt;b&gt;2027&lt;/b&gt;")


class TemplateTests(SimpleTestCase):
    def test_all_templates_compile(self):
        root = settings.BASE_DIR / "templates"
        for path in root.rglob("*.html"):
            name = path.relative_to(root).as_posix()
            with self.subTest(template=name):
                get_template(name)


class SlotTests(SimpleTestCase):
    def test_original_photos_exist(self):
        for slot in SLOTS.values():
            with self.subTest(slot=slot.key):
                self.assertIsNotNone(finders.find(slot.static))
    def test_keys_are_unique(self):
        self.assertEqual(len(SLOTS), len(_SLOTS))