# AI CV Analyzer — Backend

API REST en **FastAPI** que analiza CVs en PDF contra una vacante usando un LLM (DeepSeek vía LangChain) y guarda el resultado estructurado de cada candidato en **PostgreSQL**.

El frontend (Next.js) vive en el repositorio hermano `ai-cv-analyzer-frontend`.

## Stack

- Python 3.14, FastAPI, Uvicorn
- SQLAlchemy 2 (solo `text()` con SQL crudo, sin ORM/modelos) + psycopg2
- PostgreSQL
- LangChain (`init_chat_model("deepseek-flash")` + `with_structured_output`) y `PyPDFParser` (pypdf) para leer los PDFs
- Autenticación con JWT (PyJWT, HS256) y contraseñas con bcrypt

## Estructura

```
app/
  main.py               # Crea la app, CORS y registra los routers
  schemas.py            # Modelos Pydantic (request bodies y salida estructurada del LLM)
  database/
    db.py               # Engine + get_db() (dependencia de sesión)
    001_tables.sql      # DDL de las tablas
    002_candidates_file_hash.sql  # Migración: hash del PDF para evitar CVs repetidos
    003_candidates_privacy_accepted_at.sql  # Migración: fecha en que se confirmó el aviso de privacidad
  routers/
    users.py            # /users
    auth.py             # /auth  + dependencia authUser (valida el JWT)
    analyzer.py         # /analyzer (sube PDFs y los analiza con el LLM)
    candidates.py       # /candidates
    job_vacancy.py      # /jobVacancy
    status.py           # /status
```

## Variables de entorno (`.env`)

| Variable | Uso |
|---|---|
| `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME` | Conexión a PostgreSQL |
| `FRONTEND_CONNECTION` | Origen permitido por CORS (URL del frontend) |
| `JWT_SECRET` | Secreto para firmar/verificar los JWT |
| `DEEPSEEK_API_KEY` | API key del LLM |

## Puesta en marcha

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Base de datos: ejecutar en orden `app/database/001_tables.sql`, `app/database/002_candidates_file_hash.sql` y `app/database/003_candidates_privacy_accepted_at.sql`. Insertar los estados:

```sql
INSERT INTO status (status) VALUES ('new'), ('contacted'), ('interview'), ('offer'), ('discard');
```

Los usuarios se crean directamente en la tabla `users` (no hay endpoint de registro); en el primer login el usuario define su contraseña (`new_password = TRUE`).

## Endpoints

Todos excepto `/users/getUser`, `/auth/login` y `/auth/postPassword` requieren `Authorization: Bearer <token>`.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/users/getUser?email=` | Devuelve `email` y `new_password` (para saber si el usuario debe crear contraseña) |
| POST | `/auth/postPassword` | Define la contraseña inicial (`{email, password}`) |
| POST | `/auth/login` | Devuelve el JWT (expira en 2 h) |
| POST | `/analyzer/uploadDocuments` | `multipart/form-data`: `data` (vacante en JSON) + `files[]` (PDFs) + `privacy_accepted` (debe ser `true`: los candidatos aceptaron el aviso de privacidad; la fecha se guarda en `candidates.privacy_accepted_at`). Valida que sean PDF y que no estén repetidos, analiza cada CV y guarda los candidatos |
| GET | `/candidates/getCandidates` | Candidatos del usuario |
| GET | `/candidates/getSavedCandidates` | Candidatos guardados (`saved = true`) con el título de la vacante |
| PUT | `/candidates/updateCandidate` | Actualiza `status`, `saved` y `note` |
| DELETE | `/candidates/deleteCandidate/{id}` | Elimina un candidato del usuario |
| GET | `/jobVacancy/getJobVacancies` | Vacantes del usuario |
| POST | `/jobVacancy/postJobVacancy` | Crea una vacante |
| PUT | `/jobVacancy/updateJobVacancy` | Edita una vacante |
| DELETE | `/jobVacancy/deleteJobVacancy/{id}` | Elimina una vacante; sus candidatos se conservan con `job_vacancy_id = NULL` |
| GET | `/status/getStatus` | Catálogo de estados |

## Validaciones

Las restricciones de longitud y obligatoriedad de los modelos Pydantic (`app/schemas.py`) se corresponden con las columnas de `001_tables.sql`. Si cambias una columna, actualiza también el modelo y las validaciones del frontend (`app/validations.ts` en el frontend).
