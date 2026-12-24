from django.test import TestCase


class PagesTests(TestCase):
    def test_pages(self):
        for path, label in [("/", "Конспект"), ("/about/", "Амелякин"), ("/blog/", "Публикации")]:
            with self.subTest(path=path):
                self.assertContains(self.client.get(path), label)


class PostTests(TestCase):
    def test_only_published_posts(self):
        from .models import Post
        Post.objects.create(title="Первый", body="Текст", is_published=True)
        Post.objects.create(title="Скрытый", body="Текст")
        response = self.client.get("/blog/")
        self.assertContains(response, "Первый")
        self.assertNotContains(response, "Скрытый")


    def test_missing_post(self):
        self.assertEqual(self.client.get("/blog/999/").status_code, 404)
