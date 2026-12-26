# CLAUDE.md : FaireHire AI

Instructions for Claude Code. Read this whole file before changing anything. Work through the phases in section 10 in order, one phase per branch, and do not start a phase until the previous one passes its Definition of Done (section 11). No commits or pushes. Give the owner commands and define what each step does.

---

## 1. Project purpose

FaireHire AI is a responsible resume-screening tool. It removes identity-linked information (PII) from resumes, ranks candidates against a job description on skills and experience only, flags company hiring-risk news, and logs every decision for audit. Owner: Geraldine Nnene (public repo: github.com/Geraldine88/FaireHire_AI).

Two goals drive the work:
1. Make the architecture clean and as secure as practical, because the tool handles candidate PII and influences hiring decisions.
2. Package it as an agent skill for the Agensi.io marketplace (free edition first, paid edition later).

## 2. Standing rules for Claude Code

- Never commit secrets. `.env` stays git-ignored.
- Never log, print, persist, display, or return raw resume text or PII outside the PII vault (section 6.4).
- Fail closed: if PII detection, validation, or a security check errors, stop and return an error. Never fall back to un-anonymized text.
- Write tests with every change. Run `ruff`, `mypy --strict`, `bandit`, `pip-audit`, and `pytest` before declaring a phase done.
- Do not add features beyond the phase you are in. Ask the owner before adding paid services or new third-party APIs.
- README and docs use active first-person voice ("I built…", "I anonymize…"). The owner prefers that style.
- Prefer complete, runnable code over snippets. Keep functions small and typed.
- Never claim capabilities the code does not have (for example, do not write "spaCy" in docs unless spaCy is really used).
- Target Python 3.11–3.13 (`requires-python = ">=3.11,<3.14"`); CI tests 3.11 and 3.13. The owner's machine has 3.13 and 3.14 (no 3.12); the venv uses 3.13 (`py -3.13 -m venv .venv`). Raise the upper bound only once spaCy and the other dependencies ship wheels for 3.14.

## 3. Current state (verified against the repo on 2026-12-18)

The repo has one commit (`28880ce First Commit`). Most files are **empty placeholders**. Only these files have code:

| File | What it does |
|---|---|
| `core/pii_detection.py` | Regex for email, phone, name (buggy, see section 4) |
| `core/anonymization.py` | Replaces detected PII with `<EMAIL_n>`, `<PHONE_n>`, `<NAME_n>` tokens and returns the replacement map |
| `core/embeddings.py` | sentence-transformers wrapper (broken: `self.model_name` vs `self.model`) |
| `core/fake_model_client.py` | Random-score fake LLM (broken: `cids` vs `cid`) |
| `core/ranking.py` | Prompt builder; returns raw model output unparsed |
| `core/parsing.py` | `.txt` reader only |
| `core/explainability.py` | Small stub |
| `app/main.py` | Streamlit page wiring the above |
| `README.md`, `Architecture_diagram.txt` | Descriptions that promise more than the code does |

Empty (0 bytes): `Dockerfile`, every file in `config/`, `security/`, `evaluation/`, `tests/`, `docs/`, `app/pages/`, `app/components/`, and `core/utils.py`.

Not in the repo: `.gitignore`, `pyproject.toml`, `requirements.txt`, `.env.example`. Committed by mistake: `.idea/`, `core/__pycache__/*.pyc`, `security/New PY File.py`, `evaluation/New PY File.py`.

Earlier drafts written outside this repo (Groq client, PDF/DOCX parsing, job URL scraper, company news, TF-IDF ranker, Agensi `SKILL.md` and zip) are **not present**. Do not assume they exist. Build them fresh, in the target architecture, in the phase that owns them.

## 4. Known defects (fix in Phase 1, each with a regression test)

Crashes:
1. **`app/main.py` imports `django_mysql` and `openai`**, which are unused and not dependencies. The app fails at import. Remove them.
2. **`anonymize_text` is shadowed** in `app/main.py`: `anonymize_text, replacement_map, pii = anonymize_text(...)` rebinds the function name to a string, so the second uploaded file crashes. Rename the variable.
3. **`core/embeddings.py`** stores the model in `self.model_name` but calls `self.model.encode`. AttributeError.
4. **`core/fake_model_client.py`** loops `for cids in ids` but uses `cid`. NameError. Also replace the bare `except:` with `except ValueError:`.
5. **`candidates` is undefined** when "Rank Candidates" is clicked before uploading files. Guard it and keep state in `st.session_state` (anonymized text only).

PII and privacy bugs:
6. **Phone numbers are never anonymized.** `pii_detect` returns the key `phone_number`; `anonymize_text` reads `pii.get('phone')`.
7. **Phone regex returns tuples of capture groups**, not the matched number, so even with the key fixed the replacement fails silently. Use non-capturing groups or `re.finditer(...).group(0)`.
8. **Name regex over-redacts and under-redacts.** `\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\b` matches any capitalized words ("Python", "Machine Learning", sentence starts) and misses ALL-CAPS, lowercase, hyphenated, apostrophe, and non-Latin names. Replace with spaCy NER plus rules (section 6.5).
9. **Substring replacement corrupts text.** `str.replace` of a short token ("Al") changes unrelated words ("Algorithms"). Replace from detected spans, longest-first, with word boundaries.
10. **The UI leaks PII.** `st.json(c['pii'])` prints every detected email, phone, and name on screen, and `raw_text` and `replacement_map` are kept in the candidates list. Show only category counts; never hold the map in the UI.

Logic bugs:
11. **`ranking.py` returns the raw model output** (`# TODO: parse JSON safely`) and the prompt says `"explaination"`. Parse and validate into typed results.
12. **Embeddings are computed but never used** for ranking, and the model loads on every rerun. Use them in a hybrid score behind a port, or remove them.
13. **README and code disagree** (README lists spaCy, bias detection, audit logging, PDF support). Align them.
14. Product name is spelled three ways ("FaireHire", "FairHire", "FairHaire"). Use **FaireHire** everywhere.

## 5. Target architecture (clean architecture)

Dependencies point inward only. Inner layers never import outer layers.

```
FaireHire_AI/
├── src/fairehire/
│   ├── domain/                  # pure Python, no I/O; only pydantic allowed as a third-party import
│   │   ├── entities.py          # Resume, AnonymizedResume, JobPosting, Candidate, RankingResult
│   │   ├── value_objects.py     # PiiSpan, Score(0-100), CandidateId, Severity
│   │   └── errors.py            # DomainError, ValidationError, SecurityError
│   ├── application/             # use cases; depend only on domain + ports
│   │   ├── ports.py             # Protocols: PiiDetector, Ranker, JobFetcher, NewsProvider,
│   │   │                        #   AuditLog, PiiVault, Clock, RateLimiter
│   │   ├── anonymize_resume.py
│   │   ├── rank_candidates.py
│   │   ├── check_company_news.py
│   │   ├── fairness_report.py
│   │   └── fetch_job_posting.py
│   ├── adapters/                # implement ports; all I/O lives here
│   │   ├── pii/                 # spacy_regex_detector.py
│   │   ├── ranking/             # tfidf_ranker.py, embedding_ranker.py, groq_ranker.py, fake_ranker.py
│   │   ├── parsing/             # pdf.py, docx.py, txt.py (hardened)
│   │   ├── web/                 # safe_http.py (SSRF-safe), greenhouse.py, lever.py, news_rss.py, newsapi.py
│   │   ├── audit/               # hashchain_file_log.py
│   │   └── vault/               # encrypted_vault.py (AES-GCM)
│   ├── interfaces/              # thin delivery layers, no business logic
│   │   ├── cli/                 # entry points the Agensi skill calls
│   │   ├── streamlit_app/       # UI only
│   │   └── api/                 # optional FastAPI
│   ├── config.py                # typed settings (pydantic-settings), env only
│   └── composition.py           # the ONLY place concrete adapters are wired to ports
├── skill/                       # built artifacts for Agensi (section 9), git-ignored
├── scripts/build_skill.py
├── tests/ (unit/ integration/ security/ fairness/ fixtures/)
├── pyproject.toml, requirements.lock (hashed), .env.example, .gitignore, .dockerignore
├── Dockerfile, .github/workflows/ci.yml, .pre-commit-config.yaml
├── SECURITY.md, CLAUDE.md, README.md, docs/
```

Rules:
- The type system enforces privacy: `Ranker` and any external call accept `AnonymizedResume`, never `Resume`. Only `AnonymizeResume` can construct an `AnonymizedResume`.
- Pydantic v2 models at every boundary (CLI args, HTTP, LLM output, file input, YAML config).
- `composition.py` builds the object graph. Use cases receive ports through constructors, so every adapter is swappable and testable with fakes.
- No module-level side effects (no network, model load, or file access at import time).
- No `sys.path.insert` hacks. Install the package (`pip install -e ".[dev]"`).
- Delete the old `core/`, `app/`, `security/`, `evaluation/` folders once their code has moved and tests are green.

## 6. Security requirements (highest practical level)

### 6.1 Threat model
Write `docs/threat_model.md` in STRIDE style. Assets: candidate PII, the replacement map, rankings, audit log, API keys. Actors: malicious resume authors, malicious job URLs, curious or hostile skill users, compromised dependencies. List each threat with mitigation and residual risk.

### 6.2 Input validation
- Resume files: max 5 MB, max 15 PDF pages, max 100,000 extracted characters. Detect type by magic bytes, not extension. Reject encrypted PDFs, PDFs with JavaScript or embedded files, DOCX with macros (`vbaProject.bin`) or external relationships. Guard against zip bombs (check total uncompressed size and compression ratio before parsing).
- Parse in a time-limited subprocess where practical.
- Normalize text (Unicode NFKC) and strip control and zero-width characters before PII detection, so invisible characters cannot hide PII or injected instructions.

### 6.3 SSRF-safe URL fetching (`adapters/web/safe_http.py`)
- `https` only.
- Host allowlist by default: `boards.greenhouse.io`, `boards-api.greenhouse.io`, `jobs.lever.co`, `api.lever.co`, plus `FAIREHIRE_ALLOWED_JOB_HOSTS`. Generic scraping is OFF by default.
- Resolve DNS once; reject private, loopback, link-local (including 169.254.169.254), multicast, reserved, and IPv6 equivalents (including IPv4-mapped); connect to the vetted IP to block DNS rebinding.
- Re-validate every redirect (max 3); cap response at 2 MB and 10 s; stream the body.
- Do not scrape LinkedIn or Indeed (their terms forbid it). Use official job-board APIs, or let the user paste the description.
- Tests with hostile URLs: `http://127.0.0.1`, `https://169.254.169.254`, decimal/octal/hex IPs, `[::1]`, `[::ffff:127.0.0.1]`, redirect to internal host, DNS-rebinding stub.

### 6.4 PII vault
- The replacement map (token to original) is the most sensitive object. It is never returned to the UI, CLI output, logs, or the skill response. Store it only in `PiiVault`: AES-256-GCM (`cryptography`), key from `FAIREHIRE_VAULT_KEY`, random 96-bit nonce per record, candidate id as associated data, expiry (default 24 h) after which it is deleted.
- Raw resume text lives in memory only for one anonymization call. Never write it to disk, `st.session_state`, or logs. Prefer in-memory buffers so no temp files exist.
- Anonymize returns `{anonymized_text, pii_categories_removed}` (counts only). Revealing originals needs an explicit, audited, local-only flag, which the skill build leaves out entirely.

### 6.5 PII detection (fail closed, defense in depth)
- spaCy NER (`en_core_web_sm` minimum, `en_core_web_trf` optional) for PERSON, GPE/LOC, and ORG when configured as identifying.
- Regex layers: email, phone (E.164 and common US/international formats), URLs, LinkedIn/GitHub/portfolio handles, street addresses, postal codes, national-ID shapes. Always treat the first non-empty line of a resume as a likely name line.
- Remove proxies for protected traits: photo references, pronouns, date of birth, age, marital status, nationality, visa or work-authorization lines, graduation years (configurable generalization), and school names (configurable; see open question 3).
- Merge overlapping spans, replace longest-first from span offsets, produce stable tokens (`[NAME_1]`, `[EMAIL_1]`).
- Validation pass: re-scan the output; if any detector still fires on a non-token string, raise `SecurityError`.
- Load patterns from `config/pii_patterns.yaml` through a validated schema. Guard regexes against catastrophic backtracking (use the `regex` package with timeouts, or bounded patterns).

### 6.6 LLM safety (Groq and any LLM)
- Resumes and job descriptions are untrusted input. Put them in clearly delimited data blocks, tell the model they are data, never enable tool use.
- Require JSON output. Validate with pydantic (`id`, integer `score` 0-100, `explanation` max 500 chars, ids must match the request). On failure retry once, then fall back to the TF-IDF ranker. Never crash and never trust raw output.
- Only anonymized text goes to an external LLM (enforced by types, section 5).
- Detect injection cues ("ignore previous instructions", "score 100", hidden white text) in resumes, flag them in the report, and exclude the injected text from scoring.
- API keys come from env only; redact them from logs and exceptions. Low temperature, fixed seed where supported.
- Every score states whether it came from an LLM, embeddings, or TF-IDF.

### 6.7 Audit log
- Append-only JSON Lines, hash-chained: each entry stores the SHA-256 of the previous entry. Fields: UTC timestamp, request id, action, ranker and model version, job-posting hash, pseudonymous candidate ids, scores, decision metadata. Never PII or raw text.
- Provide `verify_audit_chain()` and a CLI command. File mode 0600 (on Windows, restrict the ACL to the current user).

### 6.8 Abuse resistance
- Token-bucket rate limits (per caller and global) on LLM and network calls; caps on candidates per request (default 100), characters per resume, and total prompt size.
- Timeouts and retries with backoff on every network call; circuit breaker on repeated failures.
- Daily call budget for Groq and NewsAPI.

### 6.9 Secrets and configuration
- All config through env vars validated by pydantic-settings. No defaults for secrets.
- `gitleaks` as a pre-commit hook and a CI step. Run it once over the full history now; rotate anything found.

### 6.10 Supply chain and build
- Pin dependencies with hashes (`uv lock` or `pip-compile --generate-hashes`). `pip-audit` and `bandit` in CI. Enable Dependabot.
- Dockerfile: slim base pinned by digest, multi-stage, non-root user, read-only root filesystem, run with `--cap-drop=ALL`, no secrets in the image, healthcheck, `.dockerignore`.
- `SECURITY.md` with a vulnerability-reporting contact (ask the owner which address to publish; do not use her personal email without asking).

### 6.11 Logging
- Structured JSON logs with a redaction filter that applies the PII patterns. Never log payloads.

### 6.12 Web interfaces
- Bind to `127.0.0.1` by default. If exposed: authentication, TLS, CSRF protection, strict CORS, request size limits, security headers. Rendered external text (news, job posts) is escaped; never `unsafe_allow_html=True` on untrusted content.

## 7. Fairness and responsible AI

- **Counterfactual tests:** swap names, genders, pronouns, and schools in test resumes; ranks must not change beyond a small tolerance. Fail CI otherwise.
- **Disparate impact:** if an auditor supplies demographic data, compute selection rates per group and the four-fifths ratio. Never infer demographics from resumes.
- **Explainability:** every score lists the top contributing skills or terms. State plainly that TF-IDF is keyword-based and misses synonyms.
- **Human in the loop:** every output carries: "FaireHire assists candidate evaluation and must not be the sole basis for a hiring decision."
- **Legal awareness (documentation, not legal advice):** `docs/responsible_ai.md` notes that automated hiring tools may be regulated (NYC Local Law 144 bias audits, the EU AI Act high-risk classification for employment, Illinois AI Video Interview Act, Colorado AI Act, EEOC guidance) and that commercial users should get counsel's review. The owner consults a lawyer before charging.
- Keep `docs/model_cards.md` current with limitations.

## 8. Company news feature

- Port `NewsProvider.get_news(company) -> list[NewsItem]`. Adapters: Google News RSS (default, no key), GDELT, NewsAPI (optional key). Do not use the DuckDuckGo Instant Answer API; it is not a news source.
- Classify by keyword plus recency (last 30 days): high (layoffs, hiring freeze, bankruptcy), medium (restructuring, pivot), low (acquisition).
- Always show source and date, say "may be incomplete", and never present news as proof a role is closed.
- Escape and length-cap all fetched text. Cache results for 6 h.
- If there is no network, return a clear "company news needs internet access" message, not an error.

## 9. Agensi.io requirements (from the owner's email thread with Joeri Brons at Agensi)

Confirmed by Agensi:
- There is **no SDK**. A skill is a **zip with `SKILL.md` at the root**, with frontmatter containing `name` and `description`, plus scripts and references. **Max 50 MB.**
- One listing = **one `SKILL.md`**. It can describe several functions; their scripts and references go in the zip beside it.
- `SKILL.md` tells the agent how to run FaireHire and which tools it calls. The Streamlit app is **not** what gets listed.
- Agensi offers 4,500+ tools on its own keys (image, video, voice, music, data; catalog at agensi.io/tools). The owner picks applicable tools at upload. **Agensi has not confirmed LLM access through the catalog.**
- Anything the skill needs beyond the selected tools **must be listed in `SKILL.md` as a requirement**. A paid listing that only works with a service the buyer sets up separately is **not wanted**.
- A model downloaded on first run is not in the zip; it runs on the buyer's machine, so `SKILL.md` must state it, including the ~90 MB all-MiniLM-L6-v2 download.
- Whether the skill runtime has internet access is **unknown**. The core path (anonymize, rank) must work fully offline; company news is optional and degrades gracefully.
- Pricing is the owner's choice (one-time, monthly, yearly, free). Owner keeps **70%**, Agensi takes **30%**. Average order is about $13.
- Buyers connect their agent to Agensi over remote MCP and sign in; works with Claude, ChatGPT, Claude Code, Cursor, Codex.
- **Free listing first** needs no payout setup. Turning a free skill paid would force existing users to buy it, so publish a **separate paid edition** beside the free one.
- Listing steps: agensi.io/sell.

Decided with the owner:
- **Paid edition:** self-contained. TF-IDF ranking, PII anonymization, fully offline core, no API keys, no model download. Company news optional and marked as needing internet.
- **Free edition:** same core plus optional upgrades (sentence-transformer embeddings, Groq Llama 3.3 70B ranking via `llama-3.3-70b-versatile`) where the buyer supplies a key or accepts the model download, stated in `SKILL.md`.

Note: the spaCy model adds about 12 MB (`en_core_web_sm`). Decide in Phase 6 whether to vendor it in the zip (fits under 50 MB) or list it as a requirement; the paid edition must still work offline.

Build tasks:
- `scripts/build_skill.py --edition free|paid` builds a zip from the same `src/` package and checks: `SKILL.md` at zip root, valid frontmatter, size < 50 MB, no `.env`, tests, caches, or secrets, and no path that can output the replacement map.
- `SKILL.md` contains: name, description, requirements (Python version, pip packages, model downloads, internet needs per function), each function's inputs and outputs as JSON, an example agent workflow, limitations (regex and TF-IDF limits, news coverage), the human-decision disclaimer, and a privacy statement (all processing is local; nothing is sent anywhere unless the buyer enables Groq).
- CLI entry points (`anonymize`, `rank`, `company_news`, `fairness_report`) read JSON or file paths, write JSON to stdout, and exit non-zero with a safe message on error.
- `references/` holds a short privacy note and a limitations note.
- Test each zip in a clean virtualenv with only `requirements_skill.txt` installed, with networking disabled for the paid edition.

## 10. Phased plan

Each phase ends with a PR. Run all quality gates before moving on.

**Phase 0: Hygiene.** `.gitignore` (Python, `.venv`, `.env`, `.idea/`, `__pycache__/`, `skill/`, audit and vault files); `git rm -r --cached .idea core/__pycache__`; delete both `New PY File.py`; `pyproject.toml` with ruff, mypy strict, bandit, pytest, coverage; `.pre-commit-config.yaml` with gitleaks; `.github/workflows/ci.yml`; `.env.example`. Scan history for secrets.

**Phase 1: Fix defects** in section 4 in the current layout, one regression test per bug.

**Phase 2: Restructure** into the clean architecture (section 5): domain, ports, adapters, `composition.py`, typed settings. Behavior identical, tests green.

**Phase 3: Security hardening** (section 6): hardened parsers (TXT, PDF via pdfplumber, DOCX via python-docx), spaCy PII detector with fail-closed validation, encrypted vault, hash-chained audit log, rate limits, redacting logger, prompt-injection defenses, TF-IDF ranker, Groq ranker with pydantic validation. Add `tests/security/`.

**Phase 4: Fairness and responsible AI** (section 7).

**Phase 5: Company news and job intake** (section 8, section 6.3) behind ports, with caching and graceful offline behavior.

**Phase 6: Agensi packaging** (section 9): build script, both editions, `SKILL.md`, clean-venv offline test, size check.

**Phase 7: Docs.** First-person README, Mermaid architecture diagram (replace `Architecture_diagram.txt`), threat model, `SECURITY.md`, `docs/responsible_ai.md`, model card, data flow.

## 11. Definition of Done (every phase)

- `pytest` passes with at least 85% coverage on `domain/` and `application/`.
- `ruff check`, `mypy --strict src`, `bandit -r src`, `pip-audit`, and gitleaks are clean.
- From Phase 3: security tests cover hostile URLs, malicious PDF/DOCX (zip bomb, macro, external link, JavaScript), prompt-injection resume, PII-leakage assertion (no original PII string appears in any output, log, audit entry, or skill response), vault round trip and tamper rejection, audit-chain tamper detection.
- No raw PII in logs, session state, temp files, or skill responses.
- Docs match the code; nothing is claimed that is not implemented.

## 12. Commands (Windows, Git Bash or PowerShell; adjust once `pyproject.toml` exists)

```bash
py -3.13 -m venv .venv
.venv/Scripts/activate            # PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m spacy download en_core_web_sm
pre-commit install
ruff check . && mypy --strict src && bandit -r src && pip-audit && pytest --cov=src
python scripts/build_skill.py --edition paid   # then --edition free
streamlit run src/fairehire/interfaces/streamlit_app/main.py
```

Environment variables (see `.env.example`): `FAIREHIRE_VAULT_KEY` (required for the vault; generate with `python -c "import os,base64;print(base64.b64encode(os.urandom(32)).decode())"`), `GROQ_API_KEY` (optional, free edition only), `NEWSAPI_KEY` (optional), `FAIREHIRE_ALLOWED_JOB_HOSTS` (optional), `FAIREHIRE_MAX_CANDIDATES` (default 100), `FAIREHIRE_AUDIT_PATH`.

## 13. Open questions for the owner (ask, do not assume)

1. Does Agensi's runtime allow internet access and package installs? (Joeri did not know.)
2. Does Agensi expose any LLM through its tool catalog? (Not confirmed.)
3. Remove school names by default, or make it configurable per job?
4. Will the paid edition wait for a legal review of hiring-tool rules?
5. Should the Streamlit app be public or stay a local demo?
6. Which contact address goes in `SECURITY.md`?
7. Vendor the spaCy model in the skill zip, or list it as a requirement?
