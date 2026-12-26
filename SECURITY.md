# Security Policy — ModCraft v2.0

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `main` (latest release) | :white_check_mark: |
| Older commits | :x: |

## Security Practices

- **Static-Only JAR Inspection:** `modcraft scan` parses metadata (`fabric.mod.json`, `mods.toml`, `neoforge.mods.toml`, `*.mixins.json`) without executing untrusted mod bytecode.
- **Cryptographic Dependency Verification:** `modcraft resolve` enforces SHA-512 verification against Modrinth v2 metadata.
- **Zero Committed Keys:** Optional LLM keys (`GEMINI_API_KEY`) must stay in local gitignored `.env` files.

## Reporting a Vulnerability

Please **do not** open a public GitHub Issue for security vulnerabilities or leaked credentials.

Instead, report responsibly via email to **seyedjalili.ai@gmail.com** with:
1. Repository name (`arshiaseyedjalili/ModCraft`) and affected file/version.
2. Clear reproduction steps or proof-of-concept.
3. Suggested mitigation (if available).

We acknowledge reports within **48 hours** and coordinate a verified patch before public disclosure.
