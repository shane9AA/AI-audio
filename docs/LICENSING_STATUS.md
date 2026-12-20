# Licensing & Provenance Status

## Current Status: Pending Muse Research

At the time this repository was initialized (`2026-12-21`):
- `z:\AI-audio` was empty.
- `https://github.com/shane9AA/AI-audio.git` had no branches, tags, or files.
- **`AGENTS.md` and Muse's licensing research files were not present.**

## Pipeline Enforcement

Until Muse's licensing research is added and reviewed:
1. No dataset or source recording is assumed to have commercial rights.
2. Every ingested file defaults to:
   - `license: "unknown"`
   - `commercial_rights_verified: false`
   - `consent_verified: false`
   - `redistribution_allowed: false`
3. In `pipeline/reporting.py`, unverified files are flagged `needs_review` by default (or `rejected` when `ingestion.require_verified_license_for_accept: true` is set in `config/default.yaml`).
4. Before processing any real corpus for commercial training or distribution:
   - Review Muse's licensing research files.
   - Populate `metadata/provenance.json` using `metadata/provenance.template.json`.
   - Record reviewer name, review date, source URL, license URL, and PII/consent status.
