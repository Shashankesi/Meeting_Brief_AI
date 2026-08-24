# Security Audit & Secrets Scan Report

## 1. Secrets & Credentials Scan
- `.env` file is strictly ignored via `.gitignore` (`.env`, `.env.*`, `!.env.example`).
- `.env.example` contains only non-sensitive placeholder templates.
- Scan across repository for committed API keys, tokens, and credentials: **0 leaked secrets found**.

## 2. File Upload & Storage Defenses
- **Path Traversal Guard**: Filenames are extracted using `os.path.basename()` and sanitized with alphanumeric regex `re.sub(r'[^a-zA-Z0-9_.-]', '_', raw_filename)`.
- **Upload Size Limit**: Files exceeding `MAX_UPLOAD_SIZE_MB` (default 250MB) are rejected with HTTP 400 before decoding.
- **Direct Execution Prevention**: Uploads are saved into a dedicated non-executable uploads directory (`./uploads`) and never executed as binary processes.

## 3. Database & Query Safety
- All database queries use SQLAlchemy ORM parameterization.
- No direct string concatenation or raw unescaped SQL execution in user-facing endpoints.

## 4. CORS & Network Security
- CORS origins configured via `settings.ALLOWED_ORIGINS` (defaults to development `*` with environment override).
- Production error handlers avoid leaking internal Python tracebacks to external users.
