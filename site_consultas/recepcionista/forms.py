from django.forms import ModelForm

from .models import Recepcionista


class RecepcionistaForm(ModelForm):
    class Meta:
        model = Recepcionista
        fields = [
            'nome',
            'nascimento',
            'cpf',
            'telefone',
            'email',
            'sexo',
            'usuario',
        ]
