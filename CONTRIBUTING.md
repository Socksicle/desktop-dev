# Contributing to Socksicle

Thanks for helping improve Socksicle. For security issues, do not open a public issue; follow [SECURITY.md](SECURITY.md).

## Before you start

- Check existing [issues](https://github.com/Socksicle/desktop/issues) and pull requests to avoid duplicating work.
- For a substantial or behavior-changing proposal, open an issue first so maintainers can agree on scope.
- Keep changes focused and preserve behavior outside the change. Avoid unrelated refactors and new runtime dependencies unless maintainers have agreed on the need.

## Development setup

Socksicle requires Python 3.10 or newer. On Linux, install the Qt runtime libraries required by PySide6; the Ubuntu test workflow installs these packages:

```bash
sudo apt-get update
sudo apt-get install -y libegl1 libgl1 libxkbcommon0 libdbus-1-3 \
  libxcb-cursor0 libxcb-icccm4 libxcb-keysyms1 libxcb-shape0 \
  libxcb-xfixes0 libxcb-xinerama0 libxcb-xkb1 libx11-xcb1
```

Create an environment and install the project with its test dependencies:

```bash
git clone https://github.com/Socksicle/desktop.git
cd desktop
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

## Tests

Run the full suite before submitting a behavior change:

```bash
python -m pytest tests/ -q
```

The test suite configures Qt to run offscreen. Tests should be deterministic and must not make real network requests, modify host firewall or routing state, prompt for administrator credentials, bind real ports, or launch real proxy-core processes. Mock those boundaries and assert observable behavior.

If a focused change has a relevant test module, run it first while iterating, then run the full suite when practical. Include the commands you ran and any limitations in the pull request description.

## Pull requests

1. Create a branch from the current default branch and keep the patch focused.
2. Add or update tests for changed behavior, including relevant failure cases.
3. Update user-facing documentation when commands, requirements, or behavior change.
4. Run the relevant tests and review the final diff for generated files, secrets, and unrelated edits.
5. Open a pull request with a concise summary, motivation, verification results, and any platform-specific limitations. Link related issues when applicable.

Please do not include real subscription URLs, credentials, private keys, tokens, or personal data in code, test fixtures, logs, or screenshots.
