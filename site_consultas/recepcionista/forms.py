from django import forms
from django.forms import ModelForm

from .models import Recepcionista


class RecepcionistaForm(ModelForm):
    nascimento = forms.DateField(
        input_formats=['%Y-%m-%d'],
        widget=forms.DateInput(
            format='%Y-%m-%d',
            attrs={'type': 'date'},
        ),
    )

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
