import unicodedata

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from medico.models import Medico
from recepcionista.models import Recepcionista


class Command(BaseCommand):
    help = 'Cria usuários para médicos e recepcionistas sem conta vinculada.'

    def handle(self, *args, **options):
        cadastros = list(Medico.objects.filter(usuario__isnull=True))
        cadastros.extend(Recepcionista.objects.filter(usuario__isnull=True))

        for cadastro in cadastros:
            primeiro_nome = cadastro.nome.split()[0]
            username = unicodedata.normalize(
                'NFKD',
                primeiro_nome,
            ).encode('ascii', 'ignore').decode('ascii').lower()

            if User.objects.filter(username=username).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f'Usuário "{username}" já existe; cadastro ignorado.'
                    )
                )
                continue

            usuario = User.objects.create_user(
                username=username,
                password='consultas123',
                email=cadastro.email,
            )
            cadastro.usuario = usuario
            cadastro.save()
            self.stdout.write(
                self.style.SUCCESS(f'Usuário "{username}" criado.')
            )
