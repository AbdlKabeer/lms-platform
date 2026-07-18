from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Case, When, F, Value,Sum
from django.db import models
from django.utils import timezone
from datetime import timedelta
from account.models import User
from utils.prediction_model.student_performance import new_make_prediction
from content.models import Content, Course, Download, Enrollment, Material, QuizAttempt, Schedule, UserVideoProgress, Video
from student.serializers import StudentEngagementPerformancePredictionSerializer
from utils.permission_classes import IsSchoolAdmin, IsTutor, IsTutorOrAdmin
from utils.predictive_model.student_performance import make_prediction
from utils.response.response_format import success_response, bad_request_response,internal_server_error_response
from django.db.models import Q

class AllStudentTutorView(generics.GenericAPIView):
    permission_classes = [IsTutorOrAdmin]
    def get(self, request):
        search_query = request.GET.get('search', '')  # Get search query parameter

        if request.user.app_level_role == 'tutor':
            tutor_courses = Course.objects.filter(instructor=request.user)

            # Get all users that are enrolled in those courses
            queryset = User.objects.filter(
                app_level_role='student',
                enrollments__courses__in=tutor_courses
            ).distinct()
        else:
            queryset = User.objects.filter(app_level_role='student')

        # If a search query is provided, apply filters on email, first_name, or last_name
        if search_query:
            queryset = queryset.filter(
                Q(email__icontains=search_query) |
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query)
            )

        # Order the results by creation date (descending)
        queryset = queryset.order_by('-created_at')

        # Serialize the data
        students = [val.get_serialized_data(isStaff=True) for val in queryset]
        
        # Return the filtered and serialized data
        return success_response(data=students)


class GetStudentOverviewView(generics.GenericAPIView):
    permission_classes = [IsTutorOrAdmin]
    def get(self, request):
        #  get total count of user with app_level_role == student and total active student and total inactive student using a single query
        # Assuming your model is named User

        if request.user.app_level_role == 'tutor':
            tutor_courses = Course.objects.filter(instructor=request.user)

            # Get all users that are enrolled in those courses
            queryset = User.objects.filter(
                app_level_role='student',
                enrollments__courses__in=tutor_courses
            ).distinct()
        else:
            queryset = User.objects.filter(app_level_role='student')



        total_counts = queryset.aggregate(
            total_students=Count('id'),
            active_students=Sum(Case(
                When(is_active=True, then=Value(1)),
                default=Value(0),
                output_field=models.IntegerField(),
            )),
            inactive_students=Sum(Case(
                When(is_active=False, then=Value(1)),
                default=Value(0),
                output_field=models.IntegerField(),
            ))
        )
        return success_response(data=total_counts)
        


class GetSingleStudent(generics.GenericAPIView):
    permission_classes = [IsTutorOrAdmin]
    def get(self, request, student_id):
        try:
            student = User.objects.get(id=student_id)
            return success_response(data=student.get_serialized_data(request))
        except:
            return bad_request_response(message="Invalid student")
        

class GetTutorDashboardOverview1(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]
    
    def get(self, request):
        current_date = timezone.now()
        first_day_of_month = current_date.replace(day=1)

        # Using conditional aggregation with 'Case' and 'When' instead of 'filter' with 'Count'
        user_overview = User.objects.filter(app_level_role='student').aggregate(
            total_students=Count('id'),
            active_students=Sum(Case(
                When(is_active=True, then=Value(1)),
                default=Value(0),
                output_field=models.IntegerField(),
            )),
            inactive_students=Sum(Case(
                When(is_active=False, then=Value(1)),
                default=Value(0),
                output_field=models.IntegerField(),
            )),
            # New students in the current month
            new_students=Sum(Case(
                When(created_at__gte=first_day_of_month, then=Value(1)),
                default=Value(0),
                output_field=models.IntegerField(),
            )),
        )

        overall_average_cgpa_for_all_students = User.calculate_overall_average_cgpa_for_all_students()

        quiz_performance = QuizAttempt.get_overall_quiz_performance_percentage()
        video_count = Video.objects.count()

        material_count = Material.objects.count()

        response = {}
        response.update(user_overview)
        response['video_count'] = video_count
        response['material_count'] = material_count
        response['average_cgpa'] = round(overall_average_cgpa_for_all_students,2)
        response['quiz_performance'] = round(quiz_performance,2)

        return success_response(data=response)
    

class GetStudentRegistrationTrend(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]
    
    def get(self, request):
        current_date = timezone.now()
        current_year = current_date.year
        
        # We want to gather data for the last 6 months
        months_data = []
        
        # Iterate through the last 6 months
        for month_offset in range(6):
            # Calculate the first day and last day of the current month in the loop
            first_day_of_month = (current_date - timedelta(days=month_offset * 30)).replace(day=1)
            last_day_of_month = (first_day_of_month + timedelta(days=31)).replace(day=1) - timedelta(days=1)
            
            # Get the count of students who registered in the month
            student_count = User.objects.filter(
                app_level_role='student',
                created_at__gte=first_day_of_month,
                created_at__lte=last_day_of_month
            ).count()
            
            # Store the result for the month
            month_name = first_day_of_month.strftime('%b')  # Month abbreviation, e.g., Jan, Feb
            months_data.append({
                'month': month_name,
                'students': student_count
            })
        
        # Calculate growth for each month (compared to the previous month)
        for i in range(1, len(months_data)):
            previous_month_students = months_data[i - 1]['students']
            current_month_students = months_data[i]['students']
            
            # Avoid division by zero: If previous_month_students is 0, set growth to 0
            if previous_month_students == 0:
                growth_percentage = 0
            else:
                growth_percentage = ((current_month_students - previous_month_students) / previous_month_students) * 100
            
            months_data[i]['growth'] = round(growth_percentage, 2)
        
        # The first month won't have growth, so set it to 0
        months_data[0]['growth'] = 0

        return success_response(data=months_data)
    



class TopQuizPerformers(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Annotate the QuizAttempt with the calculated percentage score
        top_performers = QuizAttempt.objects.annotate(
            score_percentage=models.ExpressionWrapper(
                F('score') * 100.0 / F('question_count'), 
                output_field=models.FloatField()
            )
        ).values(
            'user__first_name', 
            'user__last_name', 
            # 'user__department',  # Assuming 'department' is a field in User model
            'score_percentage'
        ).order_by('-score_percentage')[:5]
        
        # Format the data to return as the top performers list
        performers_data = []
        for performer in top_performers:
            performers_data.append({
                'name': f"{performer['user__first_name']} {performer['user__last_name']}",
                # 'department': performer['user__department'],  
                'score': round(performer['score_percentage'], 2)
            })
        
        return success_response(data=performers_data)
    
    


class CourseScheduleAnalyticsView(generics.GenericAPIView):

    permission_classes = [IsSchoolAdmin] 

    def get(self,request):
        # Get all courses with their schedules and instructors
        courses_data = []
        
        courses = Course.objects.all().select_related('instructor').prefetch_related('schedules')
        
        for course in courses:
            instructor_name = f"{course.instructor.first_name} {course.instructor.last_name}" if course.instructor else "Unassigned"
            
            schedules = []
            for schedule in course.schedules.all():
                schedules.append({
                    "day_of_week": schedule.get_day_of_week_display(),
                    "start_time": schedule.start_time.strftime("%H:%M"),
                    "end_time": schedule.end_time.strftime("%H:%M"),
                })
            
            courses_data.append({
                "id": str(course.id),
                "title": course.title,
                "code": course.code,
                "units": course.units,
                "instructor": instructor_name,
                "schedules": schedules,
            })
        
        # Get analytics data
        total_courses = Course.objects.count()
        courses_with_instructors = Course.objects.exclude(instructor__isnull=True).count()
        instructors_count = Course.objects.values('instructor').exclude(instructor__isnull=True).distinct().count()
        avg_units = Course.objects.aggregate(avg_units=models.Avg('units'))['avg_units'] or 0
        
        # Get courses per day analytics
        day_distribution = {}
        for day_code, day_name in Schedule.DAY_CHOICES:
            count = Schedule.objects.filter(day_of_week=day_code).count()
            day_distribution[day_name] = count
        
        # Return combined data
        return success_response(data={
            'courses': courses_data,
            'analytics': {
                'total_courses': total_courses,
                'assigned_courses': courses_with_instructors,
                'unassigned_courses': total_courses - courses_with_instructors,
                'instructor_count': instructors_count,
                'average_units': round(avg_units, 1),
                'day_distribution': day_distribution,
            }
        })


class StudentPredictPerormance(generics.GenericAPIView):
    # serializer_class = StudentEngagementPerformancePredictionSerializer
    permission_classes = [IsAuthenticated]

    def get_materials_for_enrolled_courses(self,user):
        enrollment = Enrollment.objects.filter(user=user).first()
        
        if enrollment:
            materials = Material.objects.filter(course__in=enrollment.courses.all()).order_by('-created_at')
            return materials
        else:
            return Material.objects.none()
        
    def get_videos_for_enrolled_courses(self,user):
        # Get the courses the user is enrolled in
        enrollment = Enrollment.objects.filter(user=user).first()
        
        if enrollment:
            # Get all videos related to the user's enrolled courses
            videos = Video.objects.filter(course__in=enrollment.courses.all()).order_by('-created_at')
            return videos
        else:
            # Return an empty queryset if the user is not enrolled in any courses
            return Video.objects.none()

    def get(self ,request):
        response = {}
        ethnicity = request.user.ethnicity
        response['ethnicity'] = ethnicity
        response['gender'] = request.user.gender
        response['income'] = 'No income'
        response['internet_access'] = 'Yes' if UserVideoProgress.objects.filter( user=request.user).exists() else 'No'
        # response['quiz_completion'] = 'Yes' if QuizAttempt.objects.filter( user=request.user).first() else 'No' 
        total_units = sum([v.units for v in Enrollment.objects.filter(user=request.user).first().courses.all()])
        response['last_session_course_unit'] = total_units
        attempted_quiz = QuizAttempt.objects.filter( user=request.user)

        total_point = 0
        for quiz in attempted_quiz:
            total_point += quiz.get_grade()
        response['weighted_grade_point'] = int(total_point)
        # response['weighted_grade_point'] = float(cgpa)

        download = Download.objects.filter(user=request.user).count()
        materials = self.get_materials_for_enrolled_courses(request.user).count()

        videos = self.get_videos_for_enrolled_courses(request.user).count()

        progress = UserVideoProgress.objects.filter(user=request.user).count()

        if download < 1 and progress < 1:
            response['prediction'] =  round(0,2) 
            return success_response(data=response)

        #! USE VIDEO FOR LIVE SESSION TO BE CHANGED LATER
        response['live_class'] = int((progress / videos) * 100)



        # find the percentage of materials downloaded
        response['content_engagement'] = int(((download + progress) / (materials + videos)) * 100)

        try:
            # prediction = make_prediction(response, request.user)
            prediction = new_make_prediction(response)
            response['prediction'] =  round(prediction[0],2) if prediction else 0
            return success_response(data=response)
        except Exception as e:
            print(e)
            return internal_server_error_response()
        


class StudentPredictPerormance1(generics.GenericAPIView):
    serializer_class = StudentEngagementPerformancePredictionSerializer
    permission_classes = [IsAuthenticated]

    def post(self ,request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            prediction = make_prediction(serializer.validated_data, request.user)
            return success_response(data=prediction)
        except Exception as e:
            print(e)
            return internal_server_error_response()
        


class GetTutorDashboardOverview(generics.GenericAPIView):
    permission_classes = [IsTutor]
    
    def get(self,request):

        auth_user = request.user

        response = {}
        if auth_user.courses:
            course = auth_user.courses.first()
            enrolled_count = Enrollment.objects.filter(courses=course).select_related('user')
            response['registered_student_count'] = enrolled_count.count()
            response['active_student_count'] = enrolled_count.filter(user__is_active=True).count()
            # get the total materials uploaded
            response['total_materials_uploaded'] = Material.objects.filter(course=course).count()
            # get total content uploaded
            response['total_content_uploaded'] = Video.objects.filter(course=course).count()
        return success_response(data=response)
    



class QuizGradeDistributionView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        auth_user = request.user
        response = QuizAttempt.get_quiz_analytics(auth_user)
        return success_response(data=response)
    

class TutorQuizGradeDistributionView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return success_response(data=self.get_quiz_analytics_all(request))
        


    def get_quiz_analytics_all(self,request):

        courses = Course.objects.filter(instructor=request.user)
        quiz_attempts = QuizAttempt.objects.filter(course__in=courses)
        total_quizzes = quiz_attempts.count()
        
        # Average score
        average_score = quiz_attempts.aggregate(models.Avg('score'))['score__avg'] or 0
        
        # Grade distribution
        grade_distribution = {
            'A': quiz_attempts.filter(score__gte=0.7 * models.F('question_count')).count(),
            'B': quiz_attempts.filter(
                score__gte=0.6 * models.F('question_count'),
                score__lt=0.7 * models.F('question_count')
            ).count(),
            'C': quiz_attempts.filter(
                score__gte=0.5 * models.F('question_count'),
                score__lt=0.6 * models.F('question_count')
            ).count(),
            'D': quiz_attempts.filter(
                score__gte=0.4 * models.F('question_count'),
                score__lt=0.5 * models.F('question_count')
            ).count(),
            'F': quiz_attempts.filter(score__lt=0.4 * models.F('question_count')).count(),
        }
        
        # Quiz performance over time
        quiz_performance = quiz_attempts.annotate(
            quiz_title=models.F('course__code'),
            score_percentage=models.ExpressionWrapper(
                models.F('score') * 100.0 / models.F('question_count'), 
                output_field=models.FloatField()
            )
        ).values(
            'quiz_title', 
            'score_percentage', 
            'created_at'
        ).order_by('created_at')

        color = {
            'A':'#10B981',
            'B':'#3B82F6',
            'C':'#F59E0B',
            'D':'#EF4444',
            'F':'#6B7280',
        }
        new_grade_distribution = []
        for ket, val in grade_distribution.items():
            new_grade_distribution.append({
                'grade': ket,
                'count': val,
                'color': color.get(ket)
            })
        new_performance = []
        for item in list(quiz_performance):
            new_performance.append({
                'course': item['quiz_title'],
                'good': item['score_percentage'],
                'bad': 100 - item['score_percentage']
                })
        return {
            'totalQuizzesTaken': total_quizzes,
            'averageScore': average_score * 100.0 / quiz_attempts.first().question_count if quiz_attempts.exists() else 0,
            'gradeDistribution': new_grade_distribution,
            'quizPerformance': new_performance
        }
 
