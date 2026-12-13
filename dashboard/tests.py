from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Homework, Notes, Todo


class BooksVillaTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice', password='Password@123')
        self.other_user = User.objects.create_user(username='bob', password='Password@123')
        self.note = Notes.objects.create(user=self.other_user, title='Secret Note', description='Private')
        self.todo = Todo.objects.create(user=self.other_user, title='Bob Todo', is_finished=False)
        self.homework = Homework.objects.create(
            user=self.other_user,
            subject='CS',
            tittle='Algorithms',
            description='Chapter 1',
            due=timezone.now(),
        )

    def test_public_pages_load(self):
        for name in ('home', 'books', 'wiki', 'dictionary', 'conversion', 'youtube'):
            res = self.client.get(reverse(name))
            self.assertEqual(res.status_code, 200)

    def test_conversion_handles_float(self):
        res = self.client.post(
            reverse('conversion'),
            {'measurement': 'length', 'measure1': 'yard', 'measure2': 'foot', 'input': '2.5'},
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, '2.5 yard = 7.5 foot')

    def test_notes_and_idor_protection(self):
        # Unauthenticated user cannot view note detail
        anon_res = self.client.get(reverse('Notes-Detail', kwargs={'pk': self.note.pk}))
        self.assertEqual(anon_res.status_code, 302)

        # Logged-in user cannot view or delete another user's note/todo/homework
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('Notes-Detail', kwargs={'pk': self.note.pk})).status_code, 404)
        self.assertEqual(self.client.get(reverse('delete-note', kwargs={'pk': self.note.pk})).status_code, 404)
        self.assertEqual(self.client.get(reverse('update-todo', kwargs={'pk': self.todo.pk})).status_code, 404)
        self.assertEqual(self.client.get(reverse('delete-homework', kwargs={'pk': self.homework.pk})).status_code, 404)

        # User can create and view own note
        create_res = self.client.post(reverse('notes'), {'title': 'My Note', 'description': 'Study Django'})
        self.assertEqual(create_res.status_code, 302)
        own_note = Notes.objects.get(user=self.user, title='My Note')
        self.assertEqual(self.client.get(reverse('Notes-Detail', kwargs={'pk': own_note.pk})).status_code, 200)
