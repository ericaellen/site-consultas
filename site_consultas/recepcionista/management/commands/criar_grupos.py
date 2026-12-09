from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from consulta.models import Consulta
from medico.models import Especialidade, Medico
from pessoa.models import Pessoa
from prontuario.models import Prontuario
from recepcionista.models import Recepcionista


class Command(BaseCommand):
    help = 'Cria os grupos de acesso Recepção e Médicos com suas permissões.'

    def handle(self, *args, **options):
        grupos = {
            'Recepção': {
                Pessoa: ('view', 'add', 'change', 'delete'),
                Medico: ('view',),
                Especialidade: ('view',),
                Recepcionista: ('view',),
                Consulta: ('view', 'add', 'change', 'delete'),
            },
            'Médicos': {
                Pessoa: ('view',),
                Medico: ('view',),
                Especialidade: ('view',),
                Consulta: ('view',),
                Prontuario: ('view', 'add', 'change', 'delete'),
            },
        }

        for nome, permissoes_por_modelo in grupos.items():
            permissoes = []
            for model, acoes in permissoes_por_modelo.items():
                content_type = ContentType.objects.get_for_model(model)
                permissoes.extend(
                    Permission.objects.get(
                        content_type=content_type,
                        codename=f'{acao}_{model._meta.model_name}',
                    )
                    for acao in acoes
                )

            grupo, _ = Group.objects.get_or_create(name=nome)
            grupo.permissions.set(permissoes)
            self.stdout.write(self.style.SUCCESS(f'Grupo "{nome}" configurado.'))
