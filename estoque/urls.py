from django.urls import path
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from .api import api

@ensure_csrf_cookie
def inicio(request):
    return render(request, "inicio.html")

urlpatterns = [path("", inicio), path("api/", api.urls)]
