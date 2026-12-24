from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Comment, Post

User = get_user_model()


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username="author", email="author@example.com", password=None)
        cls.reader = User.objects.create_user(username="reader", email="reader@example.com", password=None)
        cls.post = Post.objects.create(
            title="Тестовый пост на Django", summary="Описание", body="Пример текста для поиска", author=cls.author,
            is_published=True,
        )
        cls.draft = Post.objects.create(title="Черновик", body="Не опубликовано", author=cls.author)

    def test_home_and_about(self):
        self.assertEqual(self.client.get(reverse("blog:home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("blog:about")).status_code, 200)

    def test_post_slug_url(self):
        self.assertIn("testovyy", self.post.slug)
        self.assertEqual(self.client.get(self.post.get_absolute_url()).status_code, 200)
        self.assertContains(self.client.get(self.post.get_absolute_url()), 'rel="canonical"')

    def test_old_id_address_redirects(self):
        response = self.client.get(reverse("blog:legacy_post_detail", args=[self.post.pk]))
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.url, self.post.get_absolute_url())

    def test_search_and_draft_is_hidden(self):
        response = self.client.get(reverse("blog:post_list"), {"q": "поиска"})
        self.assertContains(response, self.post.title)
        self.assertNotContains(response, "Черновик")
        self.assertNotContains(self.client.get(reverse("blog:post_list")), "Черновик")

    def test_pagination_keeps_search(self):
        for i in range(12):
            Post.objects.create(title=f"Django пост номер {i}", body="Django пример", author=self.author, is_published=True)
        response = self.client.get(reverse("blog:post_list"), {"q": "Django", "page": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertContains(response, "q=Django")
        self.assertEqual(self.client.get(reverse("blog:post_list"), {"page": 999}).context["page_obj"].number, 3)

    def test_non_author_cannot_edit(self):
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(self.post.get_edit_url()).status_code, 403)
        self.assertEqual(self.client.get(self.post.get_delete_url()).status_code, 403)

    def test_auth_required_for_post_creation(self):
        response = self.client.get(reverse("blog:post_create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_author_can_create_and_delete(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse("blog:post_create"), {
            "title": "Создано из формы", "summary": "Коротко", "body": "Новый текст", "is_published": "on"
        })
        self.assertEqual(response.status_code, 302)
        post = Post.objects.get(title="Создано из формы")
        self.assertEqual(post.author, self.author)
        self.assertEqual(self.client.get(post.get_delete_url()).status_code, 200)
        self.assertTrue(Post.objects.filter(pk=post.pk).exists())
        self.assertEqual(self.client.post(post.get_delete_url()).status_code, 302)
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_comment_and_count(self):
        self.client.force_login(self.reader)
        response = self.client.post(self.post.get_absolute_url(), {"text": "Первый комментарий"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Comment.objects.filter(post=self.post, author=self.reader).exists())
        self.assertContains(self.client.get(self.post.get_absolute_url()), "Первый комментарий")

    def test_anonymous_cannot_comment(self):
        response = self.client.post(self.post.get_absolute_url(), {"text": "Гость"})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Comment.objects.filter(text="Гость").exists())

    def test_unique_slug(self):
        second = Post.objects.create(title=self.post.title, body="Дубль", author=self.author, is_published=True)
        self.assertNotEqual(second.slug, self.post.slug)
        self.assertEqual(self.client.get(second.get_absolute_url()).status_code, 200)

    def test_unpublished_only_owner(self):
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)
        self.client.force_login(self.author)
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 200)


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


    def test_slug_survives_title_change(self):
        post = Post.objects.create(title="Первый заголовок", body="Текст", is_published=True)
        url = post.get_absolute_url()
        post.title = "Другой заголовок"
        post.save()
        self.assertEqual(post.get_absolute_url(), url)
        self.assertContains(self.client.get(url), post.title)

    def test_search_special_characters(self):
        for i in range(6):
            Post.objects.create(title=f"Заметка {i}", summary="C++", body="Пример", is_published=True)
        response = self.client.get("/blog/", {"q": "C++"})
        self.assertContains(response, "q=C%2B%2B")
        self.assertEqual(response.context["page_obj"].paginator.count, 6)

    def test_drafts_in_profile(self):
        owner = User.objects.create_user(username="writer")
        other = User.objects.create_user(username="other")
        draft = Post.objects.create(title="Закрытая запись", author=owner, body="Текст")
        self.client.force_login(owner)
        self.assertContains(self.client.get(reverse("profile")), draft.title)
        self.client.force_login(other)
        self.assertNotContains(self.client.get(reverse("user_profile", args=[owner.username])), draft.title)

    def test_demo_can_run_twice(self):
        from django.core.management import call_command
        from io import StringIO
        for _ in range(2):
            call_command("seed_blog_demo", stdout=StringIO())
        self.assertEqual(Post.objects.count(), 12)
        self.assertFalse(User.objects.get(username="demo_notes").has_usable_password())
