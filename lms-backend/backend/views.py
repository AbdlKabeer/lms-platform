
from requests import Response
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q,Count
from account.models import User
from content.models import Course, Quiz, QuizAttempt, QuizQuestion
from content.serializers import CourseSerializer, DisplayCourseSerializer, QuizAnswerSerializer, QuizSerializer
from utils.permission_classes import IsSchoolAdmin, IsTutor
from utils.response.response_format import success_response,bad_request_response

class AdminCourseCreateView(generics.ListCreateAPIView):
    permission_classes = [IsSchoolAdmin]  # Only authenticated users can create courses
    serializer_class = CourseSerializer
    queryset = Course.objects.all().order_by('-created_at')

    # def perform_create(self, serializer):
    #     serializer.save(instructor=self.request.user)


    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '')
        queryset = self.get_queryset() 
        
        # If a search query is provided, apply filters on email, first_name, or last_name
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query)
            )

        # Order the results by creation date (descending)
        queryset = queryset.order_by('-created_at')
        serializer = DisplayCourseSerializer(queryset, many=True)
        return success_response(data=serializer.data) 
    


class AdminCourseDeleteView(generics.DestroyAPIView):
    permission_classes = [IsSchoolAdmin]  # Only authenticated users can create courses
    serializer_class = CourseSerializer
    queryset = Course.objects.all().order_by('-created_at')

    # def perform_create(self, serializer):
    #     serializer.save(instructor=self.request.user)

    def delete(self, request, *args, **kwargs):
        course_id = kwargs.get('course_id')
        try:
            course = Course.objects.get(id=course_id)
            course.delete()
            return success_response(message="Course deleted successfully")
        except Course.DoesNotExist:
            return bad_request_response(message="Course not found")

 
    


class AdminCourseOverviewView(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin] 

    def get(self, request, *args, **kwargs):
        response = dict(
            total_courses=Course.objects.count(),
        )
        return success_response(data=response) 
    


class UsersWithoutCoursesView(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]

    def get(self, request, *args, **kwargs):
        # Get all users who have not been assigned any courses
        users_without_courses = User.objects.filter(app_level_role='tutor').annotate(course_count=Count('enrollments')).filter(course_count=0)

        # Serialize the data to return
        users_data = [{"id": user.id, "first_name": user.first_name, "last_name": user.last_name, "email": user.email} for user in users_without_courses]

        return success_response(data=users_data) 
    



class CoursesWithoutUsersView(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]
    serializer_class = CourseSerializer

    def get(self, request, *args, **kwargs):
        # Get all users who have not been assigned any courses
        users_without_courses = Course.objects.filter(instructor=None).order_by('-created_at')

        # Serialize the data to return

        return success_response(data=self.serializer_class(users_without_courses,many=True).data) 
    


class TutorCoursesWithoutUsersView(generics.GenericAPIView):
    permission_classes = [IsTutor]
    serializer_class = CourseSerializer

    def get(self, request, *args, **kwargs):

        response = [ val.get_serialized_data(is_tutor=True) for val in Course.objects.filter(instructor=request.user)]

        return success_response(data=response) 
    




  

class QuizCreateView(generics.ListCreateAPIView):
    permission_classes = [IsTutor]  # Ensure that only authenticated users can create quizzes
    serializer_class = QuizSerializer
    queryset = Quiz.objects.all()


    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

    def get(self, request, *args, **kwargs):
        queryset = Quiz.objects.filter(instructor=request.user).order_by('-created_at')
        serializer = self.serializer_class(queryset,many=True)
        return success_response(data=serializer.data) 
    
    def create(self, request, *args, **kwargs):
        serializer:QuizSerializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        course:Course = serializer.validated_data['course']
        if course.has_quiz:
            return bad_request_response(
                message="Course already has a quiz"
            )
        self.perform_create(serializer)
        course.has_quiz = True
        course.save()
        quiz_data = serializer.data
        return success_response(data=quiz_data, message="Quiz created successfully", status_code=201)

class QuizUpdateView(generics.GenericAPIView):
    permission_classes = [IsTutor]
    
    def get_quiz(self, quiz_id):
        try:
            quiz = Quiz.objects.get(id=quiz_id)
            return quiz
        except Quiz.DoesNotExist:
            return ("Quiz not found")
        
    def get(self,request, quiz_id):
        quiz = self.get_quiz(quiz_id)
        serializer = QuizSerializer(quiz)
        return success_response(data=serializer.data)


    def put(self, request, quiz_id):
        """ Update quiz title, description, and its questions """
        quiz = self.get_quiz(quiz_id)

        # Ensure that only authorized users (e.g., tutors) can update
        if request.user.app_level_role != 'tutor':
            return bad_request_response(message="You do not have permission to update this quiz.")

        serializer = QuizSerializer(quiz, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(serializer.data)


    def delete(self,request,quiz_id):
        quiz = self.get_quiz(quiz_id)
        course = quiz.course
        course.has_quiz = False
        course.save()
        quiz.delete()
        return success_response(message="Quiz deleted successfully",status_code=200)





class FetchQuizForAttempyView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_quiz(self, quiz_id):
        try:
            quiz = Quiz.objects.get(id=quiz_id)
            return quiz
        except Quiz.DoesNotExist:
            return ("Quiz not found")
        
    def get(self,request, quiz_id):
        quiz = self.get_quiz(quiz_id)
        data_object = QuizSerializer(quiz).data
        if not request.user.app_level_role in ['tutor','admin']:
            has_taken_test = QuizAttempt.objects.filter(
                user=request.user,
                course=quiz.course
            ).first()
            data_object['has_taken_test'] = True if has_taken_test else False

        # remove answer from serialized data
        questions = []
        for question in data_object['questions']:
            copy_object = question.copy()
            try:
                del copy_object['correct_answer']
                questions.append(copy_object)
            except Exception as e:
                print(e)
                continue

        data_object['questions'] = questions


        
        return success_response(data=data_object)




class SubmitQuizForMarkingView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = QuizAnswerSerializer
    
    def get_quiz(self, quiz_id):
        try:
            quiz = Quiz.objects.get(id=quiz_id)
            return quiz
        except Quiz.DoesNotExist:
            return ("Quiz not found")
        
    def post(self,request, quiz_id):
        request_data = request.data
        quiz = self.get_quiz(quiz_id)
        answers = request_data.get("answers")
        if not answers:
            return bad_request_response(message="Please provide answers")
        
        if not isinstance(answers,dict):
            return bad_request_response(message="Answers should be in dictionary format")
        
        has_taken_test = QuizAttempt.objects.filter(
            user=request.user,
            course=quiz.course
        ).first()


        if has_taken_test:
            return bad_request_response(
                message="You have already taken this quiz."
            )

        quiz_questions = QuizQuestion.objects.filter(quiz=quiz)
        point = 0
        total_point = quiz_questions.count()
        for question in quiz_questions:
            if str(question.id) in answers:
                answer = answers.get(str(question.id))
                if answer and answer == question.correct_answer:
                    point += 1
                del answers[str(question.id)]


        quiz_attempt , created = QuizAttempt.objects.get_or_create(
            user=request.user,
            course=quiz.course
        )
        quiz_attempt.score = point
        quiz_attempt.question_count = total_point
        quiz_attempt.save()

        return success_response(
            data=quiz_attempt.get_serialized_data(),
            message="Quiz marked. Your score is "+ str(point) +"/"+ str(total_point)
        )

