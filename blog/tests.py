from django.test import TestCase


class PagesTests(TestCase):
    def test_pages(self):
        for path, label in [("/", "Конспект"), ("/about/", "Амелякин"), ("/blog/", "Публикации")]:
            with self.subTest(path=path):
                self.assertContains(self.client.get(path), label)
