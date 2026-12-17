from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.user_list, name="user_list"),
    path("novo/", views.user_create, name="user_create"),
    path("<int:pk>/editar/", views.user_update, name="user_update"),
    path("<int:pk>/senha/", views.user_password, name="user_password"),
]
