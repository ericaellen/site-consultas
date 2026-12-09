from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from medico.models import Medico
from recepcionista.models import Recepcionista


def index(request):
    return render(request, 'index.html', {'is_homepage': True})


def permission_denied(request, exception=None):
    return render(request, '403.html', status=403)


def login_view(request):
    if request.method == 'POST':
        cpf = ''.join(filter(str.isdigit, request.POST.get('username', '').strip()))
        password = request.POST.get('password', '')

        usuario_vinculado = None
        if len(cpf) == 11:
            medico = Medico.objects.select_related('usuario').filter(cpf=cpf).first()
            if medico and medico.usuario:
                usuario_vinculado = medico.usuario
            if usuario_vinculado is None:
                recepcionista = Recepcionista.objects.select_related('usuario').filter(cpf=cpf).first()
                if recepcionista and recepcionista.usuario:
                    usuario_vinculado = recepcionista.usuario

            if cpf == '00000000000':
                usuario_vinculado = get_user_model().objects.filter(
                    username='admin',
                    is_superuser=True,
                    is_active=True,
                ).first()

        user = None
        if usuario_vinculado:
            user = authenticate(request, username=usuario_vinculado.username, password=password)

        if user is not None:
            login(request, user)
            if user.groups.filter(name='Recepção').exists():
                return redirect('recepcionista:painel')
            if user.groups.filter(name='Médicos').exists():
                return redirect('medico:painel')
            return redirect(settings.LOGIN_REDIRECT_URL)

        return render(request, 'autenticacao/login.html', {
            'erro': 'Usuário ou senha inválidos.',
        })

    return render(request, 'autenticacao/login.html')


@require_POST
def logout_view(request):
    logout(request)
    return redirect(settings.LOGOUT_REDIRECT_URL)