"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
"""

from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    # Temporária (Fase 1.3): na Fase 8.1 o template passa a ser home.html
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path(
        "contas/login/",
        auth_views.LoginView.as_view(template_name="accounts/login.html"),
        name="login",
    ),
    path("contas/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("chamados/usuarios/", include("accounts.urls")),
    path("", include("tickets.urls")),
]
