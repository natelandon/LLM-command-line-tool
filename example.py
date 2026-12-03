from datetime import datetime,timezone
import json
import sys
import openai
import anthropic
import argparse

PROMPT = "write a one-sentence bedtime story about a unicorn."

ts = datetime.now(timezone.utc).isoformat()

def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)

def ask_openai(model, prompt):
        client = openai.OpenAI(timeout=60, max_retries=3)  
        response = client.responses.create(
        model="gpt-6.2-astra",
        input=prompt,
        )   
        problem = None 
        if response.status != "completed":
            problem = f"Response {response.status}: {response.error or response.incomplete_details}"
        return response, response.output_text, problem
        

def ask_anthropic(model, prompt):
        client = anthropic.Anthropic(timeout=60, max_retries=3)
        response = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        )

        text = "".join(block.text for block in response.content if block.type == "text")
        problem = None
        if response.stop_reason != "end_turn":
            problem = f"Response {response.stop_reason}"
        return response, text, problem
PROVIDERS = {
          "openai": (openai, ask_openai, "gpt-6.2-astra", "OPENAI_API_KEY"),
          "anthropic": (anthropic, ask_anthropic, "claude-opus-5-5", "ANTHROPIC_API_KEY"),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=list(PROVIDERS), default="openai")
    parser.add_argument("--model", help="override the default model")
    args = parser.parse_args()

    sdk, ask, default_model, key_name = PROVIDERS[args.provider]

    try:
        response, text, problem = ask(args.model or default_model, PROMPT)
    except sdk.AuthenticationError:
        fail(f"API key was rejected. Check {key_name}.")
    except sdk.RateLimitError as e:
        if getattr(e, "code", None) == "insufficient_quota":  # OpenAI only
            fail("Insufficient quota. Check your billing and usage limits.")
        fail("Rate limit exceeded. Please try again later.")
    except sdk.APITimeoutError:  # must come before APIConnectionError
        fail("The request timed out.")
    except sdk.APIConnectionError:
        fail(f"Could not reach {args.provider}. Check your network.")
    except sdk.APIStatusError as e:
        fail(f"API returned {e.status_code}: {e.message} (request {e.request_id})")
    except (openai.OpenAIError, anthropic.AnthropicError) as e:  # includes a missing OpenAI key
        fail(str(e))
    except TypeError as e:  # a missing Anthropic key
        if "authentication method" not in str(e):
            raise
        fail(f"No credentials found. Set {key_name}.")

    record = response.model_dump(mode="json")
    record["provider"] = args.provider
    record["logged_at"] = datetime.now(timezone.utc).isoformat()
    try:
        with open("data.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except OSError as e:
        fail(f"Could not write data.jsonl: {e}")

    if problem:
        fail(problem)
    print(text)
if __name__ == "__main__":
    main()