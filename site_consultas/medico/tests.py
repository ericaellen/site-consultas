from datetime import date, datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from consulta.models import Consulta
from pessoa.models import Pessoa
from .models import Especialidade, Medico


class AuthenticatedTestCase(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            username='admin-medico-teste',
            email='admin-medico@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(admin)


class ViewsNotFoundTests(AuthenticatedTestCase):
    def test_list_pages_render_with_namespaced_urls(self):
        for name in ('lista_medicos', 'lista_especialidades'):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'medico:{name}'))
                self.assertEqual(response.status_code, 200)

    def test_missing_medico_returns_404(self):
        for name in ('detalhar_medico', 'editar_medico', 'excluir_medico'):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'medico:{name}', args=[999]))
                self.assertEqual(response.status_code, 404)

    def test_medico_and_especialidade_templates_use_bootstrap_components(self):
        especialidade = Especialidade.objects.create(nome='Cardiologia')
        medico = Medico.objects.create(
            nome='Médico de teste',
            nascimento=date(1980, 1, 1),
            sexo='F',
            cpf='12345678901',
            email='medico-bootstrap@example.com',
            crm='CRM-BOOTSTRAP',
        )
        medico.especialidades.add(especialidade)

        for route in ('medico:lista_medicos', 'medico:lista_especialidades'):
            with self.subTest(list=route):
                response = self.client.get(reverse(route))
                self.assertContains(response, 'table-responsive')
                self.assertContains(response, 'table table-striped table-hover mb-0')
                self.assertContains(response, 'btn btn-primary btn-add')
                self.assertContains(response, 'btn btn-info btn-sm')

        for route in (
            'medico:adicionar_medico',
            'medico:adicionar_especialidade',
        ):
            with self.subTest(form=route):
                response = self.client.get(reverse(route))
                self.assertContains(response, 'form-control')
                self.assertContains(response, 'card shadow-sm')
                if route == 'medico:adicionar_medico':
                    self.assertContains(response, 'name="pessoa"')
                    self.assertContains(response, 'name="crm"')
                    self.assertNotContains(response, 'name="nome"')
                    self.assertNotContains(response, 'name="cpf"')

        for route, object_id in (
            ('medico:detalhar_medico', medico.id),
            ('medico:detalhar_especialidade', especialidade.id),
        ):
            with self.subTest(detail=route):
                response = self.client.get(reverse(route, args=[object_id]))
                self.assertContains(response, 'card shadow-sm')
                if route == 'medico:detalhar_medico':
                    self.assertContains(response, 'Feminino')


class MedicoAndEspecialidadeMessagesTests(AuthenticatedTestCase):
    def test_especialidade_crud_and_invalid_form_show_messages(self):
        response = self.client.post(
            reverse('medico:adicionar_especialidade'),
            {'nome': 'Cardiologia'},
            follow=True,
        )
        self.assertContains(response, 'Especialidade cadastrada com sucesso.')
        especialidade = Especialidade.objects.get(nome='Cardiologia')

        response = self.client.post(
            reverse('medico:editar_especialidade', args=[especialidade.id]),
            {'nome': 'Neurologia'},
            follow=True,
        )
        self.assertContains(response, 'Especialidade atualizada com sucesso.')

        response = self.client.post(
            reverse('medico:excluir_especialidade', args=[especialidade.id]),
            follow=True,
        )
        self.assertContains(response, 'Especialidade excluída com sucesso.')
        self.assertFalse(Especialidade.objects.filter(pk=especialidade.id).exists())

        response = self.client.post(
            reverse('medico:adicionar_especialidade'),
            {'nome': ''},
        )
        self.assertContains(response, 'Não foi possível cadastrar a especialidade.')

    def test_medico_crud_and_invalid_form_show_messages(self):
        pessoa = Pessoa.objects.create(
            nome='Médico novo',
            nascimento=date(1980, 1, 1),
            sexo='M',
            cpf='12345678901',
            telefone='11999999999',
            email='medico@example.com',
        )
        data = {
            'pessoa': pessoa.id,
            'crm': 'CRM-MSG-TESTE',
        }
        response = self.client.post(
            reverse('medico:adicionar_medico'),
            data,
            follow=True,
        )
        self.assertContains(response, 'Médico cadastrado com sucesso.')
        medico = Medico.objects.get(crm=data['crm'])
        self.assertEqual(medico.sexo, 'M')
        self.assertEqual(medico.usuario.username, pessoa.cpf)
        self.assertTrue(medico.usuario.check_password('senha1234'))
        self.assertTrue(medico.usuario.groups.filter(name='Médicos').exists())

        data = {
            'crm': 'CRM-MSG-TESTE',
            'usuario': medico.usuario_id,
        }
        response = self.client.post(
            reverse('medico:editar_medico', args=[medico.id]),
            data,
            follow=True,
        )
        self.assertContains(response, 'Médico atualizado com sucesso.')
        medico.refresh_from_db()
        self.assertEqual(medico.sexo, 'M')

        response = self.client.post(
            reverse('medico:excluir_medico', args=[medico.id]),
            follow=True,
        )
        self.assertContains(response, 'Médico excluído com sucesso.')
        self.assertFalse(Medico.objects.filter(pk=medico.id).exists())

        response = self.client.post(
            reverse('medico:adicionar_medico'),
            {},
        )
        self.assertContains(response, 'Não foi possível cadastrar o médico.')

    def test_medico_protected_delete_shows_error_message(self):
        paciente = Pessoa.objects.create(
            nome='Paciente de teste',
            nascimento=date(1990, 1, 1),
            cpf='12345678902',
            email='paciente@example.com',
        )
        medico = Medico.objects.create(
            nome='Médico vinculado',
            nascimento=date(1980, 1, 1),
            cpf='12345678903',
            email='vinculado@example.com',
            crm='CRM-PROTECT-TESTE',
        )
        Consulta.objects.create(
            dataHora=datetime(2025, 1, 1, 10, 0),
            status='agendada',
            pessoa=paciente,
            medico=medico,
        )

        response = self.client.post(
            reverse('medico:excluir_medico', args=[medico.id]),
        )
        self.assertContains(
            response,
            'Não é possível excluir este médico porque ele possui consultas.',
        )
        self.assertTrue(Medico.objects.filter(pk=medico.id).exists())

    def test_missing_especialidade_returns_404(self):
        for name in (
            'detalhar_especialidade',
            'editar_especialidade',
            'excluir_especialidade',
        ):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'medico:{name}', args=[999]))
                self.assertEqual(response.status_code, 404)
