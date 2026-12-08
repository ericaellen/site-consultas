from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Recepcionista


class RecepcionistaViewsTests(TestCase):
    def test_crud_recepcionista(self):
        data = {
            'nome': 'Recepcionista Teste',
            'nascimento': '1995-05-10',
            'cpf': '98765432100',
            'telefone': '11988887777',
            'email': 'recepcionista@example.com',
            'sexo': 'F',
            'usuario': '',
        }

        response = self.client.post(
            reverse('recepcionista:adicionar_recepcionista'),
            data,
            follow=True,
        )
        self.assertContains(response, 'Recepcionista cadastrado com sucesso.')
        recepcionista = Recepcionista.objects.get(cpf=data['cpf'])

        response = self.client.post(
            reverse('recepcionista:editar_recepcionista', args=[recepcionista.id]),
            {**data, 'nome': 'Recepcionista Atualizada'},
            follow=True,
        )
        self.assertContains(response, 'Recepcionista atualizado com sucesso.')

        response = self.client.get(
            reverse('recepcionista:detalhar_recepcionista', args=[recepcionista.id])
        )
        self.assertContains(response, 'Recepcionista Atualizada')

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


class CriarGruposCommandTests(TestCase):
    def test_command_creates_groups_with_exact_permissions_and_is_idempotent(self):
        call_command('criar_grupos')
        call_command('criar_grupos')

        permissoes_esperadas = {
            'Recepção': {
                ('pessoa', f'{acao}_pessoa')
                for acao in ('view', 'add', 'change', 'delete')
            } | {
                ('medico', f'view_{model}')
                for model in ('medico', 'especialidade')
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
