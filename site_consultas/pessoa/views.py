from django.db.models.deletion import ProtectedError
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.http import HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PessoaForm, RecepcionistaForm
from .models import Pessoa, Recepcionista


def index(request):
    # Busca todas as pessoas para mostrar na lista.
    pessoas = Pessoa.objects.all()
    return render(request, 'pessoa/lista.html', {'pessoas': pessoas})


def detail(request, id):
    # Busca a pessoa pelo ID; se não existir, responde com página não encontrada.
    try:
        pessoa = Pessoa.objects.get(id=id)
    except Pessoa.DoesNotExist:
        return HttpResponseNotFound('Pessoa não encontrada.')

    return render(request, 'pessoa/detalhar.html', {'pessoa': pessoa})


def add(request):
    # No envio, valida os dados antes de salvar a pessoa.
    if request.method == 'POST':
        form = PessoaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('/pessoa/')
    else:
        # Ao abrir a página, mostra um formulário vazio.
        form = PessoaForm()

    return render(request, 'pessoa/formulario.html', {
        'form': form,
        'titulo': 'Adicionar pessoa'
    })


def edit(request, id):
    # Busca a pessoa que será editada.
    try:
        pessoa = Pessoa.objects.get(id=id)
    except Pessoa.DoesNotExist:
        return HttpResponseNotFound('Pessoa não encontrada.')

    if request.method == 'POST':
        # Usa a pessoa existente para atualizar, em vez de criar outra.
        form = PessoaForm(request.POST, instance=pessoa)
        if form.is_valid():
            form.save()
            return redirect('/pessoa/')
    else:
        # Preenche o formulário com os dados atuais da pessoa.
        form = PessoaForm(instance=pessoa)

    return render(request, 'pessoa/formulario.html', {
        'form': form,
        'titulo': 'Editar pessoa'
    })


def delete(request, id):
    # Busca a pessoa que será mostrada na confirmação.
    try:
        pessoa = Pessoa.objects.get(id=id)
    except Pessoa.DoesNotExist:
        return HttpResponseNotFound('Pessoa não encontrada.')

    if request.method == 'POST':
        try:
            pessoa.delete()
        except ProtectedError:
            # O banco impede a exclusão enquanto houver consultas relacionadas.
            return render(request, 'pessoa/deletar.html', {
                'pessoa': pessoa,
                'erro': 'Não é possível excluir esta pessoa porque há consultas vinculadas.'
            })
        return redirect('/pessoa/')

    # No GET, só mostra a confirmação; ainda não exclui.
    return render(request, 'pessoa/deletar.html', {'pessoa': pessoa})


def toList(request):
    # Mantém a rota /list/ exibindo a mesma lista de pessoas.
    pessoas = Pessoa.objects.all()
    return render(request, 'pessoa/lista.html', {'pessoas': pessoas})


def lista_recepcionistas(request):
    recepcionistas = Recepcionista.objects.select_related('usuario').all()
    return render(request, 'recepcionista/lista.html', {
        'recepcionistas': recepcionistas,
    })


def adicionar_recepcionista(request):
    if request.method == 'POST':
        form = RecepcionistaForm(request.POST)
        conta_form = UserCreationForm(request.POST, prefix='conta')
        form_valida = form.is_valid()
        conta_valida = conta_form.is_valid()

        if form_valida and conta_valida:
            with transaction.atomic():
                recepcionista = form.save(commit=False)
                usuario = conta_form.save(commit=False)
                usuario.email = recepcionista.email
                usuario.save()
                recepcionista.usuario = usuario
                recepcionista.save()
            return redirect('lista_recepcionistas')
    else:
        form = RecepcionistaForm()
        conta_form = UserCreationForm(prefix='conta')

    return render(request, 'recepcionista/formulario.html', {
        'form': form,
        'conta_form': conta_form,
        'titulo': 'Adicionar recepcionista',
    })


def detalhar_recepcionista(request, id):
    recepcionista = get_object_or_404(
        Recepcionista.objects.select_related('usuario'),
        id=id,
    )
    return render(request, 'recepcionista/detalhar.html', {
        'recepcionista': recepcionista,
    })


def editar_recepcionista(request, id):
    recepcionista = get_object_or_404(Recepcionista, id=id)
    if request.method == 'POST':
        form = RecepcionistaForm(request.POST, instance=recepcionista)
        if form.is_valid():
            form.save()
            return redirect('lista_recepcionistas')
    else:
        form = RecepcionistaForm(instance=recepcionista)

    return render(request, 'recepcionista/formulario.html', {
        'form': form,
        'titulo': 'Editar recepcionista',
        'recepcionista': recepcionista,
    })


def excluir_recepcionista(request, id):
    recepcionista = get_object_or_404(Recepcionista, id=id)
    if request.method == 'POST':
        with transaction.atomic():
            usuario = recepcionista.usuario
            recepcionista.delete()
            if usuario is not None:
                usuario.is_active = False
                usuario.save(update_fields=['is_active'])
        return redirect('lista_recepcionistas')

    return render(request, 'recepcionista/excluir.html', {
        'recepcionista': recepcionista,
    })
