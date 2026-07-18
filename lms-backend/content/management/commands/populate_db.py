from django.core.management.base import BaseCommand
from account.models import User
from content.models import Video, Chapter, Category, Tag, UserVideoProgress, Material
import random
from faker import Faker
from datetime import timedelta
import os

class Command(BaseCommand):
    help = 'Populates the database with fake video, user, and progress data'

    def handle(self, *args, **kwargs):
        fir = Material.objects.get(id='6c732f0f-6f04-4bb7-8b4f-11cfa0803fef')
        materials = Material.objects.all()

        for material in materials:
            print(material.id)
            material.file = fir.file
            material.save()
            print(material.file.url)



        return
        fake = Faker()

        # Create Categories and Tags
        self.create_categories_and_tags()

        # Create Users
        users = self.create_users()

        # Create Videos
        self.create_videos(users)

        # Create User Video Progress
        # self.create_user_video_progress(users)

        self.stdout.write(self.style.SUCCESS('Database populated successfully!'))

    def create_categories_and_tags(self):
        """Create some categories and tags."""
        categories = ['Python', 'Django', 'JavaScript', 'Machine Learning', 'Data Science', 'Web Development']
        tags = ['Beginner', 'Advanced', 'Tutorial', 'Hands-on', 'Theory']

        # Create categories
        for category in categories:
            Category.objects.get_or_create(name=category)

        # Create tags
        for tag in tags:
            Tag.objects.get_or_create(name=tag)

    def create_users(self):
        """Create some fake users."""
        users = []
        for _ in range(10):
            email = Faker().email()
            first_name = Faker().file_name()
            last_name = Faker().last_name()
            user = User.objects.create(
                email=email,
                first_name=first_name,
                last_name=last_name
            )
            user.set_password('olakay@pyDev1')
            user.save()
            users.append(user)
        return users

    def create_videos(self, users):
        """Create fake videos and assign random categories/tags."""
        instructor = User.objects.filter(app_level_role='tutor').first()
        for _ in range(10):
            # Generate random video data
            title = Faker().sentence(nb_words=5)
            description = Faker().paragraph(nb_sentences=10)
            # video_url = Faker().url()
            thumbnail = 'https://fastly.picsum.photos/id/1005/300/200.jpg?hmac=lHIhPWhvbWa7AZZq2s88_5BtG8__JNFOhFbp37WOMrI'
            

            # Create a video
            video = Video.objects.create(
                title=title,
                description=description,
                video_url='https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4',
                thumbnail=thumbnail,
                instructor=instructor,
                is_published=True,
                duration=574,
            )

            # Assign categories and tags
            categories = Category.objects.all().order_by('?').first()
            tags = Tag.objects.all().order_by('?').first()
            video.categories.add(categories)
            video.tags.add(tags)

            # Create some chapters
            # self.create_chapters(video)

    def create_chapters(self, video):
        """Create fake chapters for a video."""
        chapter_count = random.randint(3, 6)  # Between 3 and 6 chapters
        video_duration = video.duration
        for i in range(chapter_count):
            start_time = random.randint(0, video_duration - 60)  # Random start time
            end_time = start_time + random.randint(60, 600)  # Random end time

            # Ensure the end time doesn't exceed video duration
            if end_time > video_duration:
                end_time = video_duration

            Chapter.objects.create(
                video=video,
                title=Faker().sentence(nb_words=4),
                start_time=start_time,
                end_time=end_time,
                description=Faker().paragraph(nb_sentences=2)
            )

    def create_user_video_progress(self, users):
        """Create fake progress for videos for each user."""
        videos = Video.objects.all()
        for user in users:
            for video in videos:
                progress = random.randint(0, 100)  # Random progress between 0 and 100
                last_watched_time = random.randint(0, video.duration)  # Random time watched
                UserVideoProgress.objects.get_or_create(
                    user=user,
                    video=video,
                    progress=progress,
                    last_watched_time=last_watched_time,
                    completed=(progress == 100),
                )
