# Project context

The service commits openapi.yaml, generated from its application routes by scripts/export_openapi.py. The Mintlify site in docs-mintlify/ has hand-written endpoint pages that frequently drift. It needs an overview page and native endpoint navigation without a custom endpoint-page generator. CI runs .github/workflows/ci.yml.
