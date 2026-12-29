from django.db import migrations, models

BADGES = {
    "pique-headliner": "new",
    "velvet-headliner": "popular",
    "suede-headliner": "soon",
    "cotton-towel": "new",
    "jacquard": "new",
}


def set_badges(apps, schema_editor):
    """Οι ετικέτες που είχε το μενού μέσα στο template."""
    Category = apps.get_model("textapp", "Category")
    for slug, badge in BADGES.items():
        Category.objects.filter(slug=slug).update(badge=badge)


class Migration(migrations.Migration):

    dependencies = [
        ("textapp", "0005_contactmessage_is_handled"),
    ]

    operations = [
        migrations.AddField(
            model_name="category",
            name="badge",
            field=models.CharField(
                blank=True,
                choices=[
                    ("new", "New"),
                    ("popular", "Popular"),
                    ("soon", "Coming Soon"),
                    ("offer", "Best offer"),
                ],
                max_length=10,
                verbose_name="Ετικέτα στο μενού",
            ),
        ),
        migrations.RunPython(set_badges, migrations.RunPython.noop),
    ]