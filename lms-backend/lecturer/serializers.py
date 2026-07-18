from rest_framework import serializers

from content.models import Course




class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['title', 'code', 'units', 'description', 'instructor']

    def validate_code(self, value):
        # Example: Check if the course code is unique
        if Course.objects.filter(code=value).exists():
            raise serializers.ValidationError("Course code must be unique.")
        return value
