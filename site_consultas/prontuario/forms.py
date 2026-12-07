from django.forms import ModelForm

from consulta.models import Consulta
from .models import Prontuario


class ProntuarioForm(ModelForm):
    class Meta:
        model = Prontuario
        fields = ['consulta', 'diagnostico', 'prescricao']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        consultas_disponiveis = Consulta.objects.filter(prontuario__isnull=True)

        if self.instance.pk:
            consultas_disponiveis |= Consulta.objects.filter(
                pk=self.instance.consulta_id
            )

        self.fields['consulta'].queryset = consultas_disponiveis
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
