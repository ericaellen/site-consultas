from datetime import date, datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from consulta.models import Consulta
from medico.models import Medico
from pessoa.models import Pessoa
from .models import Prontuario


class ProntuarioViewsTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            username='admin-prontuario-teste',
            email='admin-prontuario@example.com',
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
            status='realizada',
            pessoa=self.pessoa,
            medico=self.medico,
        )
        self.prontuario = Prontuario.objects.create(
            consulta=self.consulta,
            diagnostico='Diagnóstico inicial',
            prescricao='Prescrição inicial',
        )

    def test_prontuario_pages_render_with_namespaced_urls(self):
        paths = (
            reverse('prontuario:lista_prontuarios'),
            reverse('prontuario:adicionar_prontuario'),
            reverse('prontuario:detalhar_prontuario', args=[self.prontuario.id]),
            reverse('prontuario:editar_prontuario', args=[self.prontuario.id]),
            reverse('prontuario:excluir_prontuario', args=[self.prontuario.id]),
        )

        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_prontuario_add_and_edit_forms_use_bootstrap_card_and_controls(self):
        paths = (
            reverse('prontuario:adicionar_prontuario'),
            reverse('prontuario:editar_prontuario', args=[self.prontuario.id]),
        )

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertContains(response, 'card shadow-sm')
                self.assertContains(response, 'form-control')
                self.assertContains(response, 'btn btn-primary')

    def test_edit_form_locks_linked_consulta_and_saves_prontuario(self):
        response = self.client.get(
            reverse('prontuario:editar_prontuario', args=[self.prontuario.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('consulta', response.context['form'].fields)
        self.assertContains(response, 'Consulta vinculada')
        self.assertContains(response, str(self.consulta))
        self.assertNotContains(response, 'name="consulta"')

        response = self.client.post(
            reverse('prontuario:editar_prontuario', args=[self.prontuario.id]),
            {
                'diagnostico': 'Diagnóstico editado',
                'prescricao': 'Prescrição editada',
            },
            follow=True,
        )

        self.assertContains(response, 'Prontuário atualizado com sucesso.')
        self.prontuario.refresh_from_db()
        self.assertEqual(self.prontuario.consulta, self.consulta)
        self.assertEqual(self.prontuario.diagnostico, 'Diagnóstico editado')
        self.assertEqual(self.prontuario.prescricao, 'Prescrição editada')

    def test_prontuario_list_detail_and_delete_use_standard_cards(self):
        response = self.client.get(reverse('prontuario:lista_prontuarios'))
        self.assertContains(response, 'card shadow-sm')
        self.assertContains(response, 'btn btn-primary btn-add')

        response = self.client.get(
            reverse('prontuario:detalhar_prontuario', args=[self.prontuario.id])
        )
        self.assertContains(response, 'card shadow-sm')

        response = self.client.get(
            reverse('prontuario:excluir_prontuario', args=[self.prontuario.id])
        )
        self.assertContains(response, 'card border-danger shadow-sm')
        self.assertContains(response, 'Confirmar exclusão')

    def test_missing_prontuario_returns_404(self):
        for name in ('detalhar_prontuario', 'editar_prontuario', 'excluir_prontuario'):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'prontuario:{name}', args=[999]))
                self.assertEqual(response.status_code, 404)

    def test_create_edit_and_delete_prontuario(self):
        outra_consulta = Consulta.objects.create(
            dataHora=datetime(2025, 1, 2, 10, 0),
            status='realizada',
            pessoa=self.pessoa,
            medico=self.medico,
        )

        response = self.client.post(
            reverse('prontuario:adicionar_prontuario'),
            {
                'consulta': outra_consulta.id,
                'diagnostico': 'Novo diagnóstico',
                'prescricao': 'Nova prescrição',
            },
            follow=True,
        )
        self.assertContains(response, 'Prontuário cadastrado com sucesso.')
        prontuario = Prontuario.objects.get(consulta=outra_consulta)

        response = self.client.post(
            reverse('prontuario:editar_prontuario', args=[prontuario.id]),
            {
                'consulta': outra_consulta.id,
                'diagnostico': 'Diagnóstico atualizado',
                'prescricao': 'Prescrição atualizada',
            },
            follow=True,
        )
        self.assertContains(response, 'Prontuário atualizado com sucesso.')
        prontuario.refresh_from_db()
        self.assertEqual(prontuario.diagnostico, 'Diagnóstico atualizado')
        self.assertEqual(prontuario.prescricao, 'Prescrição atualizada')

        response = self.client.post(
            reverse('prontuario:excluir_prontuario', args=[prontuario.id]),
            follow=True,
        )
        self.assertContains(response, 'Prontuário excluído com sucesso.')
        self.assertFalse(Prontuario.objects.filter(pk=prontuario.id).exists())

    def test_creating_prontuario_marks_scheduled_consulta_as_realizada(self):
        consulta_agendada = Consulta.objects.create(
            dataHora=datetime(2025, 1, 3, 10, 0),
            status='agendada',
            pessoa=self.pessoa,
            medico=self.medico,
        )

        response = self.client.post(
            reverse('prontuario:adicionar_prontuario'),
            {
                'consulta': consulta_agendada.id,
                'diagnostico': 'Diagnóstico da consulta agendada',
                'prescricao': 'Prescrição da consulta agendada',
            },
        )

        self.assertRedirects(response, reverse('prontuario:lista_prontuarios'))
        consulta_agendada.refresh_from_db()
        self.assertEqual(consulta_agendada.status, 'realizada')

    def test_create_rejects_consulta_that_already_has_prontuario(self):
        response = self.client.post(
            reverse('prontuario:adicionar_prontuario'),
            {
                'consulta': self.consulta.id,
                'diagnostico': 'Outro diagnóstico',
                'prescricao': 'Outra prescrição',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Não foi possível cadastrar o prontuário.')
        self.assertEqual(Prontuario.objects.count(), 1)
