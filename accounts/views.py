from django.shortcuts import render


def user_list(request):
    return render(request, "accounts/user_list.html")


def user_create(request):
    return render(request, "accounts/user_form.html")


def user_update(request, pk):
    return render(request, "accounts/user_form.html")


def user_password(request, pk):
    return render(request, "accounts/user_password.html")
