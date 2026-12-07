from django.conf import settings
from django.db.models import Model, CharField, ForeignKey, ManyToManyField, CASCADE, OneToOneField, PROTECT
from pessoa.models import Pessoa

# Create your models here.
class Especialidade(Model):
    nome = CharField(max_length=100)

    def __str__(self):
        return self.nome

class Medico(Pessoa):
    usuario = OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=PROTECT,
        null=True,
        related_name='perfil_medico',
    )
    crm = CharField(max_length=20, unique=True)
    especialidades = ManyToManyField(
        Especialidade, #aqui foi criada a relação de medico com especialidade
        through='MedicoEspecialidade', #o trough me da o controle dessa tabela pelo model
        related_name='medicos' #como acessarei essa lista de emdicos pela especialidade
    )

class MedicoEspecialidade(Model):
    medico = ForeignKey(Medico, on_delete=CASCADE)
    especialidade = ForeignKey(Especialidade, on_delete=CASCADE)