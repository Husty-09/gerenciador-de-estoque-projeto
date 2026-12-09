FROM python:3.14-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system app
COPY estoque estoque
COPY templates templates
COPY manage.py .
USER app
CMD ["gunicorn","--bind","0.0.0.0:8000","estoque.wsgi:application"]
