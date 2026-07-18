from rest_framework import serializers
from datetime import time
from account.models import User
from backend import settings
from .models import Course, Enrollment, Quiz, QuizQuestion, Schedule, Video, Chapter, UserVideoProgress , Material


class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chapter
        fields = ['id', 'title', 'start_time', 'end_time', 'description']


class CourseSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id', 'title', 'code']
class VideoSerializer(serializers.ModelSerializer):
    chapters = ChapterSerializer(many=True, read_only=True)
    # duration_minutes = serializers.ReadOnlyField(source='duration_minutes')
    # duration_seconds = serializers.ReadOnlyField(source='duration_seconds')
    course = CourseSimpleSerializer()

    class Meta:
        model = Video
        fields = ['id', 'title', 'description', 'video_url', 'thumbnail', 'instructor','course', 
                  'upload_date', 'is_published','duration', 'chapters', 'duration_seconds','created_at']



class UserVideoProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserVideoProgress
        fields = ['user', 'video', 'progress', 'last_watched_time', 'completed']




class MaterialSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    class Meta:
        model = Material
        fields = ['id', 'title', 'description','status', 'file','course','file_url', 'created_at']


    def get_file_url(self, obj):
        # Ensure the file exists before returning the full URL
        if obj.file:
            # Return the full URL for the file
            # This can be built from the site domain (if you're using `django.contrib.sites`)
            # or manually from a fixed base URL
            return obj.file.url  # Assuming `MEDIA_URL` is correctly set in Django settings
            # return f"{settings.MEDIA_URL}{obj.file}"  # Assuming `MEDIA_URL` is correctly set in Django settings
        return None
    
    def get_course(self, obj):
        if obj.course:
            return {
                'id':obj.course.id,
                'title':obj.course.title, 
                'code':obj.course.code,
            }
        return None
    # def get_file_url(self, obj):
    #     if obj.file:
    #         # If using cloudinary's library
    #         from cloudinary.utils import cloudinary_url
    #         url, options = cloudinary_url(obj.file.public_id)
    #         return url
    #     return None



class ContentSerializer(serializers.Serializer):
    title = serializers.CharField(required=True)
    description = serializers.CharField(required=True)
    course = serializers.CharField(required=True)
    video_url = serializers.URLField(required=True)
    is_published = serializers.BooleanField(required=True)



class EnrollmentSerializer(serializers.ModelSerializer):
    courses = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all(), many=True)

    class Meta:
        model = Enrollment
        fields = ['courses']

    def create(self, validated_data):
        # We can modify this method if needed, for example, to prevent enrolling in the same course multiple times
        courses = validated_data.pop('courses')
        enrollment = Enrollment.objects.create(user=self.context['request'].user)
        enrollment.courses.set(courses)
        enrollment.save()
        return enrollment
    

class InstructorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

class ScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Schedule
        fields = ['day_of_week', 'start_time', 'end_time']
class DisplayCourseSerializer(serializers.ModelSerializer):
    instructor = InstructorSerializer()
    schedules = ScheduleSerializer(many=True,read_only=True) 
    class Meta:
        model = Course
        fields = ['id','title', 'code', 'units', 'description', 'instructor','schedules','created_at']

    def validate_code(self, value):
        # Example: Check if the course code is unique
        if Course.objects.filter(code=value).exists():
            raise serializers.ValidationError("Course code must be unique.")
        return value
    

class ScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Schedule
        fields = ['day_of_week', 'start_time', 'end_time']
class CourseSerializer(serializers.ModelSerializer):
    schedules = ScheduleSerializer(many=True,read_only=True) 
    class Meta:
        model = Course
        fields = ["id",'title', 'code', 'units', 'description', 'instructor',"schedules",'created_at']

    def validate_code(self, value):
        # Example: Check if the course code is unique
        if Course.objects.filter(code=value).exists():
            raise serializers.ValidationError("Course code must be unique.")
        return value
    
    def create(self, validated_data):
        # Create the course instance without schedules (as it will be generated by the system)
        course = Course.objects.create(**validated_data)

        # Automatically generate schedules for the course
        self._generate_schedule(course)

        return course
    

    def _generate_schedule(self, course):
        # Example logic for automatic schedule generation
        # You can modify this logic based on your needs.
        
        # Example schedule logic: course happens on Mondays and Wednesdays, 10 AM to 12 PM
        days_of_week = ['Mon', 'Wed']  # Can be dynamic based on course type
        start_time = time(10, 0)  # 10:00 AM
        end_time = time(12, 0)  # 12:00 PM

        # Create the schedules for the course
        for day_of_week in days_of_week:
            Schedule.objects.create(
                course=course,
                day_of_week=day_of_week,
                start_time=start_time,
                end_time=end_time
            )
    


class CreateNewLecturerSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=255,required=True)
    last_name = serializers.CharField(max_length=255,required=True)
    email = serializers.EmailField(required=True)




class RegisterCourseRegistrationSerializer(serializers.Serializer):
    courses = serializers.ListField(
        child=serializers.CharField()
    )




# class QuizQuestionSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = QuizQuestion
#         fields = ['id', 'question_text', 'answer_1', 'answer_2', 'answer_3', 'answer_4', 'correct_answer']

# class QuizSerializer(serializers.ModelSerializer):
#     questions = QuizQuestionSerializer(many=True)  # Nested serializer for questions
    
#     class Meta:
#         model = Quiz
#         fields = ['id', 'title', 'description', 'questions']



#     def create(self, validated_data):
#         # Create a new Quiz object
#         questions_data = validated_data.pop('questions')
#         quiz = Quiz.objects.create(**validated_data)
        
#         # Create associated questions
#         for question_data in questions_data:
#             # Set the quiz field on the question
#             QuizQuestion.objects.create(quiz=quiz, **question_data)
        
#         return quiz
    
#     def update(self, instance, validated_data):
#         # Update the quiz title and description
#         instance.title = validated_data.get('title', instance.title)
#         instance.description = validated_data.get('description', instance.description)
#         instance.save()
        
#         # Handle the questions
#         questions_data = validated_data.get('questions', [])
#         for question_data in questions_data:
#             question_id = question_data.get('id', None)
#             if question_id:
#                 # Update existing question
#                 question = QuizQuestion.objects.get(id=question_id)
#                 for key, value in question_data.items():
#                     setattr(question, key, value)
#                 question.save()
#             else:
#                 # Create new question
#                 question_data['quiz'] = instance  # Assign to the current quiz
#                 QuizQuestion.objects.create(**question_data)
        
#         return instance
    


class QuizQuestionSerializer(serializers.ModelSerializer):
    answers = serializers.ListField(
        child=serializers.CharField(max_length=255),
        write_only=True
    )

    class Meta:
        model = QuizQuestion
        fields = ['id', 'question_text', 'answers', 'correct_answer']

    def create(self, validated_data):
        answers = validated_data.pop('answers')
        question = QuizQuestion.objects.create(**validated_data)
        question.answer_1 = answers[0]
        question.answer_2 = answers[1]
        question.answer_3 = answers[2]
        question.answer_4 = answers[3]
        question.save()
        return question

    def update(self, instance, validated_data):
        answers = validated_data.pop('answers', None)
        if answers:
            instance.answer_1 = answers[0]
            instance.answer_2 = answers[1]
            instance.answer_3 = answers[2]
            instance.answer_4 = answers[3]
        
        instance.question_text = validated_data.get('question_text', instance.question_text)
        instance.correct_answer = validated_data.get('correct_answer', instance.correct_answer)
        instance.save()
        return instance


class QuizSerializer(serializers.ModelSerializer):
    questions = QuizQuestionSerializer(many=True)  # Nested serializer for questions

    class Meta:
        model = Quiz
        fields = ['id', 'title', 'description', 'course', 'questions','created_at']

    def create(self, validated_data):
        # Get the logged-in user from the request context
        user = self.context['request'].user
        
        # Set the instructor field to the logged-in user
        validated_data['instructor'] = user
        
        # Create the quiz instance
        questions_data = validated_data.pop('questions')
        quiz = Quiz.objects.create(**validated_data)


        # Create associated questions for the quiz
        for question_data in questions_data:
            question = {
                'question_text': question_data['question_text'], 
                'answer_1': question_data['answers'][0], 
                'answer_2': question_data['answers'][1], 
                'answer_3': question_data['answers'][2], 
                'answer_4': question_data['answers'][3], 
                'correct_answer': question_data['correct_answer']
            }
            QuizQuestion.objects.create(quiz=quiz, **question)

        return quiz
    
    def update(self, instance, validated_data):
        instance.title = validated_data.get('title', instance.title)
        instance.description = validated_data.get('description', instance.description)
        instance.save()

        # delete previous options
        prev_quiz = QuizQuestion.objects.filter(quiz=instance)
        for q in prev_quiz:
            q.delete()

        questions_data = validated_data.get('questions', [])
        for question_data in questions_data:
            # Create associated questions for the quiz
            question = {
                'question_text': question_data['question_text'], 
                'answer_1': question_data['answers'][0], 
                'answer_2': question_data['answers'][1], 
                'answer_3': question_data['answers'][2], 
                'answer_4': question_data['answers'][3], 
                'correct_answer': question_data['correct_answer']
            }
            QuizQuestion.objects.create(quiz=instance, **question)
        return instance
    

    def to_representation(self, instance):
        # Get the standard representation of the object (default serialization)
        data = super().to_representation(instance)

        formatted_questions = []
        
        questions = QuizQuestion.objects.filter(quiz=instance)
        for question in questions:
            
            formatted_question = {
                'id': question.id,
                'question_text': question.question_text,
                'answers': [question.answer_1, question.answer_2, question.answer_3, question.answer_4],
                'correct_answer': question.correct_answer,
            }
            formatted_questions.append(formatted_question)

        data['questions'] = formatted_questions


        data['course'] = dict(
            id=instance.course.id,
            title=instance.course.title,
            code=instance.course.code,
        )

        return data
    




class QuizAnswerSerializer(serializers.ModelSerializer):
    answers = serializers.ListField(
        child=serializers.CharField(max_length=255),
        write_only=True
    )
