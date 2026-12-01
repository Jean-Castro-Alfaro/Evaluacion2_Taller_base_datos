from django.contrib import admin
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


@admin.register(Alumno)
class AlumnoAdmin(admin.ModelAdmin):
    list_display = ("id_alumno", "nombre_alumno", "rut_alumno", "carrera")
    list_select_related = ("carrera",)
    search_fields = ("nombre_alumno", "rut_alumno")
    list_filter = ("carrera",)


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ("id_carrera", "nombre_carrera", "cupos", "jefe_carrera")
    list_select_related = ("jefe_carrera",)
    search_fields = ("nombre_carrera", "jefe_carrera__nombre_jefe")


@admin.register(JefeCarrera)
class JefeCarreraAdmin(admin.ModelAdmin):
    list_display = ("id_jefe_carrera", "nombre_jefe", "rut_jefe", "email_jefe")
    search_fields = ("nombre_jefe", "rut_jefe", "email_jefe")


@admin.register(Asignatura)
class AsignaturaAdmin(admin.ModelAdmin):
    list_display = (
        "id_asignatura",
        "codigo",
        "nombre_asignatura",
        "docente",
        "sala",
        "bloque",
    )
    list_select_related = ("docente", "sala", "bloque")
    search_fields = ("nombre_asignatura", "codigo", "docente__nombre_docente")
    list_filter = ("bloque__nombre_jornada",)


@admin.register(Docente)
class DocenteAdmin(admin.ModelAdmin):
    list_display = ("id_docente", "nombre_docente", "rut_docente", "email_docente")
    search_fields = ("nombre_docente", "rut_docente", "email_docente")


@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    list_display = ("id_sala", "numero", "capacidad", "tipo")
    list_select_related = ("tipo",)
    list_filter = ("tipo",)


@admin.register(Tipo)
class TipoAdmin(admin.ModelAdmin):
    list_display = ("id_tipo", "nombre_tipo", "cantidad", "dimensiones")
    search_fields = ("nombre_tipo",)


@admin.register(Bloque)
class BloqueAdmin(admin.ModelAdmin):
    list_display = (
        "id_bloque",
        "numero_bloque",
        "hora_entrada",
        "hora_salida",
        "nombre_jornada",
    )
    list_filter = ("nombre_jornada",)
