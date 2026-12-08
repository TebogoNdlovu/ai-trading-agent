# Contributing

Thanks for considering a contribution to AI Trading Agent.

## Before opening a pull request

1. Open an issue describing the bug, limitation, or proposed improvement.
2. Keep changes focused and include tests for changed behavior where practical.
3. Run the test suite locally with `pytest -q`.
4. Update the README when behavior, configuration, or setup instructions change.

## Data and signal quality

- Do not present Yahoo Finance proxy symbols as broker-equivalent CFD prices.
- Do not claim a strategy is profitable without reproducible, out-of-sample evidence that includes realistic costs and slippage.
- Keep model outputs clearly labelled as experimental research signals.
- Do not add broker execution, credential handling, or live trading without a separate design review and explicit safety controls.

## Security

Never include API keys, Telegram tokens, database credentials, account identifiers, or private trading data in issues, pull requests, logs, screenshots, or commits. Report suspected vulnerabilities privately to the repository maintainer rather than publishing exploit details.
