import random, uuid
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import AbstractBaseUser , PermissionsMixin ,BaseUserManager
from django.db import models

from content.models import Download, Enrollment, Material, QuizAttempt, UserVideoProgress, Video
from utils.prediction_model.student_performance import new_make_prediction


from cloudinary.models import CloudinaryField

class UserAppLevelRole(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class UserManager(BaseUserManager):
    """
    Custom manager for the User model.
    """

    def create_user(self,email,password,**extra_fields):
        """
        Create a regular user with the given email and password.
        """
        if not email:
            raise ValueError('Email address is required')
        email = self.normalize_email(email)
        user = self.model( email=email , **extra_fields)
        user.set_password(password)
        user.save()
        return user
    

    def create_superuser(self,email,password, **extra_fields):
        """
        Create a superuser with the given email and password.
        """

        extra_fields.setdefault('is_staff',True)
        extra_fields.setdefault('is_superuser',True)
        extra_fields.setdefault('is_active',True)
        extra_fields.setdefault('is_admin',True)
        extra_fields.setdefault('is_verify',True)
        extra_fields.setdefault('app_level_role','admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('superuser must be given is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('superuser must be given is_superuser=True')
        return self.create_user(email,password,**extra_fields)



class User(AbstractBaseUser, PermissionsMixin):
    APP_LEVEL_ROLE_CHOICES = (
        ("student","Student"),
        ("tutor","Tutor"),
        ("admin","Admin")
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    first_name = models.CharField( max_length=64, null=True,blank=True)
    last_name = models.CharField( max_length=64, null=True,blank=True)
    gender = models.CharField( max_length=10, null=True,blank=True)
    ethnicity = models.CharField( max_length=64, null=True,blank=True)
    is_superuser = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_verify = models.BooleanField(default=False,null=True,blank=True)
    has_registered_courses = models.BooleanField(default=False)
    previous_cgpa = models.FloatField(default=0.0)
    app_level_role = models.CharField(max_length=12,default='student',choices=APP_LEVEL_ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Profile image field with a default image
    profile_image = models.ImageField(
        upload_to='profile_images/',  # Store images in 'profile_images' folder
        null=True,
        blank=True,
        default='profile_images/default-profile.jpg'  # Path to the default image
    )
    # profile_image = CloudinaryField('image', folder='profile_images/', null=True, blank=True, default='profile_images/default-profile.jpg')

    objects= UserManager()
    USERNAME_FIELD = "email"

    def __str__(self):
        return self.email
    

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

    def get_prediction(self):
        """
        Generate a prediction and related metrics for the user based on their activity and engagement.

        Returns:
            dict: A dictionary containing the following keys:
                - ethnicity (str): The ethnicity of the user.
                - gender (str): The gender of the user.
                - income (str): The income status of the user, defaulting to 'No income'.
                - internet_access (str): 'Yes' if the user has video progress, otherwise 'No'.
                - last_session_course_unit (int): The total number of course units for the user's enrolled courses.
                - weighted_grade_point (int): The total weighted grade points from all attempted quizzes.
                - live_class (int): The percentage of videos watched by the user for live sessions.
                - content_engagement (int): The percentage of materials downloaded and videos watched by the user.
                - prediction (float): The predicted value based on user engagement and activity.
                - group (str): The user's performance group ('improving', 'declining', or 'stable') based on the prediction.

        Notes:
            - The method calculates various metrics such as course engagement, quiz performance, and material downloads.
            - It uses these metrics to generate a prediction and classify the user into a performance group.
            - If an error occurs during prediction, an empty dictionary is returned.
        """
        response = {}
        ethnicity = self.ethnicity
        response['ethnicity'] = ethnicity
        response['gender'] = self.gender
        response['income'] = 'No income'
        response['internet_access'] = 'Yes' if UserVideoProgress.objects.filter( user=self).exists() else 'No'
        # response['quiz_completion'] = 'Yes' if QuizAttempt.objects.filter( user=self).first() else 'No' 
        total_units = sum([v.units for v in Enrollment.objects.filter(user=self).first().courses.all()])
        response['last_session_course_unit'] = total_units
        attempted_quiz = QuizAttempt.objects.filter( user=self)

        total_point = 0
        for quiz in attempted_quiz:
            total_point += quiz.get_grade()
        response['weighted_grade_point'] = int(total_point)
        # response['weighted_grade_point'] = float(cgpa)

        download = Download.objects.filter(user=self).count()
        materials = self.get_materials_for_enrolled_courses(self).count()

        videos = self.get_videos_for_enrolled_courses(self).count()

        progress = UserVideoProgress.objects.filter(user=self).count()

        if download < 1 and progress < 1:
            response['prediction'] =  round(0,2) 
            return response

        #! USE VIDEO FOR LIVE SESSION TO BE CHANGED LATER
        try:
            response['live_class'] = int((progress / videos) * 100)
        except:
            response['live_class'] = 0

        # find the percentage of materials downloaded
        response['content_engagement'] = int(((download + progress) / (materials + videos)) * 100)

        try:
            # prediction = make_prediction(response, request.user)
            prediction = new_make_prediction(response)
            prediction = round(prediction[0],2) if prediction else 0
            # groud user base on the prediction
            # prediction = 0.5
            group = 'stable'
            try:
                difference = prediction - self.previous_cgpa
                print(difference)
                if difference > 0:
                    group = 'improving'
                elif difference < 0:
                    group = 'declining'
                else:
                    group = 'stable'
            except:pass


            response['prediction'] = prediction 
            response['group'] = group

            return response
        except Exception as e:
            print(e)
            return {}
        




    def get_serialized_data(self, request=None, isStaff=False):
        """
        Serialize the user data into a dictionary format.

        Args:
            request (HttpRequest, optional): The HTTP request object, used to build absolute URLs for profile images. Defaults to None.
            isStaff (bool, optional): Indicates if the user is a staff member. If True, includes prediction data in the serialized output. Defaults to False.

        Returns:
            dict: A dictionary containing serialized user data, including:
                - id (UUID): The unique identifier of the user.
                - email (str): The email address of the user.
                - first_name (str): The first name of the user.
                - last_name (str): The last name of the user.
                - gender (str): The gender of the user.
                - ethnicity (str): The ethnicity of the user.
                - role (str): The application-level role of the user (e.g., 'student', 'tutor', 'admin').
                - previous_cgpa (float): The user's previous CGPA.
                - has_registered_courses (bool): Indicates if the user has registered for courses.
                - is_active (bool): Indicates if the user account is active.
                - created_at (datetime): The timestamp when the user account was created.
                - profile_image (str): The URL of the user's profile image.
                - courses (list, optional): A list of serialized course data if the user is a tutor.
                - prediction (dict, optional): Prediction data if the user is a staff member.

        Notes:
            - If the user is a tutor, the serialized data includes a list of their courses.
            - If the user is a staff member, the serialized data includes prediction data generated by the `get_prediction` method.
        """
        data = {
            "id":self.id,
            "email":self.email,
            "first_name":self.first_name,
            "last_name":self.last_name,
            "gender":self.gender,
            "ethnicity":self.ethnicity,
            "role":self.app_level_role,
            "previous_cgpa":self.previous_cgpa,
            "has_registered_courses":self.has_registered_courses,
            "is_active":self.is_active,
            "created_at":self.created_at,
        }

        data['profile_image'] = self.get_profile_image_url(request)


        print(data['profile_image'])

        if self.app_level_role == 'tutor':
            from content.models import Course
            # get all the courses of the user
            data['courses'] = [ val.get_serialized_data() for val in Course.objects.filter(instructor=self)]

        if isStaff:   
            data['prediction'] = self.get_prediction()


        return data
    
    def get_profile_image_url(self, request=None) -> str:
        """
        Returns the full URL of the profile image.
        If no profile image is set, returns the default image URL.
        """
        try:
            if self.profile_image:
                if request:
                    return request.build_absolute_uri(self.profile_image.url)
                return f"{settings.MEDIA_URL}{self.profile_image.url}"
            else:
                return request.build_absolute_uri(settings.MEDIA_URL + 'profile_images/default-profile.jpg') if request else f"{settings.MEDIA_URL}profile_images/default-profile.jpg"
        except:
            return None

    @classmethod
    def calculate_overall_average_cgpa_for_all_students(cls):
        # Fetch all users who are students
        students = cls.objects.filter(app_level_role="student")

        # Create a list to store the average CGPA for each student
        total_cgpa = 0
        student_count = 0

        # Loop through all students and calculate the average CGPA for each
        for student in students:
            average_cgpa = student.get_average_cgpa()
            total_cgpa += average_cgpa
            student_count += 1

        # Calculate the overall average CGPA if there are any students
        if student_count > 0:
            overall_average_cgpa = total_cgpa / student_count
            return overall_average_cgpa
        else:
            # Return 0 if there are no students
            return 0
        

    def get_average_cgpa(self):
        """
        Calculate the average CGPA for this student based on their quiz attempts.
        """
        # Get all quiz attempts for this user
        quiz_attempts = QuizAttempt.objects.filter(user=self)
        
        # If there are no quiz attempts, return 0
        if quiz_attempts.count() == 0:
            return 0.0

        # Calculate total points from all quiz attempts
        total_score = 0
        total_max_score = 0
        
        for attempt in quiz_attempts:
            total_score += attempt.score
            total_max_score += attempt.question_count
        
        # Calculate the CGPA as total score divided by total possible score (if total_max_score > 0)
        if total_max_score > 0:
            cgpa = (total_score / total_max_score) * 4  # Assuming a scale of 4.0
            return cgpa
        else:
            return 0.0

class LoginActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.email} logged in at {self.created_at}"