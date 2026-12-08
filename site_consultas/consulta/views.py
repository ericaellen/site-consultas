from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ConsultaForm
from .models import Consulta


@login_required
@permission_required('consulta.view_consulta', raise_exception=True)
def lista_consultas(request):
    # Busca todas as consultas para mostrar na lista.
    consultas = Consulta.objects.all()
    if request.user.groups.filter(name='Médicos').exists():
        consultas = consultas.filter(medico__usuario=request.user)
    return render(request, 'consulta/lista.html', {'consultas': consultas})


@login_required
@permission_required('consulta.view_consulta', raise_exception=True)
def detalhar_consulta(request, id):
    consultas = Consulta.objects.all()
    if request.user.groups.filter(name='Médicos').exists():
        consultas = consultas.filter(medico__usuario=request.user)
    consulta = get_object_or_404(consultas, id=id)
    return render(request, 'consulta/detalhar.html', {'consulta': consulta})


@login_required
@permission_required('consulta.add_consulta', raise_exception=True)
def adicionar_consulta(request):
    # No envio, valida os dados antes de salvar a consulta.
    if request.method == 'POST':
        form = ConsultaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Consulta cadastrada com sucesso.')
            return redirect('consulta:lista_consultas')
        messages.error(request, 'Não foi possível cadastrar a consulta. Verifique os dados informados.')
    else:
        # Ao abrir a página, mostra um formulário vazio.
        form = ConsultaForm()

    return render(request, 'consulta/adicionar.html', {
        'form': form,
        'titulo': 'Adicionar consulta'
    })


@login_required
@permission_required('consulta.change_consulta', raise_exception=True)
def editar_consulta(request, id):
    consulta = get_object_or_404(Consulta, id=id)
    if request.method == 'POST':
        # Usa a consulta existente para atualizar, em vez de criar outra.
        form = ConsultaForm(request.POST, instance=consulta)
        if form.is_valid():
            form.save()
            messages.success(request, 'Consulta atualizada com sucesso.')
            return redirect('consulta:lista_consultas')
        messages.error(request, 'Não foi possível atualizar a consulta. Verifique os dados informados.')
    else:
        # Preenche o formulário com os dados atuais da consulta.
        form = ConsultaForm(instance=consulta)

    return render(request, 'consulta/editar.html', {
        'form': form,
        'titulo': 'Editar consulta'
    })


@login_required
@permission_required('consulta.delete_consulta', raise_exception=True)
def excluir_consulta(request, id):
    consulta = get_object_or_404(Consulta, id=id)
    if request.method == 'POST':
        try:
            consulta.delete()
        except ProtectedError:
            erro = 'Não é possível excluir esta consulta porque há um prontuário vinculado.'
            messages.error(request, erro)
            return render(request, 'consulta/deletar.html', {
                'consulta': consulta,
                'erro': erro,
            })
        messages.success(request, 'Consulta excluída com sucesso.')
        return redirect('consulta:lista_consultas')

    # No GET, só mostra a confirmação; ainda não exclui.
    return render(request, 'consulta/deletar.html', {'consulta': consulta})
