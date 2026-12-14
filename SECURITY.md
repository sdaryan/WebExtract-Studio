# Security policy

The 1.0.0 candidate is under review. No supported public binary has been certified. Maintainers: enable GitHub private vulnerability reporting and push protection before making the repository public.

Use **Security → Advisories → Report a vulnerability** on the verified upstream repository. If unavailable, ask the maintainer for a private channel without posting details. Do not open public issues or PRs with sensitive reports. Include affected version, platform, impact and a minimal synthetic reproduction. Do not transmit credentials, private URLs, customer data or raw logs. Revoke exposed tokens immediately. Coordinate disclosure after a fix and regression test.

Only trusted project files and plugins should be used. Domain checks are not a sandbox. Backups, temporary files and exports are not encrypted. Keep credentials in a session or secret manager. Model output is untrusted and must never be executed. Review the [release gates](RELEASE.md) before enabling tag builds.
