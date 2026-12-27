# Contract: First Data Source Boundary (Mock Datasource via data-producer)

**Feature**: [../spec.md](../spec.md) | **Plan**: [../plan.md](../plan.md) | **Date**: 2026-12-27

This contract fixes how this repository documents its first data source: by reference, not duplication (FR-013), and without any availability dependency during setup verification (spec edge case). It defines no product code; real ingestion is explicitly out of scope (FR-014).

## Source Identity

| Attribute | Value |
|---|---|
| Producing product | `datasardines/data-producer` (external sibling repository; never vendored, started, or required by this repository's checks) |
| What it is | deterministic simulation of one residential Solis S6-GR1P5K-S-class 5 kW inverter plant whose telemetry advances with the wall clock |
| Access surface | SolisCloud-compatible HTTP API served locally or via the demo Azure Function App |
| Informational snapshot | data-producer `main` at `7182452c32f1bb278b3e4a51d63473143a837bacce8804acf70680a51b40353c` at planning time; no release tags published there yet. The ingestor pins an exact producer ref only when integration work starts (future feature). |

## Reference Mechanism (offline-safe)

Documentation in this repository refers to the producer contract by canonical GitHub blob URLs and by repo-relative citation text — never by `../data-producer/…` relative links, which would break in a fresh clone and in the offline link check. Recorded reference targets (paths verified in data-producer on 2026-12-27):

| Reference | Target |
|---|---|
| Product overview + contract summary | `https://github.com/datasardines/data-producer/blob/main/README.md` |
| Authoritative contract detail | `https://github.com/datasardines/data-producer/blob/main/specs/002-solis-inverter-producer/contracts/contract-notes.md` |
| Supported field subset | `https://github.com/datasardines/data-producer/blob/main/specs/002-solis-inverter-producer/contracts/soliscloud-api.openapi.yaml` |
| Auth signing vector (known-good HMAC example) | `https://github.com/datasardines/data-producer/blob/main/specs/002-solis-inverter-producer/contracts/fixtures/auth-signing-vector.json` |

`lychee --offline` skips remote URLs, so the offline link gate passes without network access; the URLs remain valid for online readers. If data-producer ever publishes tags, references may be pinned to a tag URL in a reviewed change.

## Documented Boundary Summary (what README must state — FR-013)

- The mock datasource is **clock-advancing and deterministic**: telemetry, day series, and aggregates are pure functions of the versioned scenario plus the simulated instant; no storage, restart-safe, concurrency-safe.
- **Health path**: `GET /health`, anonymous, returns a health snapshot with no business data.
- **SolisCloud-compatible endpoints** (`POST` unless noted): `/v1/api/inverterList`, `/v1/api/inverterDetail`, `/v1/api/inverterDay`, `/v1/api/inverterMonth`, `/v1/api/inverterYear`, `/v1/api/inverterAll`, `/v1/api/userStationList`, `/v1/api/stationDetail`, `/v1/api/inverter/shelfTime`, `/v1/api/alarmList`.
- **Response envelope**: `{"success": true, "code": "0", "msg": "success", "data": ...}`; business failures use HTTP 200 with `success: false` and a non-`"0"` code; transport failures use 400/401/404/405/500 with the same envelope shape; stable synthetic failure codes (`0`, `40001`, `40101`, `40401`, `40501`, `40404`, `42901`, `50001`).
- **Pagination**: cursor-based (`minId` inclusive, ascending by business id); `pageSize` default 20, maximum 100.
- **Authentication layers**: (1) function key (`x-functions-key` header or `?code=` query parameter) enforced by the Functions host on a deployed app; (2) SolisCloud HMAC headers (`Content-Type: application/json;charset=UTF-8`, `Content-MD5`, GMT `Date` within ±15 minutes, `Authorization: API {apiId}:{sign}` with `sign = Base64(HmacSHA1(apiSecret, "POST\n" + Content-MD5 + "\n" + Content-Type + "\n" + Date + "\n" + path))`) accepted by default, verified only in strict mode.
- Synthetic-data rule carries over: all identities, serials, coordinates, and telemetry in the source are synthetic (CC0-1.0 scenario content), consistent with FR-015.

The README and `AGENTS.md` local region carry a short pointer paragraph with one or two of the URLs above; this contract holds the full summary. Duplication of the producer's contract detail into this repository is prohibited (ENF-01 spirit applied across products; FR-013 explicitly).

## Out-of-Scope Guards (FR-014, SC-008)

- No ingestion pipeline code, HTTP client, scheduler, queue, or storage engine is introduced by this feature.
- The mock datasource is not started, vendored, or probed by any gate or test; all setup verification passes with the datasource offline.
- Existing repository files and history remain intact (`080467a Initial commit` preserved; `README.md` rewritten but the repo's one-line product description kept in substance).
- Any future integration feature starts from this boundary, cites a pinned producer ref, and defines its own ingestion contract.
