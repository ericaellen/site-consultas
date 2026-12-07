
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.conf import settings


def index(request):
    return render(request, 'index.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect(settings.LOGIN_REDIRECT_URL)

        return render(request, 'autenticacao/login.html', {
            'erro': 'Usuário ou senha inválidos.'
        })

    return render(request, 'autenticacao/login.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)

    return redirect(settings.LOGOUT_REDIRECT_URL)
