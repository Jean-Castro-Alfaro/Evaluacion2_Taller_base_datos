from django import forms

from .models import (
    Alumno,
    Asignatura,
    Bloque,
    Carrera,
    Docente,
    JefeCarrera,
    Sala,
    Tipo,
)


class JefeCarreraForm(forms.ModelForm):
    class Meta:
        model = JefeCarrera
        fields = ("nombre_jefe", "rut_jefe", "email_jefe")
        labels = {
            "nombre_jefe": "Nombre",
            "rut_jefe": "RUT",
            "email_jefe": "Correo electrónico",
        }


class TipoForm(forms.ModelForm):
    class Meta:
        model = Tipo
        fields = ("nombre_tipo", "cantidad", "dimensiones")
        labels = {
            "nombre_tipo": "Nombre del tipo",
            "cantidad": "Cantidad",
            "dimensiones": "Dimensiones",
        }


class SalaForm(forms.ModelForm):
    class Meta:
        model = Sala
        fields = ("numero", "capacidad", "tipo")
        labels = {
            "numero": "Número de sala",
            "capacidad": "Capacidad",
            "tipo": "Tipo de sala",
        }


class DocenteForm(forms.ModelForm):
    class Meta:
        model = Docente
        fields = ("nombre_docente", "rut_docente", "email_docente")
        labels = {
            "nombre_docente": "Nombre",
            "rut_docente": "RUT",
            "email_docente": "Correo electrónico",
        }


class BloqueForm(forms.ModelForm):
    class Meta:
        model = Bloque
        fields = (
            "numero_bloque",
            "hora_entrada",
            "hora_salida",
            "nombre_jornada",
        )
        widgets = {
            "hora_entrada": forms.TimeInput(attrs={"type": "time"}),
            "hora_salida": forms.TimeInput(attrs={"type": "time"}),
        }
        labels = {
            "numero_bloque": "Número de bloque",
            "hora_entrada": "Hora de inicio",
            "hora_salida": "Hora de término",
            "nombre_jornada": "Jornada",
        }


class AsignaturaForm(forms.ModelForm):
    class Meta:
        model = Asignatura
        fields = ("nombre_asignatura", "codigo", "sala", "docente", "bloque")
        labels = {
            "nombre_asignatura": "Nombre de la asignatura",
            "codigo": "Código",
            "sala": "Sala",
            "docente": "Docente",
            "bloque": "Bloque horario",
        }


class CarreraForm(forms.ModelForm):
    class Meta:
        model = Carrera
        fields = ("nombre_carrera", "cupos", "jefe_carrera")
        labels = {
            "nombre_carrera": "Nombre de la carrera",
            "cupos": "Cupos disponibles",
            "jefe_carrera": "Jefatura de carrera",
        }


class AlumnoForm(forms.ModelForm):
    class Meta:
        model = Alumno
        fields = ("nombre_alumno", "rut_alumno", "carrera")
        labels = {
            "nombre_alumno": "Nombre",
            "rut_alumno": "RUT",
            "carrera": "Carrera",
        }


class CarreraAsignaturasForm(forms.Form):
    carrera = forms.ModelChoiceField(
        queryset=Carrera.objects.order_by("nombre_carrera"),
        label="Carrera",
    )
    asignaturas = forms.ModelMultipleChoiceField(
        queryset=Asignatura.objects.order_by("nombre_asignatura"),
        label="Asignaturas",
        help_text="Selecciona las asignaturas que pertenecen a la carrera.",
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    def save(self):
        self.cleaned_data["carrera"].asignaturas.set(
            self.cleaned_data["asignaturas"]
        )
