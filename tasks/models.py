from django.core.exceptions import ValidationError
from django.db import models


class Task(models.Model):
    """Represents a trackable task with a title, optional notes, and status."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        # Enforce status choices and non-empty titles at the database level
        # in addition to serializer and model.clean() validation.
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=['pending', 'in_progress', 'completed']),
                name='task_status_valid',
            ),
            models.CheckConstraint(
                condition=~models.Q(title=''),
                name='task_title_not_empty',
            ),
        ]

    def clean(self):
        """Reject whitespace-only titles when model validation runs."""
        super().clean()
        if not self.title or not self.title.strip():
            raise ValidationError(
                {'title': 'Title cannot be empty or whitespace-only.'}
            )

    def __str__(self):
        return self.title
