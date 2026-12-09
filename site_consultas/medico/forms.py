from django import forms
from django.forms import ModelForm

from pessoa.models import Pessoa

from .models import Medico, Especialidade


class MedicoCadastroForm(forms.Form):
    pessoa = forms.ModelChoiceField(
        queryset=None,
        label='Pessoa',
        help_text='Selecione uma Pessoa já cadastrada.',
    )
    crm = forms.CharField(max_length=20, label='CRM')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        vinculadas = Medico.objects.values_list('pessoa_ptr_id', flat=True)
        self.fields['pessoa'].queryset = Pessoa.objects.exclude(
            id__in=vinculadas,
        ).order_by('nome')
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean_crm(self):
        crm = self.cleaned_data['crm'].strip()
        if Medico.objects.filter(crm=crm).exists():
            raise forms.ValidationError('Já existe um médico com este CRM.')
        return crm


class MedicoForm(ModelForm):
    especialidades = forms.ModelMultipleChoiceField(
        queryset=Especialidade.objects.all(),
        widget=forms.SelectMultiple,
        required=False
    )

    class Meta:
        model = Medico
        fields = ['crm', 'usuario', 'especialidades']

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