from django.urls import path

from account.views import UserProfileView
from content.views import UserMaterialDownloadOverviewView, UserProgressOverviewView
from student.views import AllStudentTutorView, GetSingleStudent, GetStudentOverviewView

urlpatterns = [

    path('', AllStudentTutorView.as_view()),
    path('overview', GetStudentOverviewView.as_view()),
    path('<student_id>', GetSingleStudent.as_view()),
    path('<student_id>/analytics', GetSingleStudent.as_view()),
    path('<student_id>/progress/analytics', UserProgressOverviewView.as_view()),
    path('<student_id>/materials/progress/analytics', UserMaterialDownloadOverviewView.as_view()),
]
