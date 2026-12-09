from django.forms import ModelForm

from consulta.models import Consulta
from .models import Prontuario


class ProntuarioForm(ModelForm):
    class Meta:
        model = Prontuario
        fields = ['consulta', 'diagnostico', 'prescricao']

    def __init__(self, *args, **kwargs):
        usuario = kwargs.pop('usuario', None)
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields.pop('consulta')
        else:
            consultas_disponiveis = Consulta.objects.filter(prontuario__isnull=True)
            if usuario and usuario.groups.filter(name='Médicos').exists():
                consultas_disponiveis = consultas_disponiveis.filter(
                    medico__usuario=usuario
                )
            self.fields['consulta'].queryset = consultas_disponiveis

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
