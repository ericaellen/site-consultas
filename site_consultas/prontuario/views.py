from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProntuarioForm
from .models import Prontuario


def lista_prontuarios(request):
    prontuarios = Prontuario.objects.select_related(
        'consulta__pessoa',
        'consulta__medico',
    )
    return render(request, 'prontuario/lista.html', {
        'prontuarios': prontuarios,
    })


def detalhar_prontuario(request, id):
    prontuario = get_object_or_404(
        Prontuario.objects.select_related('consulta__pessoa', 'consulta__medico'),
        id=id,
    )
    return render(request, 'prontuario/detalhar.html', {
        'prontuario': prontuario,
    })


def adicionar_prontuario(request):
    if request.method == 'POST':
        form = ProntuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prontuário cadastrado com sucesso.')
            return redirect('prontuario:lista_prontuarios')
        messages.error(request, 'Não foi possível cadastrar o prontuário. Verifique os dados.')
    else:
        form = ProntuarioForm()

    return render(request, 'prontuario/formulario.html', {
        'form': form,
        'titulo': 'Adicionar prontuário',
    })


def editar_prontuario(request, id):
    prontuario = get_object_or_404(Prontuario, id=id)
    if request.method == 'POST':
        form = ProntuarioForm(request.POST, instance=prontuario)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prontuário atualizado com sucesso.')
            return redirect('prontuario:lista_prontuarios')
        messages.error(request, 'Não foi possível atualizar o prontuário. Verifique os dados.')
    else:
        form = ProntuarioForm(instance=prontuario)

    return render(request, 'prontuario/formulario.html', {
        'form': form,
        'titulo': 'Editar prontuário',
    })


def excluir_prontuario(request, id):
    prontuario = get_object_or_404(Prontuario, id=id)
    if request.method == 'POST':
        prontuario.delete()
        messages.success(request, 'Prontuário excluído com sucesso.')
        return redirect('prontuario:lista_prontuarios')

    return render(request, 'prontuario/deletar.html', {
        'prontuario': prontuario,
    })
