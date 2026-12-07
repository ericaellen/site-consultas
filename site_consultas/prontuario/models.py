from django.db.models import Model, OneToOneField, TextField, DateTimeField, PROTECT
from consulta.models import Consulta

class Prontuario(Model):
    consulta = OneToOneField(
        Consulta,
        on_delete=PROTECT,
        related_name='prontuario'
    )
    diagnostico = TextField()
    prescricao = TextField()
    criado_em = DateTimeField(auto_now_add=True)