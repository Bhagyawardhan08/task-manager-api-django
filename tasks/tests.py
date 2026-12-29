from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Task
from .serializers import TaskSerializer


class TaskModelAndSerializerTests(TestCase):
    def test_create_task_with_defaults(self):
        serializer = TaskSerializer(data={'title': 'Write tests'})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        task = serializer.save()

        self.assertIsNotNone(task.id)
        self.assertEqual(task.title, 'Write tests')
        self.assertEqual(task.description, '')
        self.assertEqual(task.status, Task.Status.PENDING)
        self.assertIsNotNone(task.created_at)

    def test_create_task_with_all_fields(self):
        serializer = TaskSerializer(
            data={
                'title': '  Ship release  ',
                'description': 'Tag v1.0 and deploy.',
                'status': 'in_progress',
            }
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        task = serializer.save()

        self.assertEqual(task.title, 'Ship release')
        self.assertEqual(task.description, 'Tag v1.0 and deploy.')
        self.assertEqual(task.status, Task.Status.IN_PROGRESS)

    def test_rejects_empty_title(self):
        serializer = TaskSerializer(data={'title': ''})
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_rejects_whitespace_only_title(self):
        serializer = TaskSerializer(data={'title': '   \t\n  '})
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_rejects_title_exceeding_max_length(self):
        serializer = TaskSerializer(data={'title': 'a' * 201})
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_rejects_invalid_status(self):
        serializer = TaskSerializer(data={'title': 'Valid', 'status': 'archived'})
        self.assertFalse(serializer.is_valid())
        self.assertIn('status', serializer.errors)

    def test_read_only_fields_are_ignored_on_write(self):
        serializer = TaskSerializer(
            data={
                'id': 999,
                'title': 'Read-only test',
                'created_at': '2000-01-01T00:00:00Z',
            }
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        task = serializer.save()

        self.assertNotEqual(task.id, 999)
        self.assertNotEqual(task.created_at.year, 2000)

    def test_model_clean_rejects_whitespace_only_title(self):
        task = Task(title='   ')
        with self.assertRaises(ValidationError) as ctx:
            task.full_clean()
        self.assertIn('title', ctx.exception.message_dict)


class TaskAPITests(APITestCase):
    def setUp(self):
        self.list_url = reverse('task-list-create')
        self.task = Task.objects.create(
            title='Initial task',
            description='Created in setUp',
            status=Task.Status.PENDING,
        )
        self.detail_url = reverse('task-detail', kwargs={'pk': self.task.pk})
        self.missing_url = reverse('task-detail', kwargs={'pk': 99999})

    def test_create_task_returns_201(self):
        payload = {
            'title': 'New task',
            'description': 'Details here',
            'status': 'in_progress',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New task')
        self.assertEqual(response.data['description'], 'Details here')
        self.assertEqual(response.data['status'], 'in_progress')
        self.assertIn('id', response.data)
        self.assertIn('created_at', response.data)
        self.assertEqual(Task.objects.count(), 2)

    def test_create_task_invalid_payload_returns_400(self):
        response = self.client.post(
            self.list_url, {'title': '   ', 'status': 'bad'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertIn('status', response.data)

    def test_list_tasks_returns_200(self):
        Task.objects.create(title='Second task')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_retrieve_task_returns_200(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.task.id)
        self.assertEqual(response.data['title'], 'Initial task')

    def test_retrieve_missing_task_returns_404_json(self):
        response = self.client.get(self.missing_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {'detail': 'Task with id 99999 not found.'})

    def test_put_update_task_returns_200(self):
        payload = {
            'title': 'Updated task',
            'description': 'Replaced',
            'status': 'completed',
        }
        response = self.client.put(self.detail_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Updated task')
        self.assertEqual(self.task.description, 'Replaced')
        self.assertEqual(self.task.status, Task.Status.COMPLETED)

    def test_put_update_missing_title_returns_400(self):
        response = self.client.put(
            self.detail_url, {'description': 'No title'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)

    def test_put_missing_task_returns_404_json(self):
        response = self.client.put(
            self.missing_url, {'title': 'Updated'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {'detail': 'Task with id 99999 not found.'})

    def test_patch_update_task_returns_200(self):
        response = self.client.patch(
            self.detail_url, {'status': 'in_progress'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Initial task')
        self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)

    def test_patch_invalid_status_returns_400(self):
        response = self.client.patch(
            self.detail_url, {'status': 'unknown'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('status', response.data)

    def test_patch_missing_task_returns_404_json(self):
        response = self.client.patch(
            self.missing_url, {'status': 'completed'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {'detail': 'Task with id 99999 not found.'})

    def test_delete_task_returns_204(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_delete_missing_task_returns_404_json(self):
        response = self.client.delete(self.missing_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {'detail': 'Task with id 99999 not found.'})

    def test_create_task_missing_title_returns_400_json(self):
        response = self.client.post(
            self.list_url, {'description': 'Missing title'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('title', response.data)

    def test_create_task_null_title_returns_400_json(self):
        response = self.client.post(
            self.list_url, {'title': None}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('title', response.data)

    def test_create_task_empty_status_returns_400_json(self):
        response = self.client.post(
            self.list_url, {'title': 'Valid title', 'status': ''}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('status', response.data)

    def test_create_task_malformed_json_returns_400_json(self):
        response = self.client.post(
            self.list_url,
            data='{invalid json',
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('detail', response.data)

    def test_put_empty_title_returns_400_json(self):
        response = self.client.put(
            self.detail_url, {'title': '   ', 'status': 'pending'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('title', response.data)

    def test_patch_empty_title_returns_400_json(self):
        response = self.client.patch(
            self.detail_url, {'title': '   '}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('title', response.data)

    def test_missing_task_error_is_json(self):
        response = self.client.get(self.missing_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(response.data, {'detail': 'Task with id 99999 not found.'})

    def test_disallowed_method_on_list_returns_405_json(self):
        response = self.client.delete(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('detail', response.data)
