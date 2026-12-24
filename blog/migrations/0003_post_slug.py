from django.db import migrations, models
from django.utils.text import slugify


CYRILLIC = str.maketrans(dict(zip(
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    ["a", "b", "v", "g", "d", "e", "yo", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f", "kh", "ts", "ch", "sh", "sch", "", "y", "", "e", "yu", "ya"]
)))


def fill_slugs(apps, schema_editor):
    Post = apps.get_model("blog", "Post")
    posts = Post.objects.using(schema_editor.connection.alias)
    for post in posts.order_by("pk"):
        base = slugify(post.title.lower().translate(CYRILLIC))[:175] or "post"
        candidate = base
        index = 2
        while posts.filter(slug=candidate).exists():
            candidate = f"{base}-{index}"
            index += 1
        posts.filter(pk=post.pk).update(slug=candidate)


class Migration(migrations.Migration):
    dependencies = [("blog", "0002_comment")]
    operations = [
        migrations.AddField(
            model_name="post",
            name="slug",
            field=models.SlugField(
                "Адрес публикации", max_length=200, unique=True, blank=True,
                null=True, unique_for_date="created_at",
            ),
        ),
        migrations.RunPython(fill_slugs, migrations.RunPython.noop),
    ]
