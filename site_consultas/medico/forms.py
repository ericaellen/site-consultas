from django import forms
from django.forms import ModelForm
from .models import Medico, Especialidade


class MedicoForm(ModelForm):
    nascimento = forms.DateField(
        input_formats=['%Y-%m-%d'],
        widget=forms.DateInput(
            format='%Y-%m-%d',
            attrs={'type': 'date'},
        ),
    )
    especialidades = forms.ModelMultipleChoiceField(
        queryset=Especialidade.objects.all(),
        widget=forms.SelectMultiple,
        required=False
    )

    class Meta:
        model = Medico
        fields = ['nome', 'nascimento', 'sexo', 'cpf', 'telefone', 'email', 'crm', 'usuario']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class EspecialidadeForm(ModelForm):
    class Meta:
        model = Especialidade
        fields = ['nome']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'