from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProntuarioForm
from .models import Prontuario


@login_required
@permission_required('prontuario.view_prontuario', raise_exception=True)
def lista_prontuarios(request):
    prontuarios = Prontuario.objects.select_related(
        'consulta__pessoa',
        'consulta__medico',
    )
    return render(request, 'prontuario/lista.html', {
        'prontuarios': prontuarios,
    })


@login_required
@permission_required('prontuario.view_prontuario', raise_exception=True)
def detalhar_prontuario(request, id):
    prontuario = get_object_or_404(
        Prontuario.objects.select_related('consulta__pessoa', 'consulta__medico'),
        id=id,
    )
    return render(request, 'prontuario/detalhar.html', {
        'prontuario': prontuario,
    })


@login_required
@permission_required('prontuario.add_prontuario', raise_exception=True)
def adicionar_prontuario(request):
    if request.method == 'POST':
        form = ProntuarioForm(request.POST, usuario=request.user)
        if form.is_valid():
            with transaction.atomic():
                prontuario = form.save()
                consulta = prontuario.consulta
                if consulta.status == 'agendada':
                    consulta.status = 'realizada'
                    consulta.save(update_fields=['status'])
            messages.success(request, 'Prontuário cadastrado com sucesso.')
            return redirect('prontuario:lista_prontuarios')
        messages.error(request, 'Não foi possível cadastrar o prontuário. Verifique os dados.')
    else:
        form = ProntuarioForm(usuario=request.user)

    return render(request, 'prontuario/formulario.html', {
        'form': form,
        'titulo': 'Adicionar prontuário',
    })


@login_required
@permission_required('prontuario.change_prontuario', raise_exception=True)
def editar_prontuario(request, id):
    prontuario = get_object_or_404(Prontuario, id=id)
    if request.method == 'POST':
        form = ProntuarioForm(request.POST, instance=prontuario, usuario=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prontuário atualizado com sucesso.')
            return redirect('prontuario:lista_prontuarios')
        messages.error(request, 'Não foi possível atualizar o prontuário. Verifique os dados.')
    else:
        form = ProntuarioForm(instance=prontuario, usuario=request.user)

    return render(request, 'prontuario/formulario.html', {
        'form': form,
        'titulo': 'Editar prontuário',
    })


@login_required
@permission_required('prontuario.delete_prontuario', raise_exception=True)
def excluir_prontuario(request, id):
    prontuario = get_object_or_404(Prontuario, id=id)
    if request.method == 'POST':
        prontuario.delete()
        messages.success(request, 'Prontuário excluído com sucesso.')
        return redirect('prontuario:lista_prontuarios')

    return render(request, 'prontuario/deletar.html', {
        'prontuario': prontuario,
    })
