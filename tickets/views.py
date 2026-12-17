from django.shortcuts import render

# Provisório: só renderizam o template. As views reais vêm nas Fases 4 e 7.


def ticket_list(request):
    return render(request, "tickets/ticket_list.html")


def ticket_create(request):
    return render(request, "tickets/ticket_form.html")


def ticket_detail(request, pk):
    return render(request, "tickets/ticket_detail.html")


def ticket_update(request, pk):
    return render(request, "tickets/ticket_form.html")


def category_list(request):
    return render(request, "tickets/category_list.html")


def category_create(request):
    return render(request, "tickets/category_form.html")


def category_update(request, pk):
    return render(request, "tickets/category_form.html")
