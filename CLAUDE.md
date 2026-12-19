# CLAUDE.md — ai-cv-analyzer-backend

Contexto para agentes. Ver `README.md` para endpoints, variables de entorno y puesta en marcha.

## Qué es

API FastAPI que recibe CVs en PDF, extrae su texto con `PyPDFParser`, le pide a un LLM (DeepSeek, `init_chat_model("deepseek-flash")`) que rellene el modelo Pydantic `Candidate` comparándolo con una vacante, y guarda el resultado en PostgreSQL. El frontend Next.js está en `../ai-cv-analyzer-frontend` y consume esta API con `fetch`.

## Convenciones del código (respétalas)

- Un router por recurso en `app/routers/`, con prefijo en camelCase (`/jobVacancy`, `/candidates`) y endpoints con nombre de verbo en camelCase (`getCandidates`, `updateCandidate`, `postJobVacancy`). Las funciones Python usan el mismo nombre que la ruta.
- SQL crudo con `sqlalchemy.text()` y parámetros nombrados (`:id`). No hay ORM ni modelos de tabla. Las lecturas devuelven `response.mappings().all()` / `.first()`.
- Cada endpoint: `try` → query → `db.commit()` si escribe → return; `except Exception` → `print(...)` + `HTTPException(400, ...)`. Si lanzas un `HTTPException` con mensaje propio dentro del `try`, añade antes `except HTTPException: raise` para no perder el mensaje.
- Autenticación: dependencia `authUser` (de `app/routers/auth.py`) que devuelve el payload del JWT; el id del usuario es `authUser["id"]` (o `dataUser["id"]`). Toda consulta de datos se filtra por `user_id`.
- Columnas JSONB (`experience`, `education`, `languages`, `contact`) se insertan con `json.dumps(..., ensure_ascii=False)`; columnas `TEXT[]` se pasan como listas de Python.
- Los nombres de columna tienen erratas históricas que forman parte del contrato con el frontend: `compability`, `lenguages` (en `job_vacancy`). No las corrijas sin migrar BD y frontend a la vez.
- Mensajes de error al cliente en inglés; comentarios y prompts del LLM en español.

## Base de datos

- DDL en `app/database/001_tables.sql`; migraciones incrementales numeradas (`002_...sql`). Tablas: `users`, `status`, `job_vacancy`, `candidates`.
- `candidates.file_hash` (SHA-256 del PDF) + índice único `(user_id, file_hash)` impiden subir el mismo CV dos veces por usuario.
- `candidates.privacy_accepted_at`: fecha y hora (UTC) en que se confirmó el aviso de privacidad al analizar el CV; `NULL` en los candidatos anteriores a la migración `003`.
- Las validaciones de `app/schemas.py` (longitudes, obligatorios, rangos) reflejan estas tablas. Mantenerlas sincronizadas con el SQL y con `app/validations.ts` del frontend.

## Flujo de análisis (`/analyzer/uploadDocuments`)

1. Exige `privacy_accepted = true` (check del aviso de privacidad en el frontend); si no, 400 sin leer los archivos. Después lee todos los archivos y valida: extensión `.pdf`, content-type PDF, firma `%PDF-`, no vacíos, sin duplicados en la petición ni ya guardados (por hash). Si algo falla responde 400 con el motivo **antes** de llamar al LLM.
2. Por cada PDF: texto → LLM (`with_structured_output(Candidate)`) → candidato.
3. `postCandidates` inserta todos y devuelve las filas insertadas (con `id`); el commit es único al final (rollback si falla cualquiera).

## Comandos útiles

```powershell
venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
venv\Scripts\python.exe -m py_compile app\main.py app\schemas.py app\routers\*.py
```

No hay tests automatizados.
