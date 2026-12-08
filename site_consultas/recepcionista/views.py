from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RecepcionistaForm
from .models import Recepcionista


def lista_recepcionistas(request):
    recepcionistas = Recepcionista.objects.all()
    return render(
        request,
        'recepcionista/lista.html',
        {'recepcionistas': recepcionistas},
    )


def detalhar_recepcionista(request, id):
    recepcionista = get_object_or_404(Recepcionista, id=id)
    return render(
        request,
        'recepcionista/detalhar.html',
        {'recepcionista': recepcionista},
    )


def adicionar_recepcionista(request):
    if request.method == 'POST':
        form = RecepcionistaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Recepcionista cadastrado com sucesso.')
            return redirect('recepcionista:lista_recepcionistas')
        messages.error(
            request,
            'Não foi possível cadastrar o recepcionista. Verifique os dados informados.',
        )
    else:
        form = RecepcionistaForm()

    return render(request, 'recepcionista/formulario.html', {
        'form': form,
        'titulo': 'Adicionar recepcionista',
    })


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
