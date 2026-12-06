# Security and Safety Baseline

This is the minimum design baseline for the future local Node.js backend. It is not evidence that these protections are implemented.

## Local API and browser boundary

- Bind the backend to `127.0.0.1` by default. Do not expose it to a LAN without explicit user approval and a security review.
- Accept requests only from the expected local application origin. Use restrictive CORS, validate `Host` and `Origin` for state-changing requests, and require a per-session capability/CSRF token for local API operations. Do not rely on loopback binding alone as authorization.
- Apply request-body, upload, response, and concurrency limits. Return explicit errors for rejected requests.
- Do not return secrets, absolute host paths, or unbounded process output to browser clients.

## Filesystem and project data

- Treat all browser-supplied paths and IDs as untrusted. Resolve and normalize paths and verify the resolved target remains inside the active project root; account for path traversal and filesystem links.
- Accept only project-relative asset paths in project manifests. Validate manifest data at runtime and reject unsupported schema versions.
- Do not automatically delete, replace, or overwrite user assets or approved versions.
- Use a per-job directory with a unique ID. Cleanup may remove only files created by that job.
- Back up project data before schema migrations or bulk changes; report missing assets rather than silently dropping references.

## Blender subprocess boundary

- Use `shell: false`, a fixed executable from explicit `BLENDER_PATH` configuration, and repository-owned scripts selected by allowlisted operation IDs.
- Never accept executable paths, Python source, command fragments, or script paths from the UI.
- Pass structured input through a bounded JSON file in a controlled job directory. Validate it before execution.
- Set a timeout, bound stdout/stderr capture, and report process failure explicitly. A job succeeds only if its exit code is zero and all declared outputs pass validation.
- Keep Blender optional at application startup. Verify the configured executable using `--version` before enabling Blender operations.

## Credentials and future providers

- No AI provider is part of the foundation. If added later, keep credentials out of React bundles, project JSON, source control, and logs; prefer OS-backed secret storage.
- Redact secrets and sensitive prompt data. Never log raw credentials.

## Required tests before enabling file/process operations

Test path traversal and link escapes, invalid operation IDs, invalid manifest versions, oversized input, origin/CSRF rejection, timeout, process failure, bounded logs, missing outputs, and preservation of pre-existing/approved assets.
