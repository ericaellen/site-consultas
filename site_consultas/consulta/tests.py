from datetime import date, datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from medico.models import Medico
from pessoa.models import Pessoa
from .models import Consulta
from prontuario.models import Prontuario


class ConsultaViewsTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            username='admin-consulta-teste',
            email='admin-consulta@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(admin)
        self.pessoa = Pessoa.objects.create(
            nome='Paciente de teste',
            nascimento=date(1990, 1, 1),
            cpf='12345678901',
            email='paciente@example.com',
        )
        self.medico = Medico.objects.create(
            nome='Médico de teste',
            nascimento=date(1980, 1, 1),
            cpf='12345678902',
            email='medico@example.com',
            crm='CRM-TESTE',
        )
        self.consulta = Consulta.objects.create(
            dataHora=datetime(2025, 1, 1, 10, 0),
            status='agendada',
            pessoa=self.pessoa,
            medico=self.medico,
        )

    def test_home_links_to_real_consulta_form_without_placeholder_copy(self):
        response = self.client.get(reverse('index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('consulta:adicionar_consulta'))
        self.assertNotContains(response, 'Lorem ipsum')
        self.assertNotContains(response, '/consulta/add/')

    def test_consulta_string_representation(self):
        self.assertEqual(
            str(self.consulta),
            'Consulta de Paciente de teste com Médico de teste em 01/01/2025 10:00',
        )

    def test_consulta_pages_render_with_namespaced_urls(self):
        paths = (
            reverse('consulta:lista_consultas'),
            reverse('consulta:adicionar_consulta'),
            reverse('consulta:detalhar_consulta', args=[self.consulta.id]),
            reverse('consulta:editar_consulta', args=[self.consulta.id]),
            reverse('consulta:excluir_consulta', args=[self.consulta.id]),
        )

        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_consulta_add_and_edit_forms_use_bootstrap_card_and_controls(self):
        paths = (
            reverse('consulta:adicionar_consulta'),
            reverse('consulta:editar_consulta', args=[self.consulta.id]),
        )

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertContains(response, 'card shadow-sm')
                self.assertContains(response, 'form-control')
                self.assertContains(response, 'btn btn-primary')
                self.assertContains(response, 'type="datetime-local"')
                self.assertContains(response, 'name="dataHora"')

        edit_response = self.client.get(paths[1])
        self.assertContains(edit_response, 'value="2025-01-01T10:00"')

    def test_consulta_list_detail_and_delete_use_standard_cards(self):
        response = self.client.get(reverse('consulta:lista_consultas'))
        self.assertContains(response, 'card shadow-sm')
        self.assertContains(response, 'btn btn-primary btn-add')

        response = self.client.get(
            reverse('consulta:detalhar_consulta', args=[self.consulta.id])
        )
        self.assertContains(response, 'card shadow-sm')

        response = self.client.get(
            reverse('consulta:excluir_consulta', args=[self.consulta.id])
        )
        self.assertContains(response, 'card border-danger shadow-sm')
        self.assertContains(response, 'Confirmar exclusão')

    def test_missing_consulta_returns_404(self):
        for name in ('detalhar_consulta', 'editar_consulta', 'excluir_consulta'):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'consulta:{name}', args=[999]))
                self.assertEqual(response.status_code, 404)

    def test_redundant_list_route_is_removed(self):
        response = self.client.get('/consulta/list/')
        self.assertEqual(response.status_code, 404)

    def test_consulta_create_edit_and_delete_show_success_messages(self):
        data = {
            'dataHora': '2025-02-01T10:00',
            'status': 'agendada',
            'pessoa': self.pessoa.id,
            'medico': self.medico.id,
        }
        response = self.client.post(
            reverse('consulta:adicionar_consulta'),
            data,
            follow=True,
        )
        self.assertContains(response, 'Consulta cadastrada com sucesso.')
        consulta = Consulta.objects.get(dataHora=datetime(2025, 2, 1, 10, 0))

        data['status'] = 'realizada'
        response = self.client.post(
            reverse('consulta:editar_consulta', args=[consulta.id]),
            data,
            follow=True,
        )
        self.assertContains(response, 'Consulta atualizada com sucesso.')

        response = self.client.post(
            reverse('consulta:excluir_consulta', args=[consulta.id]),
            follow=True,
        )
        self.assertContains(response, 'Consulta excluída com sucesso.')
        self.assertFalse(Consulta.objects.filter(pk=consulta.id).exists())

    def test_invalid_consulta_form_and_protected_delete_show_error_messages(self):
        response = self.client.post(
            reverse('consulta:adicionar_consulta'),
            {},
        )
        self.assertContains(response, 'Não foi possível cadastrar a consulta.')

        Prontuario.objects.create(
            consulta=self.consulta,
            diagnostico='Diagnóstico de teste',
            prescricao='Prescrição de teste',
        )
        response = self.client.post(
            reverse('consulta:excluir_consulta', args=[self.consulta.id]),
        )
        self.assertContains(
            response,
            'Não é possível excluir esta consulta porque há um prontuário vinculado.',
        )
        self.assertTrue(Consulta.objects.filter(pk=self.consulta.id).exists())
