from rest_framework import serializers
from .models import Project

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'organization', 'name', 'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'organization', 'created_at', 'updated_at']

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Project name cannot be empty.")
        if len(value) < 3:
            raise serializers.ValidationError('Project name must be at least 3 characters long.')
        return value

    def validate(self, attrs):
        organization = self.context.get('organization')

        name= attrs.get('name')

        if organization and name:
            existing_project= Project.objects.filter(
                organization = organization,
                name__iexact = name,
            ).exclude(pk= self.instance.pk if self.instance else None).exists()
            if existing_project:
                raise serializers.ValidationError(
                    {
                        "name": ("A project already exists with same name")
                    }
                )
        return attrs
