# Contributing

Use original or explicitly licensed fixtures. Keep model work outside the playback process. Run the locked Rust, JavaScript and Python checks in docs/testing.md. Include expected and observed output, platform version, access basis, no-op comparison, rollback and failure tests. Keep critical unverified paths disabled and update STATUS.md, the checklist and compatibility evidence.

Original contributions are MIT. Record the licences of dependencies, data and weights separately. Do not commit local environments, personal captions, access tokens, benchmark downloads or user projects. Preserve CRLF golden bytes via .gitattributes. Feature branches should not publish packages or enable provider sites.

Use semantic versioning for software and a separate integer major version for timing projects. An incompatible project requires an explicit migration, a backup of original bytes and a new golden case.
