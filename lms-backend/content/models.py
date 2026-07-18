import uuid,random
from django.db import models
from datetime import datetime, timedelta, time
from cloudinary.models import CloudinaryField
# Create your models here.


class Category(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Tag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.name


class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    code = models.CharField(max_length=10)
    units = models.IntegerField(default=1)
    description = models.TextField(null=True,blank=True)
    has_quiz = models.BooleanField(default=False)
    instructor = models.ForeignKey('account.User', on_delete=models.CASCADE, null=True,blank=True, related_name='courses')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"{self.title} ({self.code})"

    def get_serialized_data1(self):
        return dict(
            id=self.id,
            title=self.title,
            code=self.code,
            units=self.units,
            has_quiz=self.has_quiz,
            description=self.description,
        )


    def get_serialized_data(self,is_tutor=False):
        schedules = []
        for schedule in self.schedules.all():
            schedules.append({
                "day_of_week": schedule.get_day_of_week_display(),
                "start_time": schedule.start_time.strftime("%H:%M"),
                "end_time": schedule.end_time.strftime("%H:%M"),
            })
        
        data = dict(
            id=self.id,
            title=self.title,
            code=self.code,
            units=self.units,
            has_quiz=self.has_quiz,
            description=self.description,
            schedules=schedules,
        )

        if is_tutor:
            data['student_count'] = Enrollment.objects.filter(courses__in=[self]).count()

        return data
    

    
    def _generate_schedule(self):
        """
        Generates a dynamic schedule based on a randomly selected weekday and current date.
        Only one schedule is created per course.
        """
        # Days of the week as strings (Mon, Tue, ..., Sun)
        days_of_week = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

        # Get the current day of the week (0 = Monday, 1 = Tuesday, ..., 6 = Sunday)
        current_day = datetime.today().weekday()

        # Define start and end times for scheduling
        start_time = self.start_time if hasattr(self, 'start_time') else time(10, 0)  # Default to 10:00 AM
        end_time = self.end_time if hasattr(self, 'end_time') else time(12, 0)  # Default to 12:00 PM

        # Randomly choose a single day of the week for the course schedule
        available_day = random.choice(days_of_week)

        # Days of the week mapping to index (0 = Monday, ..., 6 = Sunday)
        days_of_week_mapping = {
            'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6
        }

        # Get the numeric value for the randomly selected day
        day_num = days_of_week_mapping.get(available_day)

        # Calculate the number of days to the next occurrence of the selected day
        today = datetime.today()
        days_ahead = (day_num - current_day) % 7  # Calculate how many days ahead the next selected day is
        next_day = today + timedelta(days=days_ahead)  # Get the next date for that day

        # Create the schedule for this selected day
        Schedule.objects.create(
            course=self,
            day_of_week=available_day,
            start_time=start_time,
            end_time=end_time,
        )

        # Optionally print out or log the generated schedule (for debugging)
        print(f"Generated schedule for {available_day}: {start_time}-{end_time}")



class Schedule(models.Model):
    # Choices for days of the week
    MONDAY = 'Mon'
    TUESDAY = 'Tue'
    WEDNESDAY = 'Wed'
    THURSDAY = 'Thu'
    FRIDAY = 'Fri'
    SATURDAY = 'Sat'
    SUNDAY = 'Sun'

    DAY_CHOICES = [
        (MONDAY, 'Monday'),
        (TUESDAY, 'Tuesday'),
        (WEDNESDAY, 'Wednesday'),
        (THURSDAY, 'Thursday'),
        (FRIDAY, 'Friday'),
        (SATURDAY, 'Saturday'),
        (SUNDAY, 'Sunday'),
    ]

    course = models.ForeignKey(Course, related_name='schedules', on_delete=models.CASCADE)
    day_of_week = models.CharField(max_length=3, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()

    # def __str__(self):
    #     return f"{self.course.title} on {self.get_day_of_week_display()} from {self.start_time} to {self.end_time}"
    
class Video(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    video_url = models.URLField()  # URL to the video file or hosted service (e.g., YouTube, Vimeo)
    # thumbnail = models.ImageField(upload_to='video_thumbnails/', blank=True, null=True)
    thumbnail = CloudinaryField('image', folder='video_thumbnails/', blank=True, null=True)
    instructor = models.ForeignKey('account.User', on_delete=models.CASCADE, related_name='videos')
    categories = models.ManyToManyField(Category , blank=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL , null=True,blank=True)
    tags = models.ManyToManyField(Tag, blank=True)
    upload_date = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)  # Whether the video is public
    duration = models.PositiveIntegerField(help_text="Video length in seconds.")  # Duration in seconds
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.title

    def duration_minutes(self):
        return self.duration // 60

    def duration_seconds(self):
        return self.duration % 60



class Chapter(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='chapters')
    title = models.CharField(max_length=255)
    start_time = models.PositiveIntegerField(help_text="Start time in seconds.")
    end_time = models.PositiveIntegerField(help_text="End time in seconds.")
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"Chapter: {self.title} ({self.start_time}-{self.end_time}s)"


class UserVideoProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('account.User', on_delete=models.CASCADE, related_name='video_progress')
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='user_progress')
    progress = models.PositiveIntegerField(help_text="User's progress as percentage (0-100).", default=0)
    last_watched_time = models.PositiveIntegerField(help_text="Last watched time in seconds.", default=0)
    completed = models.BooleanField(default=False)  # If the user has completed the video
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'video')

    def __str__(self):
        return f"Progress of {self.user} on {self.video.title}: {self.progress}%"



class Material(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ("publish",'Publish'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(null=True,blank=True)
    file = models.FileField(upload_to='materials/')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    instructor = models.ForeignKey('account.User', on_delete=models.CASCADE, related_name='materials')
    course = models.ForeignKey(Course, on_delete=models.SET_NULL , null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    


class Download(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('account.User', on_delete=models.SET_NULL , null=True,blank=True)
    material = models.ForeignKey(Material, on_delete=models.SET_NULL , null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Content(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    video_url = models.URLField()
    user = models.ForeignKey('account.User', on_delete=models.SET_NULL , null=True,blank=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL , null=True,blank=True)

    def __str__(self):
        return self.title




class Enrollment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField('account.User', on_delete=models.CASCADE, related_name='enrollments')
    courses = models.ManyToManyField(Course)
    has_taken_exam = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)




class Quiz(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    instructor = models.ForeignKey('account.User', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    


class QuizQuestion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(Quiz, related_name='questions', on_delete=models.CASCADE)
    question_text = models.CharField(max_length=255)
    answer_1 = models.CharField(max_length=255)
    answer_2 = models.CharField(max_length=255)
    answer_3 = models.CharField(max_length=255)
    answer_4 = models.CharField(max_length=255)
    correct_answer = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def get_answers(self):
        return [self.answer_1, self.answer_2, self.answer_3, self.answer_4]
    




class QuizAttempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question_count = models.IntegerField(default=0)
    user = models.ForeignKey('account.User', on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    course = models.ForeignKey(Course,on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    

    def get_serialized_data(self):
        data = dict(
            id=self.id,
            question_count=self.question_count,
            score=self.score,
            created_at=self.created_at
        )
        return data
    

    def get_grade(self):
        if self.question_count == 0:
            return 0  # No questions to grade

        # Calculate the percentage of correct answers
        percentage = (self.score / self.question_count) * 100

        return percentage

    def get_grade1(self):
        if self.question_count == 0:
            return 'N/A'  # No questions to grade

        # Calculate the percentage of correct answers
        percentage = (self.score / self.question_count) * 100

        # Assign a grade based on the percentage
        if percentage >= 70:
            return 'A'
        elif percentage >= 60:
            return 'B'
        elif percentage >= 50:
            return 'C'
        elif percentage >= 40:
            return 'D'
        else:
            return 'F'


    @staticmethod
    def get_quiz_analytics(user):
        # Total quizzes taken
        quiz_attempts = QuizAttempt.objects.filter(user=user)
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
            quiz_title=models.F('course__title'),
            score_percentage=models.ExpressionWrapper(
                models.F('score') * 100.0 / models.F('question_count'), 
                output_field=models.FloatField()
            )
        ).values(
            'quiz_title', 
            'score_percentage', 
            'created_at'
        ).order_by('created_at')
        
        return {
            'totalQuizzesTaken': total_quizzes,
            'averageScore': average_score * 100.0 / quiz_attempts.first().question_count if quiz_attempts.exists() else 0,
            'gradeDistribution': grade_distribution,
            'quizPerformance': list(quiz_performance)
        }



    
    @classmethod
    def get_overall_quiz_performance_percentage(cls):
        # Fetch all quiz attempts for all students
        quiz_attempts = cls.objects.all()

        # Calculate the total score and total possible score for all attempts
        total_score = quiz_attempts.aggregate(models.Sum('score'))['score__sum'] or 0
        total_possible_score = quiz_attempts.aggregate(models.Sum('question_count'))['question_count__sum'] or 0

        # Calculate the overall performance as a percentage
        if total_possible_score > 0:
            overall_percentage = (total_score / total_possible_score) * 100
        else:
            overall_percentage = 0  # If no quiz attempts exist, return 0%

        return overall_percentage
    




    