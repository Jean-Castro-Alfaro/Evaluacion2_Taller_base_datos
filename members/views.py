import json

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import EmptyPage, Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views import View

from .forms import (
    AlumnoForm,
    AsignaturaForm,
    BloqueForm,
    CarreraAsignaturasForm,
    CarreraForm,
    DocenteForm,
    JefeCarreraForm,
    SalaForm,
    TipoForm,
)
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


RESOURCE_MODELS = {
    "alumnos": Alumno,
    "asignaturas": Asignatura,
    "bloques": Bloque,
    "carreras": Carrera,
    "docentes": Docente,
    "jefes-carrera": JefeCarrera,
    "salas": Sala,
    "tipos": Tipo,
}
DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 100
ADD_FORMS = (
    ("jefes", "Jefaturas de carrera", JefeCarreraForm),
    ("tipos", "Tipos de sala", TipoForm),
    ("salas", "Salas", SalaForm),
    ("docentes", "Docentes", DocenteForm),
    ("bloques", "Bloques horarios", BloqueForm),
    ("asignaturas", "Asignaturas", AsignaturaForm),
    ("carreras", "Carreras", CarreraForm),
    ("alumnos", "Alumnos", AlumnoForm),
    ("carrera-asignaturas", "Asignaturas por carrera", CarreraAsignaturasForm),
)


def parse_json(request: HttpRequest):
    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({"error": "El cuerpo debe contener JSON válido."}, status=400)
    if not isinstance(payload, dict):
        return None, JsonResponse({"error": "El cuerpo JSON debe ser un objeto."}, status=400)
    return payload, None


def serialize(instance):
    data = {
        field.attname: getattr(instance, field.attname)
        for field in instance._meta.concrete_fields
    }
    for field in instance._meta.many_to_many:
        data[field.name] = list(
            getattr(related, field.remote_field.model._meta.pk.attname)
            for related in getattr(instance, field.name).all()
        )
    return data


def model_queryset(model):
    foreign_keys = [
        field.name
        for field in model._meta.fields
        if field.is_relation and field.many_to_one
    ]
    many_to_many = [field.name for field in model._meta.many_to_many]
    return (
        model.objects.select_related(*foreign_keys)
        .prefetch_related(*many_to_many)
        .order_by(model._meta.pk.name)
    )


class ResourceView(View):
    model = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Autenticación requerida."}, status=401)
        self.model = RESOURCE_MODELS.get(kwargs.pop("resource", ""))
        if self.model is None:
            return JsonResponse({"error": "Recurso no encontrado."}, status=404)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, pk=None):
        if pk is not None:
            instance = model_queryset(self.model).filter(pk=pk).first()
            if instance is None:
                return JsonResponse({"error": "Registro no encontrado."}, status=404)
            return JsonResponse(serialize(instance))

        try:
            page_number = int(request.GET.get("page", "1"))
            page_size = int(request.GET.get("page_size", DEFAULT_PAGE_SIZE))
            if page_number < 1 or not 1 <= page_size <= MAX_PAGE_SIZE:
                raise ValueError
        except ValueError:
            return JsonResponse(
                {
                    "error": (
                        f"page debe ser positivo y page_size debe estar entre 1 y "
                        f"{MAX_PAGE_SIZE}."
                    )
                },
                status=400,
            )

        paginator = Paginator(model_queryset(self.model), page_size)
        try:
            page = paginator.page(page_number)
        except EmptyPage:
            return JsonResponse({"error": "La página solicitada no existe."}, status=400)

        return JsonResponse(
            {
                "count": paginator.count,
                "page": page.number,
                "page_size": page_size,
                "results": [serialize(instance) for instance in page.object_list],
            }
        )

    def post(self, request, pk=None):
        if pk is not None:
            return JsonResponse(
                {"error": "POST solo está disponible en la colección del recurso."},
                status=405,
            )
        payload, error = parse_json(request)
        if error:
            return error

        instance = self.model()
        try:
            with transaction.atomic():
                self.apply_payload(instance, payload)
                instance.full_clean()
                instance.save()
                self.apply_many_to_many(instance, payload)
        except ValidationError as exc:
            return self.validation_error(exc)
        except IntegrityError:
            return JsonResponse(
                {"error": "El registro infringe una restricción de integridad."},
                status=409,
            )

        return JsonResponse(serialize(instance), status=201)

    def put(self, request, pk=None):
        return self.update(request, pk, partial=False)

    def patch(self, request, pk=None):
        return self.update(request, pk, partial=True)

    def update(self, request, pk, partial):
        instance = model_queryset(self.model).filter(pk=pk).first()
        if instance is None:
            return JsonResponse({"error": "Registro no encontrado."}, status=404)
        payload, error = parse_json(request)
        if error:
            return error

        try:
            with transaction.atomic():
                self.apply_payload(instance, payload)
                if not partial:
                    self.apply_put_defaults(instance, payload)
                instance.full_clean()
                instance.save()
                self.apply_many_to_many(instance, payload)
        except ValidationError as exc:
            return self.validation_error(exc)
        except IntegrityError:
            return JsonResponse(
                {"error": "El registro infringe una restricción de integridad."},
                status=409,
            )

        return JsonResponse(serialize(instance))

    def delete(self, _, pk=None):
        instance = model_queryset(self.model).filter(pk=pk).first()
        if instance is None:
            return JsonResponse({"error": "Registro no encontrado."}, status=404)
        try:
            instance.delete()
        except IntegrityError:
            return JsonResponse(
                {"error": "El registro está siendo utilizado y no puede eliminarse."},
                status=409,
            )
        return HttpResponse(status=204)

    def apply_payload(self, instance, payload):
        valid_fields = {
            field.attname: field for field in instance._meta.concrete_fields
        }
        valid_fields.update(
            {field.name: field for field in instance._meta.many_to_many}
        )

        unknown = set(payload) - set(valid_fields)
        if unknown:
            raise ValidationError(
                {"fields": f"Campos desconocidos: {', '.join(sorted(unknown))}."}
            )

        for key, value in payload.items():
            field = valid_fields[key]
            if field.primary_key:
                raise ValidationError({key: "El identificador se genera automáticamente."})
            if field.many_to_many:
                continue
            setattr(instance, field.attname, field.clean(value, instance))

    def apply_many_to_many(self, instance, payload):
        for field in instance._meta.many_to_many:
            if field.name not in payload:
                continue
            ids = payload[field.name]
            if not isinstance(ids, list) or any(type(value) is not int for value in ids):
                raise ValidationError(
                    {field.name: "Debe ser una lista de identificadores enteros."}
                )
            related_model = field.remote_field.model
            related = related_model.objects.filter(pk__in=ids)
            if related.count() != len(set(ids)):
                raise ValidationError(
                    {field.name: "Uno o más identificadores no existen."}
                )
            getattr(instance, field.name).set(related)

    def apply_put_defaults(self, instance, payload):
        missing = []
        for field in instance._meta.concrete_fields:
            if field.primary_key or field.attname in payload:
                continue
            if field.has_default():
                value = field.get_default()
            elif field.null:
                value = None
            elif field.blank:
                value = field.get_default()
            else:
                missing.append(field.attname)
                continue
            setattr(instance, field.attname, value)

        if missing:
            raise ValidationError(
                {"fields": f"Campos requeridos ausentes: {', '.join(missing)}."}
            )

        for field in instance._meta.many_to_many:
            if field.name not in payload:
                getattr(instance, field.name).clear()

    @staticmethod
    def validation_error(exc):
        errors = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return JsonResponse({"errors": errors}, status=400)


@staff_member_required
def members(request):
    context = {
        "counts": [
            {"label": "Alumnos", "value": Alumno.objects.count()},
            {"label": "Carreras", "value": Carrera.objects.count()},
            {"label": "Asignaturas", "value": Asignatura.objects.count()},
            {"label": "Docentes", "value": Docente.objects.count()},
            {"label": "Salas", "value": Sala.objects.count()},
            {"label": "Tipos de sala", "value": Tipo.objects.count()},
            {"label": "Bloques", "value": Bloque.objects.count()},
            {"label": "Jefes de carrera", "value": JefeCarrera.objects.count()},
        ],
        "alumnos": Alumno.objects.select_related("carrera").order_by("nombre_alumno")[:5],
        "carreras": (
            Carrera.objects.select_related("jefe_carrera")
            .annotate(asignatura_count=Count("asignaturas"))
            .order_by("nombre_carrera")[:5]
        ),
        "asignaturas": (
            Asignatura.objects.select_related("docente", "sala", "bloque")
            .order_by("nombre_asignatura")[:5]
        ),
    }
    return render(request, "myfirst.html", context)


@staff_member_required
def add_record(request):
    bound_key = None
    bound_form = None

    if request.method == "POST":
        bound_key = request.POST.get("form_type", "")
        form_definition = next(
            (item for item in ADD_FORMS if item[0] == bound_key),
            None,
        )
        if form_definition is None:
            messages.error(request, "No se reconoció el formulario enviado.")
            return redirect("add-record")

        form_class = form_definition[2]
        bound_form = form_class(request.POST)
        if bound_form.is_valid():
            try:
                with transaction.atomic():
                    bound_form.save()
            except IntegrityError:
                bound_form.add_error(
                    None,
                    "No se pudo guardar por un dato duplicado o una relación inválida.",
                )
            else:
                messages.success(
                    request,
                    f"{form_definition[1]}: registro guardado correctamente.",
                )
                return redirect("add-record")

    sections = [
        {
            "key": key,
            "title": title,
            "form": bound_form if key == bound_key else form_class(),
        }
        for key, title, form_class in ADD_FORMS
    ]
    return render(request, "members/add_record.html", {"sections": sections})
