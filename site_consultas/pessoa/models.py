from django.conf import settings
from django.db.models import Model, CharField, EmailField, DateField, OneToOneField, PROTECT

# Create your models here.
class Pessoa(Model):
    nome = CharField(max_length=100)
    nascimento = DateField()
    cpf = CharField(max_length=11, unique=True)
    telefone = CharField(max_length=15, default= "S/N")
    email = EmailField(unique=True)

    def __str__(self):
        return self.nome


class Recepcionista(Pessoa):
    usuario = OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=PROTECT,
        null=True,
        related_name='perfil_recepcionista',
    )