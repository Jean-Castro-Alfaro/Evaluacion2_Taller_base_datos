from django.db import models


class JefeCarrera(models.Model):
    id_jefe_carrera = models.AutoField(primary_key=True)
    nombre_jefe = models.CharField(max_length=45)
    rut_jefe = models.CharField(max_length=45, unique=True)
    email_jefe = models.EmailField(max_length=45, unique=True, null=True, blank=True)

    class Meta:
        db_table = "Jefes_Carreras"

    def __str__(self):
        return self.nombre_jefe


class Carrera(models.Model):
    id_carrera = models.AutoField(primary_key=True)
    nombre_carrera = models.CharField(max_length=45, unique=True)
    cupos = models.IntegerField(null=True, blank=True)
    jefe_carrera = models.ForeignKey(
        JefeCarrera,
        db_column="Jefes_Carreras_id_jefe_carrera",
        on_delete=models.PROTECT,
        related_name="carreras",
    )
    asignaturas = models.ManyToManyField(
        "Asignatura",
        through="CarreraAsignatura",
        related_name="carreras",
    )

    class Meta:
        db_table = "Carreras"

    def __str__(self):
        return self.nombre_carrera


class Alumno(models.Model):
    id_alumno = models.AutoField(primary_key=True)
    nombre_alumno = models.CharField(max_length=45)
    rut_alumno = models.CharField(max_length=45, unique=True)
    carrera = models.ForeignKey(
        Carrera,
        db_column="Carreras_id_carrera",
        on_delete=models.PROTECT,
        related_name="alumnos",
    )

    class Meta:
        db_table = "Alumnos"

    def __str__(self):
        return self.nombre_alumno


class Tipo(models.Model):
    id_tipo = models.AutoField(primary_key=True)
    nombre_tipo = models.CharField(max_length=45)
    cantidad = models.IntegerField(null=True, blank=True)
    dimensiones = models.CharField(max_length=45, null=True, blank=True)

    class Meta:
        db_table = "Tipos"

    def __str__(self):
        return self.nombre_tipo


class Sala(models.Model):
    id_sala = models.AutoField(primary_key=True)
    numero = models.IntegerField(unique=True)
    capacidad = models.IntegerField(null=True, blank=True)
    tipo = models.ForeignKey(
        Tipo,
        db_column="Tipos_id_tipo",
        on_delete=models.PROTECT,
        related_name="salas",
    )

    class Meta:
        db_table = "Salas"

    def __str__(self):
        return str(self.numero)


class Docente(models.Model):
    id_docente = models.AutoField(primary_key=True)
    nombre_docente = models.CharField(max_length=45)
    rut_docente = models.CharField(max_length=45, unique=True)
    email_docente = models.EmailField(max_length=45, unique=True, null=True, blank=True)

    class Meta:
        db_table = "Docentes"

    def __str__(self):
        return self.nombre_docente


class Bloque(models.Model):
    class Jornada(models.TextChoices):
        DIURNA = "diurna", "Diurna"
        NOCTURNA = "nocturna", "Nocturna"

    id_bloque = models.AutoField(primary_key=True)
    numero_bloque = models.IntegerField()
    hora_entrada = models.TimeField()
    hora_salida = models.TimeField()
    nombre_jornada = models.CharField(max_length=8, choices=Jornada.choices)

    class Meta:
        db_table = "Bloques"

    def __str__(self):
        return f"Bloque {self.numero_bloque} ({self.nombre_jornada})"


class Asignatura(models.Model):
    id_asignatura = models.AutoField(primary_key=True)
    nombre_asignatura = models.CharField(max_length=45, unique=True)
    codigo = models.IntegerField(unique=True)
    sala = models.ForeignKey(
        Sala,
        db_column="Salas_id_sala",
        on_delete=models.PROTECT,
        related_name="asignaturas",
    )
    docente = models.ForeignKey(
        Docente,
        db_column="Docentes_id_docente",
        on_delete=models.PROTECT,
        related_name="asignaturas",
    )
    bloque = models.ForeignKey(
        Bloque,
        db_column="Bloques_id_bloque",
        on_delete=models.PROTECT,
        related_name="asignaturas",
    )

    class Meta:
        db_table = "Asignaturas"

    def __str__(self):
        return self.nombre_asignatura


class CarreraAsignatura(models.Model):
    pk = models.CompositePrimaryKey("carrera", "asignatura")
    carrera = models.ForeignKey(
        Carrera,
        db_column="Carreras_id_carrera",
        on_delete=models.CASCADE,
    )
    asignatura = models.ForeignKey(
        Asignatura,
        db_column="Asignaturas_id_asignatura",
        on_delete=models.CASCADE,
    )

    class Meta:
        db_table = "Carreras_has_Asignaturas"
