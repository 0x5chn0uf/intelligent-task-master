🎨🎨🎨 ENTERING CREATIVE PHASE: ARCHITECTURE

## Component Description
**Database Backup & Restore Helpers** – a framework-agnostic utility module that encapsulates the mechanics of creating logical PostgreSQL backups (via `pg_dump`) and performing restores (`pg_restore`). It must serve three callers:
1. Local CLI/Makefile commands for ad-hoc ops.
2. Celery scheduled tasks for automated nightly backups & retention cleanup.
3. FastAPI admin endpoints for on-demand backups/restores via HTTP.

## Requirements & Constraints
1. **Security**: no hard-coded credentials; rely on ENV vars or explicit `env` mapping.  
2. **Integrity**: produce gzip-compressed dumps with SHA-256 hash; verify before restore.  
3. **Portability**: keep logic free of FastAPI/Celery specifics; pure Python + `subprocess`.  
4. **Auditability**: emit structured audit logs (`DB_BACKUP_…`, `DB_RESTORE_…`) enriched with `trace_id`, `user_id`, dump size, hash.  
5. **Scalability**: support future plug-in storage adapters (S3, GCS, Azure) without refactor.  
6. **Safety**: block production restores unless explicit `force=True`.  
7. **Testability**: design for 90 %+ unit coverage using mocks; no `shell=True`.  
8. **Performance**: sustain ≤ 30 s logical backup of 1 GB database on staging hardware.

## Options Analysis

### Option A – Shell-Out to `pg_dump` / `pg_restore` (Logical Dump)
*Implementation*: Build argument list, call `subprocess.run(["pg_dump", …])`, stream to gzip.
*Pros*
• Mirrors DBA best-practices; proven & battle-tested.  
• Dump is versioned text → granular restore of specific objects.  
• Works inside existing Docker images (pg-client packages already installed).  
• Simple dependency graph (only stdlib + gzip + hashlib).  

*Cons*
• Slight overhead of process spawn.  
• Large dumps may be slower than physical basebackup.  
• Requires pg-client version parity with server (need image pinning).

### Option B – Use `psycopg2` COPY TO STDOUT for Logical Backup
*Implementation*: Connect via psycopg, issue `COPY (SELECT pg_dump …)` alike or loop over tables.
*Pros*
• Stays inside Python – no external binaries.  
• Allows fine-grained streaming control (async + chunked).

*Cons*
• Re-implementing large parts of pg_dump logic (schema, ACLs, sequences).  
• Hard to guarantee cross-version compatibility.  
• Time-consuming to maintain; risk of partial dumps.

### Option C – Physical Backup via `pg_basebackup` (WAL Streaming)
*Implementation*: Shell-out to `pg_basebackup`, archive WAL segments; store tarball.
*Pros*
• Point-in-time recovery; complete DB state inc. indexes.  
• Faster restore for very large datasets.

*Cons*
• Requires superuser / replication privileges.  
• Generates larger artefacts; needs matching server settings.  
• Overkill for current  <5 GB logical size; more ops complexity.

## Recommended Approach
**Option A – Shell-out to `pg_dump` / `pg_restore`** is the most pragmatic and maintainable choice for our current scale (< 5 GB, logical backups sufficient) and aligns with existing Docker tooling.

## Implementation Guidelines
1. **Module Layout**: `backend/app/utils/db_backup.py` exporting:
   ```python
   class BackupError(RuntimeError): ...
   class RestoreError(RuntimeError): ...

   def build_pg_dump_cmd(output_file: Path, *, env: dict | None = None, format: str = "custom") -> list[str]: ...
   def build_pg_restore_cmd(dump_path: Path, *, target_db_url: str | None = None, env: dict | None = None) -> list[str]: ...

   def create_dump(output_dir: Path, *, compress: bool = True, label: str | None = None, env: dict | None = None) -> Path: ...
   def restore_dump(dump_path: Path, *, force: bool = False, target_db_url: str | None = None, env: dict | None = None) -> None: ...
   ```
2. **Safety Guards**: `restore_dump` checks `settings.environment != "production"` unless `force=True`; raises `RestoreError` otherwise.
3. **Compression & Hashing**: stream `pg_dump` stdout → gzip → temp file → compute SHA-256 → `path.rename(f"{ts}_{hash8}.sql.gz")`.
4. **Structured Logging**: use `structlog` context vars; on success emit size, hash, duration; on failure include exception class & cmd.
5. **Audit Trail**: leverage `utils.logging.audit(event="DB_BACKUP_SUCCEEDED", **metadata)`; ensure `trace_id` propagation.
6. **Dependency Injection**: accept `runner: Callable[..., CompletedProcess] = subprocess.run` kwarg in internal helpers to mock easily.
7. **Settings**: extend `settings.backup` – `DIR`, `RETENTION_DAYS`, `PGDUMP_PATH`, `PGRESTORE_PATH` with sane defaults.
8. **Extensibility**: keep S3 upload as separate function `upload_to_storage(path: Path, adapter: StorageAdapter = ...)` – will be fulfilled in Subtask 8.4.
9. **Unit Tests**: mock `subprocess.run`, `gzip.open`, `hashlib.sha256`, assert correct cmd, hash length, error bubbling.
10. **Property Tests**: Hypothesis for random labels/paths ensuring cmd has no spaces or shell meta characters.

## Verification Checkpoint
- [ ] Commands generated match expected list, no `shell=True`.  
- [ ] Dump files gzipped & include 8-char hash prefix.  
- [ ] Structured audit logs emitted on success/failure.  
- [ ] Production restore blocked w/o `force=True`.  
- [ ] Unit+property tests ≥ 90 % coverage.  
- [ ] Meets ≤ 30 s dump benchmark on staging sample.

🎨🎨🎨 EXITING CREATIVE PHASE 