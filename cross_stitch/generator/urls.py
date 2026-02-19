from django.urls import path
from .views import index, download_pattern

urlpatterns = [
    path("", index, name="index"),
    path("download/<str:filename>/", download_pattern, name="download_pattern"),
]
