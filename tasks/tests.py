from django.test import Client, TestCase
from django.urls import reverse

from .models import Todo


class TodoTests(TestCase):
    def setUp(self):
        self.task = Todo.objects.create(title="Buy milk", description="Two litres")
        self.other = Todo.objects.create(title="Call the bank")

    def url(self, name, task=None):
        return reverse(f"tasks:{name}", args=[task.pk] if task else [])

    # Activities 2 and 3
    def test_model_defaults_and_order(self):
        self.assertEqual(str(self.task), "Buy milk")
        self.assertFalse(self.task.completed)
        self.assertIsNotNone(self.task.created_at)
        self.assertEqual(list(Todo.objects.all()), [self.other, self.task])

    def test_list_and_detail(self):
        self.assertContains(self.client.get(self.url("list")), "Call the bank")
        self.assertContains(self.client.get(self.url("detail", self.task)), "Two litres")

    def test_empty_list_message(self):
        Todo.objects.all().delete()
        self.assertContains(self.client.get(self.url("list")), "There are no tasks yet")

    def test_missing_task_returns_404(self):
        for name in ("detail", "update", "delete"):
            url = reverse(f"tasks:{name}", args=[999999])
            self.assertEqual(self.client.get(url).status_code, 404)

    # Activity 4
    def test_create_without_description(self):
        response = self.client.post(self.url("create"), {"title": "Pay rent"})
        task = Todo.objects.get(title="Pay rent")
        self.assertRedirects(response, self.url("detail", task))
        self.assertEqual(task.description, "")

    def test_invalid_titles_are_rejected_and_values_kept(self):
        for title in ("", "     ", "x" * 151):
            response = self.client.post(
                self.url("create"), {"title": title, "description": "Keep this text"}
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn("title", response.context["form"].errors)
            self.assertContains(response, "Keep this text")
        self.assertEqual(Todo.objects.count(), 2)

    def test_title_of_150_characters_is_accepted(self):
        self.client.post(self.url("create"), {"title": "x" * 150})
        self.assertTrue(Todo.objects.filter(title="x" * 150).exists())

    def test_created_at_cannot_be_submitted(self):
        before = self.task.created_at
        self.client.post(
            self.url("update", self.task),
            {"title": "Buy milk", "created_at": "2000-01-01 00:00"},
        )
        self.task.refresh_from_db()
        self.assertEqual(self.task.created_at, before)

    def test_post_without_csrf_token_is_refused(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url("create"), {"title": "A"}).status_code, 403)
        self.assertEqual(client.post(self.url("delete", self.task)).status_code, 403)
        self.assertEqual(Todo.objects.count(), 2)

    # Activity 5
    def test_update_form_shows_current_values(self):
        response = self.client.get(self.url("update", self.task))
        self.assertContains(response, 'value="Buy milk"')
        self.assertContains(response, "Two litres")

    def test_update_keeps_primary_key_and_adds_no_record(self):
        url = self.url("update", self.task)
        self.client.post(url, {"title": "Buy bread", "description": "", "completed": "on"})
        updated = Todo.objects.get(pk=self.task.pk)
        self.assertEqual((updated.title, updated.completed), ("Buy bread", True))
        self.client.post(url, {"title": "Buy bread"})
        self.assertFalse(Todo.objects.get(pk=self.task.pk).completed)
        self.assertEqual(Todo.objects.count(), 2)

    # Activity 6
    def test_delete_get_only_asks_for_confirmation(self):
        self.assertContains(self.client.get(self.url("delete", self.task)), "Buy milk")
        self.assertEqual(Todo.objects.count(), 2)

    def test_delete_post_removes_only_the_selected_task(self):
        response = self.client.post(self.url("delete", self.task))
        self.assertRedirects(response, self.url("list"))
        self.assertEqual(list(Todo.objects.all()), [self.other])
        self.assertEqual(self.client.get(self.url("detail", self.task)).status_code, 404)
