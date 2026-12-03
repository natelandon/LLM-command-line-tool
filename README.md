# LLM Command-Line Tool

A command-line tool for working with large language models (LLMs), written in Python. I'm building it as a learning project to bring my Python skills up to date.

This project is in early development. For now, `example.py` sends one fixed prompt to OpenAI or Anthropic, prints the reply and saves the full response.

## Setup

You need Git and Python. The project is developed with Python 3.14.

```sh
git clone git@github.com:natelandon/LLM-command-line-tool.git
cd LLM-command-line-tool
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The activation command is for macOS and Linux.

### API keys

You need a key for each provider you use. Create a `.env` file in the project folder:

```sh
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
```

`.env` is listed in `.gitignore`, so your keys are not committed.

The script does not read `.env` itself. In VS Code, the setting in `.vscode/settings.json` loads it into each new terminal; if you edit `.env`, open a new terminal. In any other terminal, load it first:

```sh
set -a; source .env; set +a
```

## Usage

```sh
python example.py                        # OpenAI, default model
python example.py --provider anthropic   # Anthropic, default model
python example.py --provider anthropic --model claude-sonnet-5-5
python example.py --help
```

| Flag | Values | Default |
|---|---|---|
| `--provider` | `openai` or `anthropic` | `openai` |
| `--model` | Any model name the provider offers | `gpt-6.2-astra` (OpenAI), `claude-opus-5-5` (Anthropic) |

The default models are set in `PROVIDERS` in `example.py`.

## Saved responses

Each run adds one line to `data.jsonl` in the folder you run the script from. The line holds the provider's full response as JSON, plus two added fields: `provider` and `logged_at` (a UTC timestamp). The file is not committed.

## Errors

The script prints a one-line message to stderr and exits with status 1 when:

- the API key is missing or rejected
- the provider is rate-limiting you or your quota is used up
- the request times out or the provider can't be reached
- the API returns any other error, such as `404` for a misspelled model name
- the response is incomplete or the model declined to answer (the response is still saved)

Each SDK retries connection errors, timeouts, rate limits and server errors 3 times before the script reports them. On Anthropic, a request the model declines is retried once on a fallback model.
