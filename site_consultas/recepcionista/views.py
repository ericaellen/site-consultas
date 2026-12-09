import unicodedata

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RecepcionistaCadastroForm, RecepcionistaForm
from .models import Recepcionista


@login_required
def painel(request):
    if not request.user.groups.filter(name='Recepção').exists():
        raise PermissionDenied

    return render(request, 'recepcionista/painel.html')


@login_required
@permission_required('recepcionista.view_recepcionista', raise_exception=True)
def lista_recepcionistas(request):
    recepcionistas = Recepcionista.objects.all()
    return render(
        request,
        'recepcionista/lista.html',
        {'recepcionistas': recepcionistas},
    )


@login_required
@permission_required('recepcionista.view_recepcionista', raise_exception=True)
def detalhar_recepcionista(request, id):
    recepcionista = get_object_or_404(Recepcionista, id=id)
    return render(
        request,
        'recepcionista/detalhar.html',
        {'recepcionista': recepcionista},
    )


@login_required
@permission_required('recepcionista.add_recepcionista', raise_exception=True)
def adicionar_recepcionista(request):
    if request.method == 'POST':
        form = RecepcionistaCadastroForm(request.POST)
        if form.is_valid():
            pessoa = form.cleaned_data['pessoa']
            primeiro_nome = pessoa.nome.strip().split()[0]
            base_username = unicodedata.normalize('NFKD', primeiro_nome).encode('ascii', 'ignore').decode('ascii').lower()
            base_username = base_username or 'recepcionista'
            username = base_username
            contador = 2
            while get_user_model().objects.filter(username=username).exists():
                username = f'{base_username}{contador}'
                contador += 1

            usuario = get_user_model().objects.create_user(
                username=username,
                email=pessoa.email,
                password='senha1234',
            )
            grupo, _ = Group.objects.get_or_create(name='Recepção')
            usuario.groups.add(grupo)
            Recepcionista.objects.create(
                pessoa_ptr=pessoa,
                nome=pessoa.nome,
                nascimento=pessoa.nascimento,
                sexo=pessoa.sexo,
                cpf=pessoa.cpf,
                telefone=pessoa.telefone,
                email=pessoa.email,
                usuario=usuario,
            )
            messages.success(request, 'Recepcionista cadastrado com sucesso. Senha inicial: senha1234.')
            return redirect('recepcionista:lista_recepcionistas')
        messages.error(
            request,
            'Não foi possível cadastrar o recepcionista. Verifique os dados informados.',
        )
    else:
        form = RecepcionistaCadastroForm()

    return render(request, 'recepcionista/formulario.html', {
        'form': form,
        'titulo': 'Adicionar recepcionista',
    })


@login_required
@permission_required('recepcionista.change_recepcionista', raise_exception=True)
def editar_recepcionista(request, id):
    recepcionista = get_object_or_404(Recepcionista, id=id)
    if request.method == 'POST':
        form = RecepcionistaForm(request.POST, instance=recepcionista)
        if form.is_valid():
            form.save()
            messages.success(request, 'Recepcionista atualizado com sucesso.')
            return redirect('recepcionista:lista_recepcionistas')
        messages.error(
            request,
            'Não foi possível atualizar o recepcionista. Verifique os dados informados.',
        )
    else:
        form = RecepcionistaForm(instance=recepcionista)

    return render(request, 'recepcionista/formulario.html', {
        'form': form,
        'titulo': 'Editar recepcionista',
    })


@login_required
@permission_required('recepcionista.delete_recepcionista', raise_exception=True)
def excluir_recepcionista(request, id):
    recepcionista = get_object_or_404(Recepcionista, id=id)
    if request.method == 'POST':
        recepcionista.delete()
        messages.success(request, 'Recepcionista excluído com sucesso.')
        return redirect('recepcionista:lista_recepcionistas')

    return render(
        request,
        'recepcionista/excluir.html',
        {'recepcionista': recepcionista},
    )
