from uuid import uuid4
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.conf import settings
from .forms import PatternForm
from .stitch import generate_pattern


def download_pattern(request, filename):
    pattern_path = (settings.MEDIA_ROOT / "patterns" / filename).resolve()
    patterns_root = (settings.MEDIA_ROOT / "patterns").resolve()
    if not str(pattern_path).startswith(str(patterns_root)) or not pattern_path.exists():
        raise Http404("Pattern not found.")

    return FileResponse(
        pattern_path.open("rb"),
        as_attachment=True,
        filename="cross_stitch_pattern.pdf",
        content_type="application/pdf",
    )


def index(request):
    download_name = None
    if request.method == "POST":
        form = PatternForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.cleaned_data["image"]
            grid_size = form.cleaned_data["grid_size"]
            max_colors = form.cleaned_data["max_colors"]

            upload_dir = settings.MEDIA_ROOT / "uploads"
            upload_dir.mkdir(parents=True, exist_ok=True)
            image_path = upload_dir / f"{uuid4().hex}_{image.name}"
            with image_path.open("wb") as f:
                for chunk in image.chunks():
                    f.write(chunk)

            output_dir = settings.MEDIA_ROOT / "patterns"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{uuid4().hex}_pattern.pdf"

            generate_pattern(image_path, output_path, grid_size, max_colors)

            download_name = output_path.name
    else:
        form = PatternForm()

    return render(
        request,
        "generator/index.html",
        {"form": form, "download_name": download_name},
    )
