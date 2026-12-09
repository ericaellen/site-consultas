from django import forms
from django.forms import ModelForm

from pessoa.models import Pessoa

from .models import Recepcionista


class RecepcionistaCadastroForm(forms.Form):
    pessoa = forms.ModelChoiceField(
        queryset=None,
        label='Pessoa',
        help_text='Selecione uma Pessoa já cadastrada.',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        vinculadas = Recepcionista.objects.values_list('pessoa_ptr_id', flat=True)
        self.fields['pessoa'].queryset = Pessoa.objects.exclude(
            id__in=vinculadas,
        ).order_by('nome')
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class RecepcionistaForm(ModelForm):
    class Meta:
        model = Recepcionista
        fields = ['usuario']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
