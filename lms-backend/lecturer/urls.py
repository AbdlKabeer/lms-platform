from django.urls import path

from lecturer.views import AllLecturersView, CreateNewLecturerView, LecturersOverviewView



urlpatterns = [
    path('', AllLecturersView.as_view()),
    path('overview', LecturersOverviewView.as_view()),
    path('new', CreateNewLecturerView.as_view()), 
]
