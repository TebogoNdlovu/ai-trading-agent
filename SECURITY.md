# Security Policy

This project is an experimental research tool and is not designed to hold broker credentials or execute trades.

## Reporting a vulnerability

Please do not publish secrets, tokens, account data, or exploitable details in a public issue. Contact the repository maintainer privately through the contact method listed on the maintainer's GitHub profile.

## Secret-handling guidance

- Keep the local `.env` file out of version control.
- Rotate any API key or token that has been exposed.
- Use least-privilege credentials for any optional integrations.
