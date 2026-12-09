from datetime import datetime
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from consulta.models import Consulta
from medico.models import Especialidade, Medico
from pessoa.models import Pessoa
from .models import Recepcionista


class RecepcionistaViewsTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            username='admin-recepcionista-teste',
            email='admin-recepcionista@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(admin)

    def test_crud_recepcionista(self):
        pessoa = Pessoa.objects.create(
            nome='Recepcionista Teste',
            nascimento=datetime(1995, 5, 10).date(),
            cpf='98765432100',
            telefone='11988887777',
            email='recepcionista@example.com',
            sexo='F',
        )

        response = self.client.post(
            reverse('recepcionista:adicionar_recepcionista'),
            {'pessoa': pessoa.id},
            follow=True,
        )
        self.assertContains(response, 'Recepcionista cadastrado com sucesso.')
        recepcionista = Recepcionista.objects.get(cpf=pessoa.cpf)
        self.assertEqual(recepcionista.usuario.username, pessoa.cpf)
        self.assertTrue(recepcionista.usuario.check_password('senha1234'))
        self.assertTrue(recepcionista.usuario.groups.filter(name='Recepção').exists())

        data = {
            'usuario': recepcionista.usuario_id,
        }

        response = self.client.get(reverse('recepcionista:lista_recepcionistas'))
        self.assertContains(response, 'card shadow-sm')
        self.assertContains(response, 'btn btn-primary btn-add')

        response = self.client.post(
            reverse('recepcionista:editar_recepcionista', args=[recepcionista.id]),
            data,
            follow=True,
        )
        self.assertContains(response, 'Recepcionista atualizado com sucesso.')

        response = self.client.get(
            reverse('recepcionista:detalhar_recepcionista', args=[recepcionista.id])
        )
        self.assertContains(response, 'Recepcionista Teste')
        self.assertContains(response, 'card shadow-sm')

        response = self.client.get(
            reverse('recepcionista:excluir_recepcionista', args=[recepcionista.id])
        )
        self.assertContains(response, 'card border-danger shadow-sm')
        response = self.client.post(
            reverse('recepcionista:excluir_recepcionista', args=[recepcionista.id]),
            follow=True,
        )
        self.assertContains(response, 'Recepcionista excluído com sucesso.')
        self.assertFalse(Recepcionista.objects.filter(pk=recepcionista.id).exists())

    def test_missing_recepcionista_returns_404(self):
        for name in ('detalhar_recepcionista', 'editar_recepcionista', 'excluir_recepcionista'):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'recepcionista:{name}', args=[999]))
                self.assertEqual(response.status_code, 404)

    def test_recepcionista_add_form_uses_bootstrap_card_and_controls(self):
        response = self.client.get(reverse('recepcionista:adicionar_recepcionista'))

        self.assertContains(response, 'card shadow-sm')
        self.assertContains(response, 'form-control')
        self.assertContains(response, 'btn btn-primary')
        self.assertContains(response, 'name="pessoa"')
        self.assertNotContains(response, 'name="cpf"')


class CriarGruposCommandTests(TestCase):
    def test_command_creates_groups_with_exact_permissions_and_is_idempotent(self):
        call_command('criar_grupos')
        call_command('criar_grupos')

        permissoes_esperadas = {
            'Recepção': {
                ('pessoa', f'{acao}_pessoa')
                for acao in ('view', 'add', 'change', 'delete')
            } | {
                ('medico', 'view_medico'),
                ('medico', 'view_especialidade'),
            } | {
                ('consulta', f'{acao}_consulta')
                for acao in ('view', 'add', 'change', 'delete')
            },
            'Médicos': {
                ('pessoa', 'view_pessoa'),
                ('medico', 'view_medico'),
                ('medico', 'view_especialidade'),
                ('consulta', 'view_consulta'),
            } | {
                ('prontuario', f'{acao}_prontuario')
                for acao in ('view', 'add', 'change', 'delete')
            },
        }

        self.assertEqual(Group.objects.count(), 2)
        for nome, esperadas in permissoes_esperadas.items():
            with self.subTest(grupo=nome):
                grupo = Group.objects.get(name=nome)
                atuais = set(
                    grupo.permissions.values_list(
                        'content_type__app_label',
                        'codename',
                    )
                )
                self.assertSetEqual(atuais, esperadas)


class RolePermissionsTests(TestCase):
    def setUp(self):
        call_command('criar_grupos', stdout=StringIO())
        user_model = get_user_model()

        self.recepcao = user_model.objects.create_user(
            username='98765432100',
            password='senha1234',
        )
        self.recepcao.groups.add(Group.objects.get(name='Recepção'))
        Pessoa.objects.create(
            nome='Recepção Teste',
            nascimento=datetime(1990, 1, 1).date(),
            cpf='98765432100',
            telefone='11999999999',
            email='recepcao-teste@example.com',
            sexo='F',
        )
        Recepcionista.objects.create(
            pessoa_ptr=Pessoa.objects.get(cpf='98765432100'),
            nome='Recepção Teste',
            nascimento=datetime(1990, 1, 1).date(),
            cpf='98765432100',
            telefone='11999999999',
            email='recepcao-teste@example.com',
            sexo='F',
            usuario=self.recepcao,
        )

        self.medico = user_model.objects.create_user(
            username='teste-medico',
            password='senha-de-teste',
        )
        self.medico.groups.add(Group.objects.get(name='Médicos'))

        self.outro_usuario = user_model.objects.create_user(
            username='teste-sem-grupo',
            password='senha-de-teste',
        )

    def test_reception_login_redirects_to_dashboard_with_allowed_sections(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': '98765432100',
                'password': 'senha1234',
            },
        )

        self.assertRedirects(response, reverse('recepcionista:painel'))
        response = self.client.get(reverse('recepcionista:painel'))
        self.assertContains(response, 'Painel da Recepção')
        self.assertContains(response, '<footer class="footer">', html=False)
        self.assertContains(response, 'Listar pessoas')
        self.assertContains(response, 'Listar consultas')
        self.assertContains(response, 'Criar pessoa')
        self.assertContains(response, 'Criar consulta')
        self.assertContains(response, 'Pessoas')
        self.assertContains(response, 'Consultas')
        self.assertContains(response, 'Listar médicos')
        self.assertContains(response, 'Listar recepcionistas')
        self.assertContains(response, reverse('medico:lista_medicos'))
        self.assertContains(response, reverse('recepcionista:lista_recepcionistas'))
        self.assertNotContains(response, 'Prontuários')
        self.assertNotContains(response, 'Faça um agendamento')
        self.assertNotContains(response, 'Início')

        response = self.client.get(reverse('pessoa:lista_pessoas'))
        self.assertNotContains(response, 'Prontuários')

    def test_login_rejects_username(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'teste-recepcao', 'password': 'senha-de-teste'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Usuário ou senha inválidos.')

    def test_login_accepts_admin_cpf(self):
        admin = get_user_model().objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='senha1234',
        )

        response = self.client.post(
            reverse('login'),
            {'username': '000.000.000-00', 'password': 'senha1234'},
        )

        self.assertRedirects(response, reverse('index'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_accepts_cpf_from_linked_receptionist(self):
        pessoa = Pessoa.objects.create(
            nome='Recepcionista CPF',
            nascimento=datetime(1990, 1, 1).date(),
            cpf='12345678900',
            telefone='11999999999',
            email='recepcionista-cpf@example.com',
            sexo='F',
        )
        usuario = get_user_model().objects.create_user(
            username=pessoa.cpf,
            password='senha1234',
            email=pessoa.email,
        )
        usuario.groups.add(Group.objects.get(name='Recepção'))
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

        response = self.client.post(
            reverse('login'),
            {'username': '123.456.789-00', 'password': 'senha1234'},
        )

        self.assertRedirects(response, reverse('recepcionista:painel'))

    def test_other_groups_keep_the_existing_navigation(self):
        self.client.force_login(self.outro_usuario)
        response = self.client.get(reverse('index'))

        self.assertContains(response, '<footer class="footer">', html=False)
        self.assertContains(response, 'Prontuários')
        self.assertContains(response, 'Recepcionistas')
        self.assertNotContains(response, 'Painel Médico')

    def test_login_page_does_not_render_footer(self):
        response = self.client.get(reverse('login'))

        self.assertNotContains(response, '<footer class="footer">', html=False)

    def test_doctor_login_redirects_to_the_permission_scoped_dashboard(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'teste-medico',
                'password': 'senha-de-teste',
            },
        )

        self.assertRedirects(response, reverse('medico:painel'))
        response = self.client.get(reverse('medico:painel'))
        self.assertContains(response, 'Painel Médico')
        self.assertContains(response, '<footer class="footer">', html=False)
        for label in (
            'Listar pessoas',
            'Listar médicos',
            'Listar especialidades',
            'Listar consultas',
            'Listar prontuários',
            'Criar prontuário',
        ):
            with self.subTest(label=label):
                self.assertContains(response, label)

        for route in (
            'pessoa:adicionar_pessoa',
            'medico:adicionar_medico',
            'medico:adicionar_especialidade',
            'consulta:adicionar_consulta',
            'recepcionista:lista_recepcionistas',
        ):
            with self.subTest(route=route):
                self.assertNotContains(response, reverse(route))
        self.assertNotContains(response, 'Faça um agendamento')
        self.assertNotContains(response, 'Início')

    def test_linking_receptionist_profile_grants_access_to_the_user(self):
        user = get_user_model().objects.create_user(
            username='teste-recepcionista-vinculado',
            password='senha-de-teste',
        )
        Recepcionista.objects.create(
            nome='Recepcionista Vinculada',
            nascimento='1995-05-10',
            cpf='98765432100',
            telefone='11988887777',
            email='vinculada@example.com',
            sexo='F',
            usuario=user,
        )

        self.client.force_login(user)
        response = self.client.get(reverse('pessoa:lista_pessoas'))

        self.assertEqual(response.status_code, 200)
        response = self.client.post(
            reverse('login'),
            {'username': user.username, 'password': 'senha-de-teste'},
        )
        self.assertRedirects(response, reverse('recepcionista:painel'))

    def test_linking_doctor_profile_grants_access_to_the_user(self):
        user = get_user_model().objects.create_user(
            username='teste-medico-vinculado',
            password='senha-de-teste',
        )
        Medico.objects.create(
            nome='Médico Vinculado',
            nascimento='1980-01-01',
            cpf='12345678912',
            telefone='11988887777',
            email='medico-vinculado@example.com',
            sexo='M',
            crm='CRM-VINCULADO',
            usuario=user,
        )

        self.assertTrue(user.groups.filter(name='Médicos').exists())
        response = self.client.post(
            reverse('login'),
            {'username': user.username, 'password': 'senha-de-teste'},
        )
        self.assertRedirects(response, reverse('medico:painel'))

    def test_dashboard_is_restricted_to_reception_group(self):
        self.client.force_login(self.medico)
        response = self.client.get(reverse('recepcionista:painel'))

        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, '403.html')

    def test_doctor_dashboard_is_restricted_to_doctor_group(self):
        self.client.force_login(self.recepcao)
        response = self.client.get(reverse('medico:painel'))

        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, '403.html')

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse('pessoa:lista_pessoas'))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            f"{reverse('login')}?next={reverse('pessoa:lista_pessoas')}",
        )

    def test_recepcao_can_manage_people_and_consultas_but_gets_403_elsewhere(self):
        self.client.force_login(self.recepcao)
        allowed_views = (
            'pessoa:lista_pessoas',
            'pessoa:adicionar_pessoa',
            'medico:lista_medicos',
            'medico:lista_especialidades',
            'consulta:lista_consultas',
            'consulta:adicionar_consulta',
        )
        for name in allowed_views:
            with self.subTest(view=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

        for name in (
            'pessoa:detalhar_pessoa',
            'pessoa:editar_pessoa',
            'pessoa:excluir_pessoa',
            'consulta:detalhar_consulta',
            'consulta:editar_consulta',
            'consulta:excluir_consulta',
        ):
            with self.subTest(view=name):
                response = self.client.get(reverse(name, args=[999]))
                self.assertEqual(response.status_code, 404)

        denied_views = (
            'medico:adicionar_medico',
            'medico:adicionar_especialidade',
            'prontuario:lista_prontuarios',
            'recepcionista:lista_recepcionistas',
        )
        for name in denied_views:
            with self.subTest(view=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 403)
                self.assertTemplateUsed(response, '403.html')

    def test_medicos_can_view_clinical_data_and_manage_prontuarios_only(self):
        self.client.force_login(self.medico)
        allowed_views = (
            'medico:painel',
            'pessoa:lista_pessoas',
            'medico:lista_medicos',
            'medico:lista_especialidades',
            'consulta:lista_consultas',
            'prontuario:lista_prontuarios',
            'prontuario:adicionar_prontuario',
        )
        for name in allowed_views:
            with self.subTest(view=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

        denied_views = (
            'pessoa:adicionar_pessoa',
            'medico:adicionar_medico',
            'medico:adicionar_especialidade',
            'consulta:adicionar_consulta',
            'recepcionista:lista_recepcionistas',
        )
        for name in denied_views:
            with self.subTest(view=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 403)
                self.assertTemplateUsed(response, '403.html')

    def test_doctors_only_see_permitted_actions_on_read_only_sections(self):
        pessoa = Pessoa.objects.create(
            nome='Paciente para médico',
            nascimento='1990-01-01',
            cpf='12345678901',
            telefone='11988887777',
            email='paciente-medico@example.com',
            sexo='F',
        )
        especialidade = Especialidade.objects.create(nome='Clínica teste')
        medico = Medico.objects.create(
            nome='Médico para teste',
            nascimento='1980-01-01',
            cpf='12345678902',
            telefone='11988887778',
            email='medico-teste@example.com',
            sexo='M',
            crm='CRM-ROLE-TEST',
        )
        medico.especialidades.add(especialidade)
        consulta = Consulta.objects.create(
            dataHora=datetime(2025, 1, 1, 10, 0),
            status='agendada',
            pessoa=pessoa,
            medico=medico,
        )
        self.client.force_login(self.medico)

        pages = (
            (
                'pessoa:lista_pessoas',
                'pessoa:adicionar_pessoa',
                'pessoa:editar_pessoa',
                'pessoa:excluir_pessoa',
                pessoa.pk,
            ),
            (
                'medico:lista_medicos',
                'medico:adicionar_medico',
                'medico:editar_medico',
                'medico:excluir_medico',
                medico.pk,
            ),
            (
                'medico:lista_especialidades',
                'medico:adicionar_especialidade',
                'medico:editar_especialidade',
                'medico:excluir_especialidade',
                especialidade.pk,
            ),
        )
        for list_name, add_name, edit_name, delete_name, object_id in pages:
            with self.subTest(page=list_name):
                response = self.client.get(reverse(list_name))
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, reverse(add_name))
                self.assertNotContains(response, reverse(edit_name, args=[object_id]))
                self.assertNotContains(response, reverse(delete_name, args=[object_id]))

        response = self.client.get(reverse('consulta:lista_consultas'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, reverse('consulta:adicionar_consulta'))
        self.assertNotContains(
            response,
            reverse('consulta:editar_consulta', args=[consulta.pk]),
        )

        detail_pages = (
            ('pessoa:detalhar_pessoa', pessoa.pk, 'pessoa:editar_pessoa'),
            ('medico:detalhar_medico', medico.pk, 'medico:editar_medico'),
            (
                'medico:detalhar_especialidade',
                especialidade.pk,
                'medico:editar_especialidade',
            ),
            ('consulta:detalhar_consulta', consulta.pk, 'consulta:editar_consulta'),
        )
        for detail_name, object_id, edit_name in detail_pages:
            with self.subTest(page=detail_name):
                response = self.client.get(reverse(detail_name, args=[object_id]))
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, reverse(edit_name, args=[object_id]))

    def test_reception_only_sees_view_actions_for_medico_and_especialidade(self):
        especialidade = Especialidade.objects.create(nome='Especialidade para recepção')
        medico = Medico.objects.create(
            nome='Médico para recepção',
            nascimento='1980-01-01',
            cpf='12345678908',
            email='medico-recepcao@example.com',
            crm='CRM-RECEPCAO-TEST',
        )
        medico.especialidades.add(especialidade)
        self.client.force_login(self.recepcao)

        pages = (
            (
                'medico:lista_medicos',
                'medico:detalhar_medico',
                medico.pk,
                'medico:adicionar_medico',
                'medico:editar_medico',
                'medico:excluir_medico',
            ),
            (
                'medico:lista_especialidades',
                'medico:detalhar_especialidade',
                especialidade.pk,
                'medico:adicionar_especialidade',
                'medico:editar_especialidade',
                'medico:excluir_especialidade',
            ),
        )
        for list_name, detail_name, object_id, add_name, edit_name, delete_name in pages:
            with self.subTest(page=list_name):
                response = self.client.get(reverse(list_name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, reverse(detail_name, args=[object_id]))
                self.assertNotContains(response, reverse(add_name))
                self.assertNotContains(response, reverse(edit_name, args=[object_id]))
                self.assertNotContains(response, reverse(delete_name, args=[object_id]))

                response = self.client.get(reverse(detail_name, args=[object_id]))
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, reverse(edit_name, args=[object_id]))
