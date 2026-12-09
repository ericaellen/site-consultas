import unicodedata

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EspecialidadeForm, MedicoCadastroForm, MedicoForm
from .models import Especialidade, Medico


@login_required
@permission_required('medico.view_medico', raise_exception=True)
def painel(request):
    if not request.user.groups.filter(name='Médicos').exists():
        raise PermissionDenied

    return render(request, 'medico/painel.html')


@login_required
@permission_required('medico.view_especialidade', raise_exception=True)
def lista_especialidades(request):
    # Busca todas as especialidades cadastradas para mostrar na lista.
    especialidades = Especialidade.objects.all()
    return render(request, 'medico/especialidades/lista.html', {'especialidades': especialidades})


@login_required
@permission_required('medico.add_especialidade', raise_exception=True)
def adicionar_especialidade(request):
    # Se o formulário foi enviado, usa os dados recebidos para criar a especialidade.
    if request.method == 'POST':
        form = EspecialidadeForm(request.POST)
        # Só salva no banco quando os dados passaram pela validação do ModelForm.
        if form.is_valid():
            form.save()
            messages.success(request, 'Especialidade cadastrada com sucesso.')
            return redirect('medico:lista_especialidades')
        messages.error(request, 'Não foi possível cadastrar a especialidade. Verifique os dados informados.')
    else:
        # Em uma visita normal (GET), exibe um formulário vazio.
        form = EspecialidadeForm()

    # Mostra o formulário vazio ou, se houver erros, o formulário com as mensagens de validação.
    return render(request, 'medico/especialidades/formulario.html', {
        'form': form,
        'titulo': 'Adicionar especialidade'
    })


@login_required
@permission_required('medico.view_especialidade', raise_exception=True)
def detalhar_especialidade(request, id):
    # Busca a especialidade pelo ID recebido na URL.
    especialidade = get_object_or_404(Especialidade, id=id)
    # Envia o registro encontrado ao template para exibir seus dados.
    return render(request, 'medico/especialidades/detalhar.html', {'especialidade': especialidade})


@login_required
@permission_required('medico.change_especialidade', raise_exception=True)
def editar_especialidade(request, id):
    # Busca o registro que será alterado.
    especialidade = get_object_or_404(Especialidade, id=id)
    if request.method == 'POST':
        # Associa os dados enviados ao registro existente, em vez de criar outro.
        form = EspecialidadeForm(request.POST, instance=especialidade)
        if form.is_valid():
            form.save()
            messages.success(request, 'Especialidade atualizada com sucesso.')
            return redirect('medico:lista_especialidades')
        messages.error(request, 'Não foi possível atualizar a especialidade. Verifique os dados informados.')
    else:
        # No GET, mostra o formulário preenchido com os dados atuais.
        form = EspecialidadeForm(instance=especialidade)

    # Exibe o formulário de edição e possíveis erros de validação.
    return render(request, 'medico/especialidades/formulario.html', {
        'form': form,
        'titulo': 'Editar especialidade',
        'especialidade': especialidade
    })


@login_required
@permission_required('medico.delete_especialidade', raise_exception=True)
def excluir_especialidade(request, id):
    # Busca o registro que será exibido na página de confirmação.
    especialidade = get_object_or_404(Especialidade, id=id)
    if request.method == 'POST':
        especialidade.delete()
        messages.success(request, 'Especialidade excluída com sucesso.')
        return redirect('medico:lista_especialidades')

    # No GET, apenas mostra a confirmação; ainda não exclui o registro.
    return render(request, 'medico/especialidades/excluir.html', {'especialidade': especialidade})

#PARTE DE MEDICOS
@login_required
@permission_required('medico.view_medico', raise_exception=True)
def lista_medicos(request):
    # Busca os médicos cadastrados para mostrar na lista.
    medicos = Medico.objects.all()
    return render(request, 'medico/lista.html', {'medicos': medicos})


@login_required
@permission_required('medico.add_medico', raise_exception=True)
def adicionar_medico(request):
    if request.method == 'POST':
        form = MedicoCadastroForm(request.POST)
        if form.is_valid():
            pessoa = form.cleaned_data['pessoa']
            primeiro_nome = pessoa.nome.strip().split()[0]
            base_username = unicodedata.normalize('NFKD', primeiro_nome).encode('ascii', 'ignore').decode('ascii').lower()
            base_username = base_username or 'medico'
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
            grupo, _ = Group.objects.get_or_create(name='Médicos')
            usuario.groups.add(grupo)
            Medico.objects.create(
                pessoa_ptr=pessoa,
                nome=pessoa.nome,
                nascimento=pessoa.nascimento,
                sexo=pessoa.sexo,
                cpf=pessoa.cpf,
                telefone=pessoa.telefone,
                email=pessoa.email,
                crm=form.cleaned_data['crm'],
                usuario=usuario,
            )
            messages.success(request, 'Médico cadastrado com sucesso. Senha inicial: senha1234.')
            return redirect('medico:lista_medicos')
        messages.error(request, 'Não foi possível cadastrar o médico. Verifique os dados informados.')
    else:
        form = MedicoCadastroForm()

    return render(request, 'medico/formulario.html', {
        'form': form,
        'titulo': 'Adicionar médico'
    })


@login_required
@permission_required('medico.view_medico', raise_exception=True)
def detalhar_medico(request, id):
    # Busca o médico pelo ID e envia seus dados ao template.
    medico = get_object_or_404(Medico, id=id)
    return render(request, 'medico/detalhar.html', {'medico': medico})


@login_required
@permission_required('medico.change_medico', raise_exception=True)
def editar_medico(request, id):
    # Busca o médico que será editado.
    medico = get_object_or_404(Medico, id=id)
    if request.method == 'POST':
        # Usa a instância existente para atualizar, em vez de criar outro médico.
        form = MedicoForm(request.POST, instance=medico)
        if form.is_valid():
            medico = form.save()
            # Atualiza as especialidades associadas ao médico.
            medico.especialidades.set(form.cleaned_data['especialidades'])
            messages.success(request, 'Médico atualizado com sucesso.')
            return redirect('medico:lista_medicos')
        messages.error(request, 'Não foi possível atualizar o médico. Verifique os dados informados.')
    else:
        # Preenche o formulário com os dados atuais do médico.
        form = MedicoForm(instance=medico)
        form.fields['especialidades'].initial = medico.especialidades.all()

    return render(request, 'medico/formulario.html', {
        'form': form,
        'titulo': 'Editar médico'
    })


@login_required
@permission_required('medico.delete_medico', raise_exception=True)
def excluir_medico(request, id):
    # Busca o médico que será exibido na confirmação.
    medico = get_object_or_404(Medico, id=id)
    if request.method == 'POST':
        try:
            medico.delete()
        except ProtectedError:
            erro = 'Não é possível excluir este médico porque ele possui consultas.'
            messages.error(request, erro)
            return render(request, 'medico/excluir.html', {
                'medico': medico,
                'erro': erro,
            })
        messages.success(request, 'Médico excluído com sucesso.')
        return redirect('medico:lista_medicos')

    # No GET, só mostra a confirmação; ainda não exclui.
    return render(request, 'medico/excluir.html', {'medico': medico})
