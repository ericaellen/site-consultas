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
