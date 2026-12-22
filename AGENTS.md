# ESPHome project working instructions

- Start every device task by reading [the device register](devices/README.md) and the current entrypoint plus its referenced packages. Verify proposed changes against implemented features; do not suggest already-present features as new work.
- Maintain the device register in the same commit as functional changes: keep existing capabilities, stable backlog IDs, status, prerequisites, testing evidence, limitations and completed-item history current. Record new proposals as proposed, not approved. Add new device entrypoints to the index and document shared-package work once for all consumers.
- Use the user's modular YAML architecture and [development workflow](development/README.md). Validate and compile affected devices and review repository-wide CI results. ESPHome Docker is pinned to 2026.12.2 unless the user requests an upgrade.
- The user prefers direct commits to main. Never commit real secrets; use dummy CI secrets. Do not deploy firmware or enable automatic OTA.
- Clearly distinguish repository implementation / CI validation from physical deployment and hardware verification. Record any failed tests and unresolved dependencies.
