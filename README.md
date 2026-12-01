# Backend de Institución Educativa

Backend Django con API JSON y panel administrativo para carreras, alumnos,
asignaturas, docentes, salas, tipos de sala, bloques y jefaturas de carrera.
Los modelos corresponden al esquema MySQL `mydb` entregado.

## Configuración

Instala dependencias:

```powershell
python -m pip install -r requirements.txt
```

Configura estas variables de entorno antes de iniciar el servidor:

```text
DJANGO_SECRET_KEY=<clave aleatoria privada>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=mysql
DB_NAME=mydb
DB_USER=<usuario MySQL>
DB_PASSWORD=<contraseña MySQL>
DB_HOST=127.0.0.1
DB_PORT=3306
```

MySQL es el motor predeterminado. Para ejecutar pruebas locales se puede usar
`DB_ENGINE=sqlite`.

Si se parte de una base vacía, crea primero el esquema configurado:

```sql
CREATE DATABASE mydb CHARACTER SET utf8mb4;
```

### Base existente del archivo SQL

Importa `db_institucion_educativa3.sql` en MySQL. Como el archivo crea el esquema
`mydb`, configura `DB_NAME=mydb`. Luego registra las migraciones de la app como
aplicadas para no modificar las tablas ya importadas y aplica las migraciones
restantes de Django:

Desde `cmd.exe`, por ejemplo:

```cmd
mysql -u root -p < "C:\Users\ALUMNO\Desktop\Jean Castro\base de datos 2do semestre\db_institucion_educativa3.sql"
```

```powershell
python manage.py migrate members 0002 --fake
python manage.py migrate
```

Para una base vacía, omite la importación y ejecuta `python manage.py migrate`.

Crea un usuario para el panel/API y arranca el servidor:

```powershell
python manage.py createsuperuser
python manage.py runserver
```

## Cuenta local de prueba

En la base SQLite local se creó el usuario administrador `usuario_prueba` para
probar el panel y los formularios. La contraseña se mantiene fuera de este
README y del repositorio; esta cuenta es solo para desarrollo local y no debe
usarse en producción.

## API

La API está bajo `/api/v1/` y requiere una sesión de usuario Django. Inicia
sesión desde `/admin/login/`; las operaciones que modifican datos también
requieren el token CSRF de esa sesión.

| Recurso | Ruta |
| --- | --- |
| Alumnos | `/api/v1/alumnos/` |
| Asignaturas | `/api/v1/asignaturas/` |
| Bloques | `/api/v1/bloques/` |
| Carreras | `/api/v1/carreras/` |
| Docentes | `/api/v1/docentes/` |
| Jefes de carrera | `/api/v1/jefes-carrera/` |
| Salas | `/api/v1/salas/` |
| Tipos de sala | `/api/v1/tipos/` |

Cada recurso admite `GET` paginado, `POST`, y operaciones por identificador:
`GET`, `PUT`, `PATCH` y `DELETE`. La paginación acepta `page` y `page_size`
(máximo 100). En JSON, las claves foráneas se envían como `<campo>_id`; las
asignaturas de una carrera se asignan con `"asignaturas": [1, 2]`.

El esquema proporcionado no contiene entidades de semestre, año académico,
matrícula ni inscripción semestral; por tanto, el backend respeta sus tablas y
no inventa esos datos. Para gestionar ofertas o matrículas por semestre habría
que ampliar primero el esquema relacional.
