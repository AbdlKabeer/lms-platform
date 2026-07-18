from django.urls import path

from account.views import CourseCalenderView, CourseRegistrationView, GetMyEngagementOverview, PasswordResetView, ProfileImageUploadView, TutorGetCourseWithoutQuizView, UserProfileView

urlpatterns = [

    path('', UserProfileView.as_view()),
    path('upload-profile-image', ProfileImageUploadView.as_view()),
    path('overview', GetMyEngagementOverview.as_view()),
    # add password reset url
    path('reset-password', PasswordResetView.as_view(), name='PasswordResetView'),


    path('course/registration', CourseRegistrationView.as_view(), name='CourseRegistrationView'),
    path('calender', CourseCalenderView.as_view(), name='CourseCalenderView'),

    path('courses-without-quiz', TutorGetCourseWithoutQuizView.as_view(), name='TutorGetCourseWithoutQuizView'),

]
