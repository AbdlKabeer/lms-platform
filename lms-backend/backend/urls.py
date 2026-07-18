"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

from backend.views import AdminCourseCreateView, AdminCourseDeleteView, AdminCourseOverviewView, CoursesWithoutUsersView, FetchQuizForAttempyView, QuizCreateView, QuizUpdateView, SubmitQuizForMarkingView, TutorCoursesWithoutUsersView, UsersWithoutCoursesView
from student.views import CourseScheduleAnalyticsView, GetSingleStudent, GetStudentRegistrationTrend, GetTutorDashboardOverview, GetTutorDashboardOverview1, QuizGradeDistributionView, StudentPredictPerormance, TopQuizPerformers, TutorQuizGradeDistributionView


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/admin/dashboard/overview', GetTutorDashboardOverview1.as_view()),
    path('api/v1/admin/dashboard/overview/student-trend', GetStudentRegistrationTrend.as_view()),
    path('api/v1/admin/dashboard/overview/student-top-performers', TopQuizPerformers.as_view()),
    path('api/v1/admin/dashboard/overview/course-schedule-analytics', CourseScheduleAnalyticsView.as_view()),
    path('api/v1/tutor/dashboard/overview', GetTutorDashboardOverview.as_view()),
    path('api/v1/tutor/get-courses', TutorCoursesWithoutUsersView.as_view()),
    path('api/v1/tutor/get-grades', TutorQuizGradeDistributionView.as_view()), 
    path('api/v1/student/dashboard/overview/quiz', QuizGradeDistributionView.as_view()),
    path('api/v1/predict-performance', StudentPredictPerormance.as_view()),
    path('api/v1/user/<student_id>', GetSingleStudent.as_view()),
    path('api/v1/auth/', include('account.auth_urls')),
    path('api/v1/account/', include('account.urls')),
    path('api/v1/students/', include('student.urls')),
    path('api/v1/contents/', include('content.urls')),
    path('api/v1/lecturers/', include('lecturer.urls')),

    # admin course management
    path('api/v1/management/courses', AdminCourseCreateView.as_view()),
    path('api/v1/management/courses/overview', AdminCourseOverviewView.as_view()), 
    path('api/v1/management/courses/<course_id>', AdminCourseDeleteView.as_view()), 
    path('api/v1/courses_without_users', CoursesWithoutUsersView.as_view(), name='courses_without_users'),
    path('api/v1/users_without_courses', UsersWithoutCoursesView.as_view(), name='users_without_courses'),

    path('api/v1/quizzes', QuizCreateView.as_view(), name='add_quiz'),
    path('api/v1/quizzes/<quiz_id>', QuizUpdateView.as_view(), name='view_update_quiz'),
    path('api/v1/quizzes/<quiz_id>/', QuizUpdateView.as_view(), name='view_update_quiz_'),
    path('api/v1/quizzes/<quiz_id>/take-quiz', FetchQuizForAttempyView.as_view(), name='view_update_quiz_attempt'),
    path('api/v1/quizzes/<quiz_id>/submit', SubmitQuizForMarkingView.as_view(), name='view_update_quiz_attempt_submit'),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
