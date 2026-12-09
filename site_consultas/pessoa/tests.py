from datetime import date, datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from consulta.models import Consulta
from medico.models import Medico
from .forms import PessoaForm
from .models import Pessoa


class PessoaViewsTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            username='admin-pessoa-teste',
            email='admin-pessoa@example.com',
            password='senha-de-teste',
        )
        self.client.force_login(admin)
        self.pessoa = Pessoa.objects.create(
            nome='Pessoa de teste',
            nascimento=date(1990, 1, 1),
            cpf='12345678901',
            email='pessoa@example.com',
            sexo='F',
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

    def test_pessoa_templates_use_bootstrap_tables_forms_and_cards(self):
        response = self.client.get(reverse('pessoa:lista_pessoas'))
        self.assertContains(response, 'table-responsive')
        self.assertContains(response, 'table table-striped table-hover mb-0')
        self.assertContains(response, 'btn btn-primary btn-add')
        self.assertContains(response, 'btn btn-primary')

        response = self.client.get(reverse('pessoa:adicionar_pessoa'))
        self.assertContains(response, 'form-control')
        self.assertContains(response, 'card shadow-sm')
        self.assertContains(response, 'type="date"')
        self.assertContains(response, 'name="nascimento"')

        response = self.client.get(
            reverse('pessoa:detalhar_pessoa', args=[self.pessoa.id])
        )
        self.assertContains(response, 'card shadow-sm')
        self.assertContains(response, 'Feminino')

    def test_logout_works_from_pessoa_detail_page(self):
        response = self.client.get(
            reverse('pessoa:detalhar_pessoa', args=[self.pessoa.id])
        )
        self.assertContains(response, 'class="menu_logout_form"')
        self.assertContains(response, 'action="/logout/"')
        self.assertContains(response, 'class="auth_action"')
        self.assertContains(response, '>Sair</button>')

        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('index'))
        self.assertNotIn('_auth_user_id', self.client.session)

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

    def test_pessoa_create_edit_and_delete_show_success_messages(self):
        data = {
            'nome': 'Pessoa nova',
            'nascimento': '1995-05-10',
            'cpf': '12345678903',
            'telefone': '11999999999',
            'email': 'nova@example.com',
            'sexo': 'F',
        }
        response = self.client.post(
            reverse('pessoa:adicionar_pessoa'),
            data,
            follow=True,
        )
        self.assertContains(response, 'Pessoa cadastrada com sucesso.')
        pessoa = Pessoa.objects.get(cpf=data['cpf'])

        data['nome'] = 'Pessoa atualizada'
        response = self.client.post(
            reverse('pessoa:editar_pessoa', args=[pessoa.id]),
            data,
            follow=True,
        )
        self.assertContains(response, 'Pessoa atualizada com sucesso.')

        response = self.client.post(
            reverse('pessoa:excluir_pessoa', args=[pessoa.id]),
            follow=True,
        )
        self.assertContains(response, 'Pessoa excluída com sucesso.')
        self.assertFalse(Pessoa.objects.filter(pk=pessoa.id).exists())

    def test_pessoa_invalid_form_and_protected_delete_show_error_messages(self):
        response = self.client.post(
            reverse('pessoa:adicionar_pessoa'),
            {},
        )
        self.assertContains(response, 'Não foi possível cadastrar a pessoa.')

        medico = Medico.objects.create(
            nome='Médico de teste',
            nascimento=date(1980, 1, 1),
            cpf='12345678904',
            email='medico@example.com',
            crm='CRM-PESSOA-TESTE',
        )
        Consulta.objects.create(
            dataHora=datetime(2025, 1, 1, 10, 0),
            status='agendada',
            pessoa=self.pessoa,
            medico=medico,
        )
        response = self.client.post(
            reverse('pessoa:excluir_pessoa', args=[self.pessoa.id]),
        )
        self.assertContains(
            response,
            'Não é possível excluir esta pessoa porque há consultas vinculadas.',
        )
        self.assertTrue(Pessoa.objects.filter(pk=self.pessoa.id).exists())


class AuthenticationViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='usuario-teste',
            password='Senha-forte-987!',
        )

    def test_login_does_not_authenticate_by_username(self):
        response = self.client.post(reverse('login'), {
            'username': 'usuario-teste',
            'password': 'Senha-forte-987!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Usuário ou senha inválidos.')
        response = self.client.get(reverse('index'))
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_homepage_is_available_at_root_and_index_html(self):
        for path in ('/', '/index.html'):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, 'index.html')
                self.assertContains(response, 'href="/login/">Entrar')
                self.assertContains(response, 'class="main_nav public_nav"')
                self.assertContains(response, 'class="menu_nav public_menu"')
                self.assertContains(response, 'href="/#inicio">Início')
                self.assertContains(response, 'href="/#servicos">Serviços')
                self.assertContains(response, 'href="/#sobre-nos">Sobre nós')

        self.client.force_login(self.user)
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/login/">Entrar')

    def test_invalid_login_shows_error(self):
        response = self.client.post(reverse('login'), {
            'username': 'usuario-teste',
            'password': 'senha-incorreta',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Usuário ou senha inválidos.')

    def test_logout_ends_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('index'))
        self.assertNotIn('_auth_user_id', self.client.session)
