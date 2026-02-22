from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Task, User
from .serializers import TaskSerializer, TaskUpdateSerializer, TaskReportSerializer

class IsAdminOrSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [User.ADMIN, User.SUPER_ADMIN]

class TaskListAPIView(generics.ListAPIView):
    serializer_class = TaskSerializer
    
    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user)

class TaskUpdateAPIView(generics.UpdateAPIView):
    serializer_class = TaskUpdateSerializer
    queryset = Task.objects.all()
    
    def get_queryset(self):
        # Users can only update their own tasks
        return Task.objects.filter(assigned_to=self.request.user)

    def perform_update(self, serializer):
        serializer.save()

class TaskReportAPIView(generics.RetrieveAPIView):
    serializer_class = TaskReportSerializer
    queryset = Task.objects.all()
    permission_classes = [IsAdminOrSuperAdmin]
    
    def get_queryset(self):
        # Only completed tasks have reports
        return Task.objects.filter(status=Task.COMPLETED)
