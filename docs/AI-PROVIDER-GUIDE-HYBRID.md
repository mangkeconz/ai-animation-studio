# AI Provider Guide — Hybrid

**Status:** Deferred. No AI provider is selected or integrated in the application foundation.

AI integrations are optional adapters. The core project must remain usable without any provider configured.

## Adapter capabilities
- Text: story ideas, scripts, shot descriptions.
- Image: concept art, expression/pose references, backgrounds.
- Audio: voice and sound generation.
- Video: optional generated footage or motion references.

## Provider interface concept
Each adapter should expose capability metadata, a validated request shape, a result shape, and an error shape. Do not let provider-specific payloads leak into the scene or character domain models.

## Security requirements for a later phase

- API keys must never be embedded in React/Vite client bundles.
- Do not commit `.env` files or secrets; prefer OS-backed secret storage for user credentials.
- Keep credentials out of project JSON, browser-visible configuration, and logs.
- The backend must validate provider/model allowlists, prompt and file sizes, output types, timeouts, and cancellation.
- Log only operational metadata needed for diagnostics; redact secrets and avoid raw sensitive prompts by default.

## Provider selection
No provider is selected. Before implementation, compare cost, licensing, data handling/retention, output rights, API availability, and quality. Generated output remains a draft until user review. The previous general guide is retained as a pointer: [AI_PROVIDER_GUIDE.md](AI_PROVIDER_GUIDE.md).
