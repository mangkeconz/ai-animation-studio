# Data Contracts — Legacy Entry Point

This underscore-named document is retained so existing references do not break. Its earlier draft is superseded; it is not a second schema.

Use the single canonical versioned-JSON contract in [DATA-CONTRACTS.md](DATA-CONTRACTS.md). The approved initial persistence model stores one `project.json` manifest with entity metadata and keeps binary assets in project-relative files. Its `schemaVersion` is an integer; database, provider credentials, and rendering-specific contracts are out of scope for the foundation.

Do not implement types or migrations from this legacy file.
