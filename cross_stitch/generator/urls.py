from django.urls import path
from .views import download_pattern, index, preview_pattern

urlpatterns = [
    path("", index, name="index"),
    path("preview/<str:filename>/", preview_pattern, name="preview_pattern"),
    path("download/<str:filename>/", download_pattern, name="download_pattern"),
]
