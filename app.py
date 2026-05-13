"""
TaskTracker - планировщик задач на Django REST API
"""

from django.db import models
from django.contrib.auth.models import User
from rest_framework import serializers, viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response


class Task(models.Model):
    STATUS_CHOICES = [
        ('todo', 'К выполнению'),
        ('in_progress', 'В процессе'),
        ('done', 'Готово'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return self.title


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer

    def get_queryset(self):
        status_filter = self.request.query_params.get('status')
        if status_filter:
            return Task.objects.filter(status=status_filter).order_by('-created_at')
        return Task.objects.all().order_by('-created_at')


@api_view(['GET'])
def task_stats(request):
    return Response({
        'total': Task.objects.count(),
        'todo': Task.objects.filter(status='todo').count(),
        'in_progress': Task.objects.filter(status='in_progress').count(),
        'done': Task.objects.filter(status='done').count(),
    })