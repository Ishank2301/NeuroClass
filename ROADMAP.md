# NeuroClass engineering roadmap

[Application and setup](README.md)

## Current scope

The public FastAPI explorer serves four aggregate validation counts from SQLite. Its current denominator is 502. The React lab and the simulated Node server are separate prototypes. Image inference stays outside the hosted release.

The phases below are planned. Each exit check must pass before the next phase. Performance thresholds are proposed release criteria.

## Phase 1 · Immediate hardening and technical debt

**Protect the aggregate export**

- [x] Extend `explorer/build.py` to detect duplicate source keys before aggregation and reject empty or reordered columns. Keep the one-label rule and minimum of ten rows per class. Print a line number without exposing the identifier on failure.
- [x] Exercise `explorer/main.py` through HTTP. Check an empty result, unsupported ordering and a missing catalog. Explain that filtering preserves the full denominator. Show a retry instead of a blank chart on a 503.

**Exit check** — Extend `explorer/test_explorer.py` so a bad export leaves the previous catalog untouched. The current fixture yields four totals summing to 502, and no release file contains a source identifier.

**Phase 1 verification** — Validated source keys and aggregate exports. Added error handling for missing catalogs and unsupported ordering. Export checks, tests, mobile Chrome and aggregate API checks.

## Phase 2 · Production infrastructure and CI/CD

**Separate research builds from the explorer**

- [x] Keep the root `Dockerfile` and `docker-compose.yml` for the synthetic lab. Add a multi-stage Python 3.12 Dockerfile for the explorer. Mount the authorized CSV only for the build step and copy only the service, web assets, runtime dependencies and aggregate database into the final image.
- [x] Add an explorer service to Docker Compose and a GitHub Actions job for Ruff, `python explorer/build.py`, `python explorer/test_explorer.py` and HTTP smoke tests. Reject images, notebooks, source CSVs or trained artifacts in the runtime package.

**Exit check** — Before Vercel promotion check the Pages origin, `/api/health` and `/api/labels`. Confirm that prediction and raw file requests remain unavailable. Roll back the API and SQLite snapshot together if any privacy or count check fails.

**Phase 2 delivery** — See [container release](README.md#container-release) for reproducible checks, deployment gates and rollback.

## Phase 3 · Observability and benchmarking

**Detect drift in published counts**

- [ ] Log structured route, status, build ID and elapsed time. Monitor p95 latency, 503 frequency and build rejection counts. Exclude raw filter values and source rows.
- [ ] Record aggregate split size, class proportions and an export version. Compare with the last approved release. Require review on a changed denominator or a shift above five percentage points for any label.

**Exit check** — Run every supported sort and exact-label filter in CI. Assert identical counts across sort orders and percentages that sum to 100 within rounding tolerance on the complete split.

## Phase 4 · Advanced feature expansion

**Compare approved validation snapshots**

- [ ] Once versioning exists, allow a reviewer to select two approved releases. Show the denominator of each, differences in percentage points and an accessible table with source-version notes.
- [ ] Require a disclosure review before allowing combinations of snapshots. Suppress comparisons that could expose a small group through subtraction. Keep classification and upload routes disabled.

**Exit check** — Reject incompatible label sets and low-support differences. Verify the comparison on two public aggregate fixtures at mobile width with keyboard navigation and without any individual-level response.
