from django.contrib.auth.models import Group, User
from django.db.models import CASCADE, CharField, ForeignKey, ManyToManyField, Model, OneToOneField
from pessoa.models import Pessoa

# Create your models here.
class Especialidade(Model):
    nome = CharField(max_length=100)

    def __str__(self):
        return self.nome

class Medico(Pessoa):
    crm = CharField(max_length=20, unique=True)
    usuario = OneToOneField(
        User,
        on_delete=CASCADE,
        related_name='medico',
        null=True,
        blank=True,
        verbose_name='Conta de acesso',
        help_text='Ao vincular uma conta, ela receberá acesso do grupo Médicos.',
    )
    especialidades = ManyToManyField(
        Especialidade, #aqui foi criada a relação de medico com especialidade
        through='MedicoEspecialidade', #o trough me da o controle dessa tabela pelo model
        related_name='medicos' #como acessarei essa lista de medicos pela especialidade
    )

    def save(self, *args, **kwargs):
        grupo = Group.objects.get(name='Médicos') if self.usuario_id else None
        super().save(*args, **kwargs)
        if grupo:
            self.usuario.groups.add(grupo)

class MedicoEspecialidade(Model):
    medico = ForeignKey(Medico, on_delete=CASCADE)
    especialidade = ForeignKey(Especialidade, on_delete=CASCADE)