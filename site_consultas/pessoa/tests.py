from datetime import date

from django.test import TestCase
from django.urls import reverse

from .forms import PessoaForm
from .models import Pessoa


class PessoaViewsTests(TestCase):
    def setUp(self):
        self.pessoa = Pessoa.objects.create(
            nome='Pessoa de teste',
            nascimento=date(1990, 1, 1),
            cpf='12345678901',
            email='pessoa@example.com',
        )

    def test_pessoa_pages_render_with_namespaced_urls(self):
        paths = (
            reverse('pessoa:lista_pessoas'),
            reverse('pessoa:adicionar_pessoa'),
            reverse('pessoa:detalhar_pessoa', args=[self.pessoa.id]),
            reverse('pessoa:editar_pessoa', args=[self.pessoa.id]),
            reverse('pessoa:excluir_pessoa', args=[self.pessoa.id]),
        )

        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_missing_pessoa_returns_404(self):
        for name in ('detalhar_pessoa', 'editar_pessoa', 'excluir_pessoa'):
            with self.subTest(view=name):
                response = self.client.get(reverse(f'pessoa:{name}', args=[999]))
                self.assertEqual(response.status_code, 404)

    def test_redundant_list_route_is_removed(self):
        response = self.client.get('/pessoa/list/')
        self.assertEqual(response.status_code, 404)

    def test_pessoa_form_only_accepts_feminino_or_masculino(self):
        data = {
            'nome': 'Nova pessoa',
            'nascimento': '1995-05-10',
            'cpf': '12345678903',
            'telefone': '11999999999',
            'email': 'nova@example.com',
        }

        for sexo in ('F', 'M'):
            with self.subTest(sexo=sexo):
                form = PessoaForm(data={**data, 'sexo': sexo})
                self.assertTrue(form.is_valid(), form.errors)

        form = PessoaForm(data={**data, 'sexo': 'X'})
        self.assertFalse(form.is_valid())
        self.assertIn('sexo', form.errors)
