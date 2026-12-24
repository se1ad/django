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


    def test_create_edit_delete(self):
        from django.contrib.auth import get_user_model
        from .models import Post
        self.client.force_login(get_user_model().objects.create_user("writer"))
        data = {"title": "Семинар", "body": "Введение"}
        self.assertEqual(self.client.post("/blog/create/", data).status_code, 302)
        post = Post.objects.get()
        data["title"] = "Новый заголовок"
        self.client.post(post.get_edit_url(), data)
        post.refresh_from_db()
        self.assertEqual(post.title, data["title"])
        self.assertEqual(self.client.get(post.get_delete_url()).status_code, 200)
        self.client.post(post.get_delete_url())
        self.assertFalse(Post.objects.exists())


    def test_add_comment(self):
        from django.contrib.auth import get_user_model
        from .models import Post
        user = get_user_model().objects.create_user("reader")
        post = Post.objects.create(title="SQL", body="Текст", is_published=True)
        self.client.force_login(user)
        self.client.post(post.get_absolute_url(), {"text": "Вопрос"})
        self.assertEqual(post.comments.get().author, user)
        self.assertContains(self.client.get(post.get_absolute_url()), "Вопрос")


    def test_two_pages_and_filter(self):
        from .models import Post
        for i in range(6):
            Post.objects.create(title=f"Заметка {i}", summary="Django", body="Текст", is_published=True)
        response = self.client.get("/blog/", {"q": "Django", "page": 2})
        self.assertEqual(len(response.context["page_obj"]), 1)
        self.assertContains(response, "q=Django")


    def test_only_author_can_edit(self):
        from django.contrib.auth import get_user_model
        from .models import Post
        user = get_user_model().objects.create_user("reader")
        post = Post.objects.create(title="Статья", body="Текст", is_published=True)
        self.assertIn("/accounts/login/", self.client.get(post.get_edit_url()).url)
        self.client.force_login(user)
        self.assertEqual(self.client.post(post.get_delete_url()).status_code, 403)
        self.assertEqual(self.client.get(post.get_edit_url()).status_code, 403)
