from rest_framework import serializers
from .models import Complaint, Department


class ComplaintSerializer(serializers.ModelSerializer):
    citizen = serializers.ReadOnlyField(source='citizen.username')
    department_name = serializers.ReadOnlyField(source='department.name')

    

    class Meta:
        model = Complaint
        fields = '__all__'
        read_only_fields = ['citizen', 'department_name', 'status', 'created_at']

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'
