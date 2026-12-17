from django.urls import path

from . import views

app_name = "tickets"

# As rotas de categoria vêm antes de chamados/<int:pk>/.
urlpatterns = [
    path("chamados/", views.ticket_list, name="list"),
    path("chamados/novo/", views.ticket_create, name="create"),
    path("chamados/categorias/", views.category_list, name="category_list"),
    path("chamados/categorias/nova/", views.category_create, name="category_create"),
    path(
        "chamados/categorias/<int:pk>/editar/",
        views.category_update,
        name="category_update",
    ),
    path("chamados/<int:pk>/", views.ticket_detail, name="detail"),
    path("chamados/<int:pk>/editar/", views.ticket_update, name="update"),
]
