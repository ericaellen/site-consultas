from django import forms
from django.forms import ModelForm
from .models import Consulta


class ConsultaForm(ModelForm):
    dataHora = forms.DateTimeField(
        label='Data e horário',
        help_text='Selecione a data no calendário e informe o horário da consulta.',
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            format='%Y-%m-%dT%H:%M',
            attrs={'type': 'datetime-local', 'step': '60'},
        ),
    )

    class Meta:
        model = Consulta
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'