from django.contrib.auth.models import User
from django.db.models import Model, OneToOneField, CASCADE

from pessoa.models import Pessoa


class Recepcionista(Pessoa):
    usuario = OneToOneField(
        User,
        on_delete=CASCADE,
        related_name='recepcionista',
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.nome
