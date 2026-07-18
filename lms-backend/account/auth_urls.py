from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from account.views import AccountRegistrationView , AccountAuthenticationView

urlpatterns = [

    path('signup', AccountRegistrationView.as_view()),
    path('signin', AccountAuthenticationView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh')
]
