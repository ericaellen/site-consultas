from django.contrib.auth.models import Group, User
from django.db.models import Model, OneToOneField, CASCADE

from pessoa.models import Pessoa


class Recepcionista(Pessoa):
    usuario = OneToOneField(
        User,
        on_delete=CASCADE,
        related_name='recepcionista',
        null=True,
        blank=True,
        verbose_name='Conta de acesso',
        help_text='Ao vincular uma conta, ela receberá acesso do grupo Recepção.',
    )

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        grupo = Group.objects.get(name='Recepção') if self.usuario_id else None
        super().save(*args, **kwargs)
        if grupo:
            self.usuario.groups.add(grupo)
