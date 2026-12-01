import json

from django.contrib.auth import get_user_model
from django.test import TestCase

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


class EducationApiTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="api-user",
            password="test-password",
        )
        self.client.force_login(user)

        self.jefe = JefeCarrera.objects.create(
            nombre_jefe="Jefa de informática",
            rut_jefe="10.000.000-1",
        )
        self.carrera = Carrera.objects.create(
            nombre_carrera="Informática",
            jefe_carrera=self.jefe,
        )
        tipo = Tipo.objects.create(nombre_tipo="Laboratorio")
        sala = Sala.objects.create(numero=101, tipo=tipo)
        docente = Docente.objects.create(
            nombre_docente="Ana Docente",
            rut_docente="11.000.000-2",
        )
        bloque = Bloque.objects.create(
            numero_bloque=1,
            hora_entrada="08:00",
            hora_salida="09:30",
            nombre_jornada=Bloque.Jornada.DIURNA,
        )
        self.asignatura = Asignatura.objects.create(
            nombre_asignatura="Programación",
            codigo=1001,
            sala=sala,
            docente=docente,
            bloque=bloque,
        )
        self.carrera.asignaturas.add(self.asignatura)

    def post_json(self, path, payload):
        return self.client.post(
            path,
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_api_requires_authentication(self):
        self.client.logout()

        response = self.client.get("/api/v1/alumnos/")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"], "Autenticación requerida.")

    def test_dashboard_requires_staff_and_renders_academic_summary(self):
        self.client.logout()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)

        staff_user = get_user_model().objects.create_user(
            username="dashboard-staff",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "myfirst.html")
        self.assertContains(response, "Sistema de Gestión Académica")
        self.assertContains(response, "Ana Docente")
        self.assertContains(response, "Programación")

    def test_staff_can_open_data_entry_forms(self):
        response = self.client.get("/agregar/")
        self.assertEqual(response.status_code, 302)

        staff_user = get_user_model().objects.create_user(
            username="entry-staff",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)
        response = self.client.get("/agregar/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "members/add_record.html")
        self.assertContains(response, "Ingreso de datos académicos")
        self.assertContains(response, "Asignaturas por carrera")

    def test_admin_uses_institution_branding_and_academic_styles(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Institución Educativa")
        self.assertContains(response, "--academic-blue")
        self.assertContains(response, ".login #header")

        staff_user = get_user_model().objects.create_superuser(
            username="admin-style-staff",
            password="test-password",
            email="",
        )
        self.client.force_login(staff_user)
        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "--academic-blue")
        self.assertContains(response, "Panel de administración académica")
        self.assertContains(response, "Gestión académica")

    def test_data_entry_forms_create_students_and_course_links(self):
        staff_user = get_user_model().objects.create_user(
            username="entry-writer",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)

        response = self.client.post(
            "/agregar/",
            {
                "form_type": "alumnos",
                "nombre_alumno": "Paula Estudiante",
                "rut_alumno": "14.000.000-5",
                "carrera": self.carrera.pk,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Alumno.objects.filter(rut_alumno="14.000.000-5").exists()
        )

        otra_carrera = Carrera.objects.create(
            nombre_carrera="Redes",
            jefe_carrera=self.jefe,
        )
        response = self.client.post(
            "/agregar/",
            {
                "form_type": "carrera-asignaturas",
                "carrera": otra_carrera.pk,
                "asignaturas": [self.asignatura.pk],
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            list(otra_carrera.asignaturas.values_list("pk", flat=True)),
            [self.asignatura.pk],
        )

    def test_student_crud_and_foreign_key_validation(self):
        response = self.post_json(
            "/api/v1/alumnos/",
            {
                "nombre_alumno": "Luis Estudiante",
                "rut_alumno": "12.000.000-3",
                "carrera_id": self.carrera.pk,
            },
        )

        self.assertEqual(response.status_code, 201)
        student_id = response.json()["id_alumno"]
        self.assertEqual(response.json()["carrera_id"], self.carrera.pk)

        response = self.client.patch(
            f"/api/v1/alumnos/{student_id}/",
            data=json.dumps({"nombre_alumno": "Luis Actualizado"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["nombre_alumno"], "Luis Actualizado")

        invalid = self.post_json(
            "/api/v1/alumnos/",
            {
                "nombre_alumno": "Sin carrera",
                "rut_alumno": "13.000.000-4",
                "carrera_id": 9999,
            },
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(Alumno.objects.count(), 1)

        deleted = self.client.delete(f"/api/v1/alumnos/{student_id}/")
        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(Alumno.objects.filter(pk=student_id).exists())

    def test_career_serializes_assignments_and_list_is_paginated(self):
        response = self.client.get("/api/v1/carreras/?page_size=1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(
            response.json()["results"][0]["asignaturas"],
            [self.asignatura.pk],
        )

    def test_put_requires_required_fields_and_resets_optional_fields(self):
        response = self.client.put(
            f"/api/v1/carreras/{self.carrera.pk}/",
            data=json.dumps({"cupos": 25}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("fields", response.json()["errors"])

        response = self.client.put(
            f"/api/v1/carreras/{self.carrera.pk}/",
            data=json.dumps(
                {
                    "nombre_carrera": self.carrera.nombre_carrera,
                    "jefe_carrera_id": self.jefe.pk,
                    "cupos": 25,
                    "asignaturas": [self.asignatura.pk],
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["cupos"], 25)
