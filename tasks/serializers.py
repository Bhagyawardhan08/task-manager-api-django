from rest_framework import serializers

from .models import Task

INVALID_STATUS_MESSAGE = (
    'Invalid status. Allowed values are: '
    + ', '.join(Task.Status.values)
    + '.'
)
BLANK_TITLE_MESSAGE = 'Title cannot be empty or whitespace-only.'


class TaskSerializer(serializers.ModelSerializer):
    """Serializes Task instances and enforces strict title and status validation."""

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'title': {
                'error_messages': {
                    'blank': BLANK_TITLE_MESSAGE,
                },
            },
            'status': {
                'error_messages': {
                    'invalid_choice': INVALID_STATUS_MESSAGE,
                },
            },
        }

    def validate_title(self, value):
        """Trim surrounding whitespace and reject blank titles."""
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError(BLANK_TITLE_MESSAGE)
        return cleaned

    def validate_status(self, value):
        """Ensure status matches one of the allowed Task.Status choices."""
        if value not in Task.Status.values:
            raise serializers.ValidationError(INVALID_STATUS_MESSAGE)
        return value
