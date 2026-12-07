from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Medico


class MedicoAccountTests(TestCase):
    def test_registration_creates_medico_and_login_account(self):
        self.assertEqual(self.client.get(reverse('adicionar_medico')).status_code, 200)
        response = self.client.post(reverse('adicionar_medico'), {
            'nome': 'Carlos',
            'nascimento': '1985-07-22',
            'cpf': '34567890123',
            'telefone': '11977776666',
            'email': 'carlos@example.com',
            'crm': 'CRM12345',
            'conta-username': 'carlos.medico',
            'conta-password1': 'Q3!mB8@xK4#tZ6',
            'conta-password2': 'Q3!mB8@xK4#tZ6',
        })

        self.assertRedirects(response, reverse('lista_medicos'))
        medico = Medico.objects.get(cpf='34567890123')
        user = get_user_model().objects.get(username='carlos.medico')
        self.assertEqual(medico.usuario, user)
        self.assertTrue(user.check_password('Q3!mB8@xK4#tZ6'))
        self.assertNotEqual(user.password, 'Q3!mB8@xK4#tZ6')

        login_response = self.client.post(reverse('login'), {
            'username': 'carlos.medico',
            'password': 'Q3!mB8@xK4#tZ6',
        })
        self.assertRedirects(login_response, reverse('index'))
        self.assertTrue(self.client.get(reverse('lista_medicos')).wsgi_request.user.is_authenticated)
