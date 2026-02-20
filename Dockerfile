FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY cross_stitch/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY cross_stitch/ /app/

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "cross_stitch.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "4", "--timeout", "120"]
