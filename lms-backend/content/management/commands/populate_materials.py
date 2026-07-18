from django.core.management.base import BaseCommand
from faker import Faker
from random import choice

from account.models import User
from content.models import Material

class Command(BaseCommand):
    help = 'Populates the database with fake materials'

    def handle(self, *args, **kwargs):
        fake = Faker()

        instructor = User.objects.filter(app_level_role='tutor').first()


        for _ in range(20):
            title = fake.sentence(nb_words=4)
            description = fake.text(max_nb_chars=200)
            file_path = fake.file_name(extension="pdf")
            material = Material(
                title=title,
                description=description,
                file=f'materials/{file_path}',  # Fake file path
                instructor=instructor
            )
            material.save()

        self.stdout.write(self.style.SUCCESS('Successfully populated the database with 20 materials.'))
