from django.contrib import admin
from .models import Category, Tag, Video, UserVideoProgress, Chapter, Content,Course,Enrollment,Material
# Register your models here.

#  register the models
admin.site.register(Video)
admin.site.register(Category)
admin.site.register(Tag)
admin.site.register(Chapter)
admin.site.register(Content)
admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(UserVideoProgress)
admin.site.register(Material)