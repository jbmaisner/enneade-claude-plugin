"""UserPromptSubmit: a bare « status » or « sentry » message loads the matching skill; anything else adds nothing."""
import json
import sys

ROUTES = {
    "status": "enneade:status",
    "sentry": "enneade:sentry",
    "status sentry": "enneade:sentry",
    "statut sentry": "enneade:sentry",
}


def route(prompt):
    skill = ROUTES.get(" ".join(prompt.lower().split()))
    return f"Utilise le skill {skill} et suis son gabarit exactement." if skill else ""


if __name__ == "__main__":
    try:
        print(route(json.load(sys.stdin).get("prompt", "")), end="")
    except Exception:
        pass  # a broken hook must never block the prompt
