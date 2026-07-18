from rest_framework import serializers

class StudentEngagementPerformancePredictionSerializer(serializers.Serializer):
    gender = serializers.ChoiceField(choices=['Male', 'Female', 'Other'])
    ethnicity = serializers.CharField(max_length=100)
    income = serializers.CharField(max_length=100)
    internet_access = serializers.ChoiceField(choices=['Yes', 'No'])
    quiz_completion = serializers.ChoiceField(choices=['Yes', 'No'])
    last_session_course_unit = serializers.IntegerField()
    weighted_grade_point = serializers.FloatField()