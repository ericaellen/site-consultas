from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Recepcionista


class RecepcionistaAccountTests(TestCase):
    def test_recepcionista_is_linked_to_a_django_user(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            username='recepcionista',
            password='senha-segura-123',
        )
        recepcionista = Recepcionista.objects.create(
            nome='Ana',
            nascimento=date(1990, 1, 1),
            cpf='12345678901',
            telefone='11999999999',
            email='ana@example.com',
            usuario=user,
        )

        self.assertEqual(recepcionista.usuario, user)
        self.assertTrue(user.check_password('senha-segura-123'))
        self.assertNotEqual(user.password, 'senha-segura-123')

    def test_registration_creates_recepcionista_and_login_account(self):
        self.assertEqual(
            self.client.get(reverse('adicionar_recepcionista')).status_code,
            200,
        )
        response = self.client.post(reverse('adicionar_recepcionista'), {
            'nome': 'Beatriz',
            'nascimento': '1992-03-14',
            'cpf': '23456789012',
            'telefone': '11988887777',
            'email': 'beatriz@example.com',
            'conta-username': 'beatriz.recepcao',
            'conta-password1': 'X7!kP9@vL2#qR5',
            'conta-password2': 'X7!kP9@vL2#qR5',
        })

        self.assertRedirects(response, reverse('lista_recepcionistas'))
        recepcionista = Recepcionista.objects.get(cpf='23456789012')
        self.assertEqual(recepcionista.usuario.username, 'beatriz.recepcao')
        self.assertTrue(recepcionista.usuario.check_password('X7!kP9@vL2#qR5'))
        self.assertNotEqual(recepcionista.usuario.password, 'X7!kP9@vL2#qR5')

        login_response = self.client.post(reverse('login'), {
            'username': 'beatriz.recepcao',
            'password': 'X7!kP9@vL2#qR5',
        })
        self.assertRedirects(login_response, reverse('index'))
        self.assertTrue(self.client.get(reverse('lista_recepcionistas')).wsgi_request.user.is_authenticated)
