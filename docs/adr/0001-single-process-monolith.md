# ADR 0001: Single-process monolith with in-memory state

- **Status:** Accepted
- **Context:** The service offers four small, stateless governance capabilities (secret scan, config audit, pipeline render, spec trace) to one platform team. There is no persistent domain data and no cross-team ownership boundary.
- **Decision:**
  1. Ship one deployable FastAPI process. A modular monolith or microservices would add operational cost with no scaling or ownership benefit.
  2. Use a lightweight hexagonal layout: pure logic in `core/`, HTTP adapter in `routers/`, composition root in `main.py`, and typed providers in `dependencies.py` instead of reading `app.state` directly.
  3. Keep rate-limit counters and the audit ring buffer in memory; optionally append audit entries to a JSONL file.
  4. Authenticate with API keys (constant-time comparison, hashed actor ids). OAuth2/OIDC is documented but not implemented.
- **Consequences:**
  - Simple to run and test; no external dependencies.
  - With several replicas, rate limits and `/audit` are per replica. Use Redis for counters and ship the JSONL file to a central log store if scaled out.
  - Audit persistence currently lives in `core/audit_log.py`; extract an `AuditSink` Protocol when a second sink (SIEM, syslog) is needed.
  - Split `routers/governance.py` into per-capability routers once it grows beyond about ten endpoints.
- **Revisit when:** multiple replicas are needed, a second consumer team needs separate ownership, or persistent state is introduced.
