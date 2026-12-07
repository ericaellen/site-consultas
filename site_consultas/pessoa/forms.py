from django.forms import ModelForm
from .models import Pessoa, Recepcionista


class PessoaForm(ModelForm):
    class Meta:
        model = Pessoa
        fields = '__all__'


class RecepcionistaForm(ModelForm):
    class Meta:
        model = Recepcionista
        fields = ['nome', 'nascimento', 'cpf', 'telefone', 'email']
