from django.urls import path
from . import views

urlpatterns = [
    path('videos/', views.VideoListView.as_view(), name='video_list'),
    path('video/overview/', views.VideoOverview.as_view(), name='video_overview'),
    path('videos/progress/overview/', views.UserProgressOverviewView.as_view(), name='user-progress-overview'),
    path('video/<id>', views.VideoDetailView.as_view(), name='video_detail'),
    path('video/<id>/', views.VideoDetailView.as_view(), name='video_detail'),
    path('video/<video_id>/update-progress/', views.UpdateUserProgressView.as_view(), name='update_progress'),
    path('video/<int:video_id>/complete/', views.MarkVideoCompletedView.as_view(), name='mark_video_complete'),

    # add the material urls here
    # Material URLs
    path('materials/', views.MaterialListView.as_view(), name='material_list'),  # List all materials (students and tutors can view)
    path('materials/new', views.CreateMaterialView.as_view(), name='material_new'),  # List all materials (students and tutors can view)
    path('materials/overview', views.MaterialOverview.as_view(), name='material_overview'),  # List all materials (students and tutors can view)
    path('material/<id>', views.MaterialDetailView.as_view(), name='material_detail'),  # View a specific material
    path('material/<id>/', views.MaterialDetailView.as_view(), name='material_detail'),  # View a specific material
    path('material/<material_id>/download', views.MaterialDownloadLogView.as_view(), name='material_download'),  # View a specific material
    path('material/<int:id>/update/', views.MaterialUpdateView.as_view(), name='material_update'),  # Update a material (tutors only)
    path('material/<int:id>/delete/', views.MaterialDeleteView.as_view(), name='material_delete'),  # Delete a material (tutors only)




    path('video-upload/', views.VideoUploadView.as_view(), name='video-upload'),
    path('save-content/', views.ContentSaveView.as_view(), name='save-content'),

    path('quizzes', views.QuizzesListView.as_view(), name='QuizzesListView'),

]
