# Phase 0: Project setup

**Goal:** a clean project that loads the API key safely and can reach OpenAI.

## 1. Create the project

```powershell
conda deactivate
uv init --package member-assistant --python 3.12
cd member-assistant
code .
```

`(base)` in the prompt is Conda's environment. uv creates a separate `.venv` for each project, so deactivating Conda avoids confusion.

| File | Purpose |
|---|---|
| `pyproject.toml` | Project details and the dependencies you ask for |
| `.python-version` | Python version for this project |
| `src/member_assistant/` | Application code |
| `.gitignore` | Files Git must not track |

`--package` makes the code installable, so imports work the same in the app, tests and Docker.

## 2. Add dependencies

```powershell
uv add openai-agents pydantic-settings
uv add --dev pytest ruff
```

- `pyproject.toml` says what you want.
- `uv.lock` records the exact versions installed.
- `.venv` holds the installed packages.
- `--dev` marks tools that production does not need. pytest runs tests; Ruff checks and formats code.

## 3. Protect the API key

First, add this line to `.gitignore`:

```
.env
```

Then create `.env` beside `pyproject.toml`, using your real key:

```
OPENAI_API_KEY=your-key-here
```

Never commit the key, paste it into a chat, or write it in this file.

## 4. Load settings

`src/member_assistant/config.py`:

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: SecretStr


settings = Settings()
```

- Pydantic matches `openai_api_key` to `OPENAI_API_KEY`.
- If the key is missing, the app fails immediately with a clear error.
- `SecretStr` hides the value if you accidentally print it.

## 5. Test the connection

`src/member_assistant/check_setup.py` (complete the TODOs):

```python
from openai import OpenAI

from member_assistant.config import settings


def main() -> None:
    # TODO 1: print settings.openai_api_key and see what appears

    client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
    models = client.models.list()

    # TODO 2: print how many models are in models.data


if __name__ == "__main__":
    main()
```

Run it from the `member-assistant` folder:

```powershell
uv run python -m member_assistant.check_setup
```

Listing models uses no tokens. It proves the key works, but not that the account has credit.

## 6. Commit

```powershell
git add .
git status
```

**Stop if `.env` appears in the list.** Otherwise:

```powershell
git commit -m "Set up project"
```

## Checklist

- [ ] `.env` contains the real key and is ignored by Git
- [ ] `check_setup` prints a hidden key and the number of models
- [ ] First commit made

## My results

### `check_setup` output

```
(paste here)
```

### `git status` output

```
(paste here)
```

### Why do we commit `uv.lock` but not `.venv`?

(your answer)
