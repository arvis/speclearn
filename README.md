# speclearn

A CLI tool that teaches developers to work with AI coding agents safely and deliberately.
It enforces research → planning → spec → phase-gated implementation. The spec is the mechanism. Learning is the product.

---

## Installation

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/your-org/speclearn.git
cd speclearn
uv sync
```

---

## Claude API setup

speclearn uses the Claude API to generate plans, specs, and phase files.

**1. Get an API key**

Create an account at [console.anthropic.com](https://console.anthropic.com) and generate an API key under API Keys.

**2. Set the environment variable**

```bash
export ANTHROPIC_API_KEY=your-key-here
```

To persist it, add that line to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.).

On Windows (PowerShell):

```powershell
$env:ANTHROPIC_API_KEY = "your-key-here"
```

**3. Never commit your key**

speclearn's `guard` command adds `.env` and `.env.local` to your project's `.gitignore` automatically.
Store your key in `.env.local` — never in a file that gets committed.

---

## Usage

```bash
# Run the guard wizard (generates .claude/settings.json)
uv run speclearn guard

# Generate a plan from your idea file
uv run speclearn plan

# Initialise spec files from a cleared plan
uv run speclearn init
```

---

## Development

```bash
# Run tests
uv run pytest

# Lint
uv run ruff check .

# Format
uv run ruff check --fix . && uv run ruff format .

# Type check
uv run pyright
```
