import shutil
import subprocess
from urllib.parse import urlencode
from uuid import uuid4

from django.conf import settings
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import PatternForm
from .stitch import generate_pattern


def _get_pattern_path(filename):
    pattern_path = (settings.MEDIA_ROOT / "patterns" / filename).resolve()
    patterns_root = (settings.MEDIA_ROOT / "patterns").resolve()
    if not str(pattern_path).startswith(str(patterns_root)) or not pattern_path.exists():
        raise Http404("Pattern not found.")
    return pattern_path


def preview_pattern(request, filename):
    pattern_path = _get_pattern_path(filename)
    return FileResponse(
        pattern_path.open("rb"),
        as_attachment=False,
        content_type="application/pdf",
    )


def download_pattern(request, filename):
    pattern_path = _get_pattern_path(filename)

    return FileResponse(
        pattern_path.open("rb"),
        as_attachment=True,
        filename="cross_stitch_pattern.pdf",
        content_type="application/pdf",
    )


def index(request):
    download_name = None
    preview_image = None
    pattern_image = None
    colors_used = None
    grid_size_used = 128
    aida_count_used = 14
    if request.method == "POST":
        form = PatternForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.cleaned_data["image"]
            grid_size = form.cleaned_data["grid_size"]
            max_colors = form.cleaned_data["max_colors"]
            aida_count = form.cleaned_data.get("aida_count") or aida_count_used
            grid_size_used = grid_size
            aida_count_used = aida_count

            upload_dir = settings.MEDIA_ROOT / "uploads"
            upload_dir.mkdir(parents=True, exist_ok=True)
            image_path = upload_dir / f"{uuid4().hex}_{image.name}"
            with image_path.open("wb") as f:
                for chunk in image.chunks():
                    f.write(chunk)

            output_dir = settings.MEDIA_ROOT / "patterns"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{uuid4().hex}_pattern.pdf"

            colors_used = generate_pattern(image_path, output_path, grid_size, max_colors)

            download_name = output_path.name
            preview_dir = settings.MEDIA_ROOT / "previews"
            preview_dir.mkdir(parents=True, exist_ok=True)
            preview_base = preview_dir / output_path.stem
            if shutil.which("pdftoppm"):
                try:
                    subprocess.run(
                        [
                            "pdftoppm",
                            "-f",
                            "1",
                            "-l",
                            "2",
                            "-png",
                            str(output_path),
                            str(preview_base),
                        ],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except subprocess.CalledProcessError:
                    pass

            preview_path = preview_dir / f"{output_path.stem}-1.png"
            pattern_path = preview_dir / f"{output_path.stem}-2.png"
            if preview_path.exists():
                preview_image = f"{settings.MEDIA_URL}previews/{preview_path.name}"
            if pattern_path.exists():
                pattern_image = f"{settings.MEDIA_URL}previews/{pattern_path.name}"

            query = urlencode(
                {
                    "generated": "1",
                    "download_name": download_name or "",
                    "preview_image": preview_image or "",
                    "pattern_image": pattern_image or "",
                    "colors_used": str(colors_used) if colors_used is not None else "",
                    "grid_size_used": str(grid_size_used),
                    "aida_count_used": str(aida_count_used),
                }
            )
            return redirect(f"{reverse('index')}?{query}")
    else:
        form = PatternForm()
        if request.GET.get("generated") == "1":
            download_name = request.GET.get("download_name") or None
            preview_image = request.GET.get("preview_image") or None
            pattern_image = request.GET.get("pattern_image") or None

            colors_value = request.GET.get("colors_used")
            if colors_value and colors_value.isdigit():
                colors_used = int(colors_value)

            grid_value = request.GET.get("grid_size_used")
            if grid_value and grid_value.isdigit():
                grid_size_used = int(grid_value)

            aida_value = request.GET.get("aida_count_used")
            if aida_value and aida_value.isdigit():
                aida_count_used = int(aida_value)

    return render(
        request,
        "generator/index.html",
        {
            "form": form,
            "download_name": download_name,
            "preview_image": preview_image,
            "pattern_image": pattern_image,
            "colors_used": colors_used,
            "grid_size_used": grid_size_used,
            "aida_count_used": aida_count_used,
        },
    )
