from rest_framework import generics
from rest_framework.permissions import IsAuthenticated , IsAuthenticatedOrReadOnly
from django.db.models import Count
from django.core.exceptions import PermissionDenied 
from django.db.models.functions import TruncDay,TruncMonth
from django.utils import timezone
from account.models import User
from datetime import timedelta
from content.models import Material, UserVideoProgress, Video
from content.serializers import MaterialSerializer, UserVideoProgressSerializer, VideoSerializer
from utils.permission_classes import IsTutor
from utils.response.response_format import success_response, bad_request_response
from django.db.models import Q
# Create your views here.



class VideoOverview(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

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

    def get(self,request):

        if request.user.app_level_role == 'tutor':
            queryset = Video.objects.filter(instructor=request.user)
        elif request.user.app_level_role == 'student':
            queryset = self.get_videos_for_enrolled_courses(request.user) 
        else:
            queryset = Video.objects.filter(is_published=True).order_by('-created_at')
        


        response = {
            "total": queryset.count()
        }
        return success_response(data=response)



class VideoListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Video.objects.filter(is_published=True).order_by('-created_at')
    serializer_class = VideoSerializer
    pagination_class = None  # Optionally, use pagination class if needed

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
        
    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '')

        if request.user.app_level_role == 'tutor':
            queryset = Video.objects.filter(instructor=request.user)
        elif request.user.app_level_role == 'student':
            queryset = self.get_videos_for_enrolled_courses(request.user) 
        else:
            queryset = Video.objects.filter(is_published=True).order_by('-created_at')
        
        # If a search query is provided, apply filters on email, first_name, or last_name
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query)
            )

        # Order the results by creation date (descending)
        queryset = queryset.order_by('-created_at')
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data) 


class VideoDetailView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    lookup_field = 'id'

    def delete(self,request,id):
        if not request.user.app_level_role in ['tutor','admin']:
            return bad_request_response(
                message="You are not authorized to delete this material",
                status_code=403
            )
        
        try:
            content = Video.objects.get(id=id)
        except:
            return bad_request_response(
                message="Content not found"
            )
        
        if content.instructor != request.user:
            return bad_request_response(
                message="You are not the instructor of this content",
                )
        
        content.delete()
        return success_response(
            message="Content deleted successfully",
        )


    def get(self,request,id):
        try:
            content = Video.objects.get(id=id)
        except:
            return bad_request_response(
                message="Content not found"
            )
        

        quiz = Quiz.objects.filter(course=content.course).first()
        
        data_object = self.serializer_class(content).data
        if not request.user.app_level_role in ['tutor','admin']:
            has_taken_test = QuizAttempt.objects.filter(
                user=request.user,
                course=quiz.course
            ).first()
            data_object['has_taken_test'] = True if has_taken_test else False
            data_object['quiz'] = quiz.id

        return success_response(
            data=data_object
        )

class UpdateUserProgressView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, video_id):
        try:
            video = Video.objects.get(id=video_id)
        except:
            return bad_request_response("Video not found")

        progress = int(request.data.get('progress', 0))  # Progress as percentage (0-100)
        user_progress, created = UserVideoProgress.objects.get_or_create(
            user=request.user, video=video
        )
        print(user_progress)
        user_progress.progress = progress
        user_progress.last_watched_time = request.data.get('last_watched_time', 0)
        user_progress.completed = (progress == 100)
        user_progress.save()

        return success_response(data=UserVideoProgressSerializer(user_progress).data)


class UserMaterialDownloadOverviewView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, student_id):
        try:
            user = User.objects.get(id=student_id)
        except:
            return bad_request_response("User not found",status_code=404)
       # Get the current year
        current_year = timezone.now().year
        
        # Filter the UserVideoProgress objects for the current user and the current year
        monthly_progress = UserVideoProgress.objects.filter(
            user=user, 
            created_at__year=current_year  # Ensure the records are from the current year
        ).annotate(
            month=TruncMonth('created_at')  # Truncate the 'created_at' to month
        ).values('month').annotate(count=Count('id')).order_by('month')  # Order by month
        
        # Initialize a list with 12 zeros (representing 12 months of the year)
        monthly_material_summary = [0] * 12  # List with 12 zeros, representing months January to December
        
        # Populate the list with the progress counts for the months that have data
        for entry in monthly_progress:
            month_index = entry['month'].month - 1  # Get the month index (0 for January, 1 for February, etc.)
            monthly_material_summary[month_index] = entry['count'] 

        #! doing for videos
        # Filter the Video objects created in the current year and group them by month
        monthly_video_count = Download.objects.filter(
            user=user,
            created_at__year=current_year  # Filter by current year
        ).annotate(
            month=TruncMonth('created_at')  # Group by the month of created_at
        ).values('month').annotate(count=Count('id')).order_by('month')  # Order by the month (ascending)

        # Initialize a list with zero counts for each month (12 months in a year)
        monthly_download_summary = [0] * 12  # List with 12 zeros, representing the months January to December

        # Populate the list with the video counts for the months that have data
        for entry in monthly_video_count:
            month_index = entry['month'].month - 1  # Get the month index (0 for January, 1 for February, etc.)
            monthly_download_summary[month_index] = entry['count']

        response = {
            "monthly_material_summary": monthly_material_summary,
            "monthly_download_summary": monthly_download_summary
        }
        return success_response(data=response)
    


class UserProgressOverviewView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, student_id):
        try:
            user = User.objects.get(id=student_id)
        except User.DoesNotExist:
            return bad_request_response("User not found", status_code=404)

        # Get the current date and the start of the current week (Monday)
        current_date = timezone.now()
        start_of_week = current_date - timedelta(days=current_date.weekday())  # Start of this week (Monday)

        # Filter UserVideoProgress for the current user and the current week
        weekly_progress = UserVideoProgress.objects.filter(
            user=user,
            created_at__gte=start_of_week  # Records created from the start of this week
        ).annotate(
            day_of_week=TruncDay('created_at')  # Truncate the 'created_at' to exact day
        ).values('day_of_week').annotate(count=Count('id')).order_by('day_of_week')

        # Initialize a list with 7 zeros (representing 7 days of the week)
        weekly_summary = [0] * 7  # List with 7 zeros, representing days Monday to Sunday

        # Populate the list with the progress counts for the days that have data
        for entry in weekly_progress:
            day_of_week_index = entry['day_of_week'].weekday()  # Get the day of the week (0 for Monday, 6 for Sunday)
            weekly_summary[day_of_week_index] = entry['count']  # Assign the count to the correct day index

        # Filter Video records for the current week
        weekly_video_count = Video.objects.filter(
            created_at__gte=start_of_week  # Videos created from the start of this week
        ).annotate(
            day_of_week=TruncDay('created_at')  # Group by the exact day of creation
        ).values('day_of_week').annotate(count=Count('id')).order_by('day_of_week')

        # Initialize a list with 7 zeros (representing 7 days of the week)
        weekly_video_summary = [0] * 7  # List with 7 zeros, representing the days Monday to Sunday

        # Populate the list with the video counts for the days that have data
        for entry in weekly_video_count:
            day_of_week_index = entry['day_of_week'].weekday()  # Get the day of the week (0 for Monday, 6 for Sunday)
            weekly_video_summary[day_of_week_index] = entry['count']  # Assign the count to the correct day index

        # Prepare the response
        response = {
            "weekly_progress": weekly_summary,
            "weekly_video_count": weekly_video_summary
        }
        return success_response(data=response)



class MarkVideoCompletedView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, video_id):
        try:
            video = Video.objects.get(id=video_id)
        except:
            return bad_request_response("Video not found")
        
        user_progress, created = UserVideoProgress.objects.get_or_create(
            user=request.user, video=video
        )
        user_progress.progress = 100
        user_progress.completed = True
        user_progress.save()

        return success_response(data=UserVideoProgressSerializer(user_progress).data)



class MaterialOverview(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_materials_for_enrolled_courses(self,user):
        enrollment = Enrollment.objects.filter(user=user).first()
        
        if enrollment:
            materials = Material.objects.filter(course__in=enrollment.courses.all()).order_by('-created_at')
            return materials
        else:
            return Material.objects.none()


    def get(self,request):

        if request.user.app_level_role == 'tutor':
            queryset = Material.objects.filter(instructor=request.user)
        elif request.user.app_level_role == 'student':
            queryset = self.get_materials_for_enrolled_courses(request.user) 
        else:
            queryset = Material.objects.all().order_by('-created_at')
        response = {
            "total": queryset.count()
        }
        return success_response(data=response)





class MaterialListView(generics.ListAPIView):
    queryset = Material.objects.none()
    serializer_class = MaterialSerializer
    permission_classes = [IsAuthenticated]


    def get_materials_for_enrolled_courses(self,user):
        enrollment = Enrollment.objects.filter(user=user).first()
        
        if enrollment:
            materials = Material.objects.filter(course__in=enrollment.courses.all()).order_by('-created_at')
            return materials
        else:
            return Material.objects.none()

    def get(self, request, *args, **kwargs):
        search_query = request.GET.get('search', '')

        if request.user.app_level_role == 'tutor':
            queryset = Material.objects.filter(instructor=request.user)
        elif request.user.app_level_role == 'student':
            queryset = self.get_materials_for_enrolled_courses(request.user) 
        else:
            queryset = Material.objects.all().order_by('-created_at')
        
        
        # If a search query is provided, apply filters on email, first_name, or last_name
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query)
            )

        # Order the results by creation date (descending)
        queryset = queryset.order_by('-created_at')
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data) 
    

    


    
class CreateMaterialView(generics.GenericAPIView):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    permission_classes = [IsTutor]


    def post(self, request, *args, **kwargs):
        print("***8"*20)
        print(request.data)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        file = request.FILES.get('file')
        # validate the file to be pdf or docx
        if file.name.split('.')[-1] not in ['pdf', 'docx']:
            return bad_request_response("File must be pdf or docx")
        
        title = serializer.validated_data['title']
        status = serializer.validated_data['status']
        try:
            course = Course.objects.get(id=request.data.get('course'))

            if course.instructor != request.user:
                return bad_request_response(
                    message="You are not the instructor of this course",
                )
        except:
            return bad_request_response(
                message="Course not found",
            )
        material = Material.objects.create(
            title=title,
            status=status,
            file=file,
            course=course,
            description = title,
            instructor=request.user
        )

        return success_response(data=MaterialSerializer(material).data,status_code=201)
    




# View single material (GET)
class MaterialDetailView(generics.RetrieveDestroyAPIView):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]



    def delete(self,request,id):
        if not request.user.app_level_role in ['tutor','admin']:
            return bad_request_response(
                message="You are not authorized to delete this material",
                status_code=403
            )
        
        try:
            material = Material.objects.get(id=id)
        except:
            return bad_request_response(
                message="Material not found"
            )
        
        if material.instructor != request.user:
            return bad_request_response(
                message="You are not the instructor of this material",
                )
        
        material.delete()
        return success_response(
            message="Material deleted successfully",
        )



# Update material details (PUT)
class MaterialUpdateView(generics.UpdateAPIView):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    permission_classes = [IsTutor]

# Delete material (DELETE)
class MaterialDeleteView(generics.DestroyAPIView):
    queryset = Material.objects.all()
    permission_classes = [IsTutor]





from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Content, Course, Download, Enrollment, Quiz, QuizAttempt
from .serializers import ContentSerializer, EnrollmentSerializer, QuizSerializer


import os
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from uuid import uuid4

from moviepy import VideoFileClip

def save_video_file(video_file, request):
    # Generate a unique filename to avoid conflicts
    video_name = f"{uuid4().hex}_.{video_file.name.split('.')[-1]}"
    
    # Define the path to save the file
    file_path = os.path.join(settings.MEDIA_ROOT, 'videos', video_name)

    # Ensure the directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    # Save the video file locally
    with open(file_path, 'wb') as f:
        for chunk in video_file.chunks():
            f.write(chunk)

    # Get the video duration using moviepy
    with VideoFileClip(file_path) as video:
        video_duration = video.duration  # duration in seconds

    file_url = request.build_absolute_uri(os.path.join(settings.MEDIA_URL, 'videos', video_name))

    # Optionally, you could return the duration as part of the response
    return file_url, video_duration



class VideoUploadView(generics.GenericAPIView):
    permission_classes = [IsTutor]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        video = request.FILES.get('file')
        if not video:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        # Save the file (assuming a model that stores the file path)
        file_url, video_duration = save_video_file(video,request)  # Implement this function in your service

        return Response({"file_url": file_url,"video_duration":video_duration}, status=status.HTTP_200_OK)


class ContentSaveView(generics.GenericAPIView):
    permission_classes = [IsTutor]
    def post(self, request):
        serializer = ContentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        title = serializer.validated_data['title']
        description = serializer.validated_data['description']
        video_url = serializer.validated_data['video_url']
        video_duration = request.data.get("video_duration",10)

        try:
            course = Course.objects.get(id=serializer.validated_data['course'])

            if course.instructor != request.user:
                return bad_request_response(
                    message="You are not the instructor of this course",
                )
        except:
            return bad_request_response(
                message="Course not found",
            )
        
        video = Video.objects.create(
            title=title,
            description=description,
            video_url=video_url,
            instructor=request.user,
            duration=video_duration,
            course=course,
            is_published=True
        )
        
        return success_response(
            message="Content saved successfully",
            data=VideoSerializer(video).data)




class QuizzesListView(generics.ListAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return success_response(
            data=self.serializer_class(self.get_queryset(),many=True).data
        )




class MaterialDownloadLogView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self,request,material_id):
        try:
            video = Material.objects.get(id=material_id)
        except:
            return bad_request_response(message="invalid material")
        
        download, success = Download.objects.get_or_create(
            material=video,
            user=request.user,
        )
        return success_response(
            message="Material downloaded successfully",
        )




class RegisterCoursesView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EnrollmentSerializer

    def perform_create(self, serializer):
        # Associate the logged-in user with the enrollment instance
        serializer.save(user=self.request.user)