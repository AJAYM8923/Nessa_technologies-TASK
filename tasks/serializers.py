from rest_framework import serializers
from .models import Task, User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'role']

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'assigned_to', 'assigned_to_name', 
            'due_date', 'status', 'completion_report', 'worked_hours', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'created_by']

class TaskUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['status', 'completion_report', 'worked_hours']

    def validate(self, data):
        status = data.get('status')
        if status == Task.COMPLETED:
            if not data.get('completion_report'):
                raise serializers.ValidationError({"completion_report": "Completion report is required when marking as completed."})
            if not data.get('worked_hours'):
                raise serializers.ValidationError({"worked_hours": "Worked hours are required when marking as completed."})
        return data

class TaskReportSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'assigned_to_name', 'completion_report', 'worked_hours', 'status']
