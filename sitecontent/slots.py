"""Οι σταθερές θέσεις φωτογραφιών του site.

Είναι το μόνο αρχείο του app που αλλάζει από project σε project.
Οι διαστάσεις ανήκουν στον σχεδιασμό, γι' αυτό είναι στον κώδικα και όχι στη βάση.
"""

from dataclasses import dataclass

from django.utils.translation import gettext_lazy as _


@dataclass(frozen=True)
class Slot:
    key: str
    page: str
    title: str
    width: int
    height: int
    static: str     # η αρχική φωτογραφία, όσο ο πελάτης δεν έχει βάλει δική του


HOME = _("Αρχική")
FACILITIES = _("Εγκαταστάσεις")
CATEGORY = _("Σελίδες ειδών")
MENU = _("Μενού")

_SLOTS = (
    # Αρχική - slider, με τη σειρά που εμφανίζονται
    Slot("home-slider-1", HOME, _("Slider 1"), 1920, 860, "images/bg/007.webp"),
    Slot("home-slider-2", HOME, _("Slider 2"), 1920, 860, "images/bg/00006.webp"),
    Slot("home-slider-3", HOME, _("Slider 3"), 1920, 860, "images/bg/008.webp"),
    Slot("home-about", HOME, _("Εταιρεία"), 1960, 2200, "images/about/115.webp"),

    # Τα 4 στρογγυλά χρώματα δίπλα στο «Πλήρες χρωματολόγιο»
    Slot("color-pique", HOME, _("Χρώμα Πικέ"), 200, 200,
        "images/testimonial/tooltip-001.webp"),
    Slot("color-velvet", HOME, _("Χρώμα Βελουτέ"), 200, 200,
        "images/testimonial/tooltip-002.webp"),
    Slot("color-suede", HOME, _("Χρώμα Suede"), 200, 200,
        "images/testimonial/tooltip-003.webp"),
    Slot("color-towel", HOME, _("Χρώμα Πετσέτα"), 200, 200,
        "images/testimonial/tooltip-004.webp"),

    # Οι 4 κάρτες εμφανίζονται και στο μενού
    Slot("card-pique", HOME, _("Κάρτα Πικέ"), 1600, 2180, "images/team/011.webp"),
    Slot("card-velvet", HOME, _("Κάρτα Βελουτέ"), 1600, 2180,
        "images/team/veloute_ouranou.webp"),
    Slot("card-suede", HOME, _("Κάρτα Suede"), 1600, 2180, "images/team/004.webp"),
    Slot("card-towel", HOME, _("Κάρτα Πετσέτα"), 1600, 2180, "images/team/005.webp"),

    Slot("lamination-1", HOME, _("Lamination 1"), 1068, 1215,
        "images/about/flame_lamin.webp"),
    Slot("lamination-2", HOME, _("Lamination 2"), 1068, 1215,
        "images/about/flame_lamina.webp"),
    Slot("lamination-3", HOME, _("Lamination 3"), 1068, 1215,
        "images/about/flame_laminat.webp"),

    Slot("material-suede", HOME, _("Υλικό Suede"), 983, 792, "images/blog/002.webp"),
    Slot("material-velvet", HOME, _("Υλικό Βελουτέ"), 1139, 701, "images/blog/003.webp"),
    Slot("material-pique", HOME, _("Υλικό Πικέ"), 1139, 701, "images/blog/004.webp"),
    Slot("material-leatherette", HOME, _("Υλικό Δερματίνη"), 1139, 701,
        "images/blog/005.webp"),

    Slot("home-contact", HOME, _("Επικοινωνία"), 928, 1152,
        "images/appoinment/005.webp"),
    Slot("home-cta", HOME, _("Φόντο κάτω μέρους, σε όλες τις σελίδες"), 2880, 528,
        "images/call-to-action/02.webp"),

    # Εγκαταστάσεις
    Slot("facilities-1", FACILITIES, _("Οι εγκαταστάσεις"), 800, 450,
        "images/equipment/car-textile.webp"),
    Slot("facilities-2", FACILITIES, _("Ιδιόκτητες εγκαταστάσεις"), 1920, 1080,
        "images/equipment/textile-jb-car.webp"),
    Slot("facilities-3", FACILITIES, _("Εξοπλισμός παραγωγής"), 1920, 1280,
        "images/equipment/jb-car-textile.webp"),
    Slot("facilities-4", FACILITIES, _("Υφάσματα εσωτερικής επένδυσης"), 1920, 1080,
        "images/equipment/equipment-jb.webp"),

    # Σελίδες ειδών - κοινές και στις 6
    Slot("category-contact", CATEGORY, _("Φόντο «Καλέστε μας τώρα!»"), 1024, 1024,
        "images/story/009.webp"),
    Slot("category-banner", CATEGORY, _("Φόντο τεχνογνωσίας"), 1920, 1080,
        "images/equipment/textile-jb-car.webp"),

    # Μενού - το πλαίσιο υποστήριξης και οι 4 μικρές φωτογραφίες στα υφάσματα
    Slot("menu-support", MENU, _("Τμήμα Υποστήριξης"), 1200, 305,
        "images/banner/menu-service.webp"),
    Slot("menu-fabric-1", MENU, _("Υφάσματα 1"), 608, 608, "images/team/009.webp"),
    Slot("menu-fabric-2", MENU, _("Υφάσματα 2"), 608, 608, "images/team/010.webp"),
    Slot("menu-fabric-3", MENU, _("Υφάσματα 3"), 608, 608, "images/team/008.webp"),
    Slot("menu-fabric-4", MENU, _("Υφάσματα 4"), 608, 608, "images/team/007.webp"),
)

SLOTS = {slot.key: slot for slot in _SLOTS}