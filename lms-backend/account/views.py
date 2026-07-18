import threading
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from utils.permission_classes import IsTutor
from django.db.models.functions import TruncDay,TruncMonth
from django.utils import timezone
from django.db.models import Count
from account.models import User
from content.serializers import CourseSerializer, DisplayCourseSerializer, RegisterCourseRegistrationSerializer
from account.serializers import PasswordResetSerializer, UserProfileSerializer, UserRegisterSerializer,UserLoginSerializer
from content.models import Course, Download, Enrollment, UserVideoProgress
from utils.response.response_format import bad_request_response, success_response, internal_server_error_response
from utils.login_manager import LoginManager
from django.contrib.auth import authenticate
from utils.tokens import TokenManager
from rest_framework.parsers import MultiPartParser, FormParser

# Create your views here.

class AccountRegistrationView(generics.GenericAPIView):
    serializer_class = UserRegisterSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)


        
        #  get the email and validate it 
        email = serializer.validated_data['email'].lower()
        if User.objects.filter(email=email).exists():
            return bad_request_response(message="Email already exists")
        
        

        
        
        password = serializer.validated_data['password']
        confirm_password = serializer.validated_data['confirm_password']


        # validate password to be more than or equal to 8 characters
        if len(password) < 8:
            return bad_request_response(message="Password should be more than 8 characters")
        
        # validate password and confirm password 
        if password != confirm_password:
            return bad_request_response(message="Password and confirm password do not match")
        
        # create the new user as student



        new_user = User.objects.create(
            email=email,
            first_name=serializer.validated_data['first_name'],
            last_name=serializer.validated_data['last_name'],
            gender=serializer.validated_data['gender'],
            ethnicity=serializer.validated_data['ethnicity'],
            previous_cgpa=serializer.validated_data['previous_cgpa'],
            app_level_role='student',
        )

        # set password
        new_user.set_password(password)
        new_user.save()
        response_data = dict(
            tokens= TokenManager.get_tokens_for_user(new_user),
            user=new_user.get_serialized_data()
        )
        return success_response(message='User registered successfully.',data=response_data,status_code=201)


class AccountAuthenticationView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email'].lower()
        password = serializer.validated_data['password']
        # user = User.objects.get(email=email)
        # print(user)
        # user.set_password("PerDev@10")
        # user.save() 
        # user.refresh_from_db()
        user = authenticate(username=email , password=password)
        
        if user is not None :
            if user.is_active:
                user:User
                response = {
                    "tokens" : TokenManager.get_tokens_for_user(user) , 
                    'user' : user.get_serialized_data(request)
                }
                thread = threading.Thread(target=LoginManager.log_user_login, args=(request, user))
                thread.start()
                return success_response(data=response)
            else:
                return bad_request_response(message="Your account is disabled, kindly contact the administrative", status_code=401)
            
        return bad_request_response(message='Invalid login credentials')

        
     
class UserProfileView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        user:User = request.user
        return success_response(data=user.get_serialized_data(request))
    

    def put(self,request):
        user:User = request.user
        serializer = UserProfileSerializer(user, data=request.data)
        serializer.is_valid(raise_exception=True)

        user.first_name = serializer.validated_data['first_name']
        user.last_name = serializer.validated_data['last_name']
        user.save()
        return success_response(
            message='User profile updated successfully.',
            data=user.get_serialized_data(request)
        )
    

class ProfileImageUploadView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]  # To handle file uploads

    def post(self, request):
        """
        Handle profile image upload
        """
        user = request.user
        profile_image = request.FILES.get('profileImage')  # Get the image file from the request

        if not profile_image:
            return bad_request_response(message="No file provided.")

        # Save the image (you can also do any additional processing like validation, etc.)
        user.profile_image = profile_image
        user.save()

        # You can create a URL for the saved image if you are using a storage system like S3, or the default one.
        image_url = user.profile_image.url if hasattr(user.profile_image, 'url') else None

        return success_response(
            message='Profile image updated successfully.',
            data=user.get_serialized_data(request)
        )
    

# create a password reset view
class PasswordResetView(generics.GenericAPIView):
    serializer_class = PasswordResetSerializer
    permission_classes = [IsAuthenticated]

    def post(self,request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        user:User = request.user

        # validate newPassword and confirmPassword
        if serializer.validated_data['newPassword'] != serializer.validated_data['confirmPassword']:
            return bad_request_response(message='Passwords do not match')

        # validate the old password
        if not user.check_password(serializer.validated_data['oldPassword']):
            return bad_request_response(message='Invalid current password')
        
        # set new pasword
        user.set_password(serializer.validated_data['newPassword'])
        user.save()
        return success_response(message='Password reset successfully')


    

class GetMyEngagementOverview(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        video_count = UserVideoProgress.objects.filter( user=user).count()
        download_count = Download.objects.filter( user=user).count()  
        registered_courses_count = 0
        reg  = Enrollment.objects.filter( user=user).first()
        if reg:
            registered_courses_count = reg.courses.all().count()

        response = {
            "registered_courses_count": registered_courses_count,
            "video_count": video_count,
            "download_count": download_count
        }
        return success_response(data=response)
    



class CourseRegistrationView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer
    queryset = Course.objects.all().order_by('-created_at')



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
    


    def post(self, request, *args, **kwargs):
        serializer = RegisterCourseRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.validated_data


        courses_payload = serializer.validated_data['courses']

        courses =  Course.objects.filter(id__in=courses_payload)

        if courses.count() < 2:
            return bad_request_response(
                message="You must register for at least two courses"
            )


        user_enrollment, success = Enrollment.objects.get_or_create(user=request.user)

        user_enrollment.courses.add(*courses)


        user:User =  request.user
        user.has_registered_courses = True
        user.save()

        response = {
            'user':user.get_serialized_data()
        }

        return success_response(
            message="Courses successfully registered!",
            data=response
        )
    



class TutorGetCourseWithoutQuizView(generics.ListCreateAPIView):
    permission_classes = [IsTutor]
    serializer_class = CourseSerializer
    queryset = Course.objects.none()



    def get(self, request, *args, **kwargs):
        queryset = [ val.get_serialized_data() for val in Course.objects.filter(instructor=request.user)]
        return success_response(data=queryset) 
    



class CourseCalenderView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CourseSerializer
    queryset = Course.objects.none()

    def get_for_enrolled_courses(self,user):
        enrollment = Enrollment.objects.filter(user=user).first()
        
        if enrollment:
            videos = Course.objects.filter(course__in=enrollment.courses.all()).order_by('-created_at')
            return videos
        else:
            return Course.objects.none()

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)


    def get(self, request, *args, **kwargs):
        enrollment = Enrollment.objects.filter(user=request.user).first()
        queryset = enrollment.courses.all()
        serializer = DisplayCourseSerializer(queryset, many=True)
        return success_response(data=serializer.data) 
    
