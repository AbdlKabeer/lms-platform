from rest_framework import generics
from rest_framework.permissions import IsAuthenticated , IsAuthenticatedOrReadOnly
from django.db.models import Count
from django.core.exceptions import PermissionDenied 
from django.db.models.functions import TruncDay,TruncMonth
from django.utils import timezone
from account.models import User
from datetime import timedelta
from content.models import Course, Material, UserVideoProgress, Video
from content.serializers import CreateNewLecturerSerializer, MaterialSerializer, UserVideoProgressSerializer, VideoSerializer
from utils.permission_classes import IsTutor
from utils.response.response_format import success_response, bad_request_response
from django.db.models import Q

from utils.permission_classes import IsSchoolAdmin

# Create your views here.




class AllLecturersView(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]
    def get(self, request):
        search_query = request.GET.get('search', '')  # Get search query parameter

        # Base queryset - filter by role 'student'
        queryset = User.objects.filter(app_level_role='tutor')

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
        students = [val.get_serialized_data() for val in queryset]
        
        # Return the filtered and serialized data
        return success_response(data=students)




class LecturersOverviewView(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]
    def get(self, request):
        queryset = User.objects.filter(app_level_role='tutor')

        response = dict(
            total_tutors = queryset.count(),
        )
        
        return success_response(data=response)





class CreateNewLecturerView(generics.GenericAPIView):
    permission_classes = [IsSchoolAdmin]
    serializer_class = CreateNewLecturerSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        first_name = serializer.validated_data['first_name']
        last_name = serializer.validated_data['last_name']

        # validate if email already exists
        if User.objects.filter(email=email).exists():
            return bad_request_response(message="Email already exists")
        
        course = request.data.get('course')
        course_obj = None
        if course:
            try:
                course_obj = Course.objects.get(id=course)
            except:
                return bad_request_response(message="Invalid course")
            
        # create new user as tutor
        new_user = User.objects.create(
            email=email,
            first_name=first_name,
            last_name=last_name,
            app_level_role='tutor'
        )

        # set user password to be adminUser@321
        new_user.set_password('adminUser@321')
        new_user.save()

        if course_obj:
            # assign course to the new user
            course_obj.instructor = new_user
            course_obj.save()

        return success_response(
            message="New lecturer created successfully"
        ) 
  


