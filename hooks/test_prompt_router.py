from prompt_router import route

assert "enneade:status" in route("status")
assert "enneade:status" in route("  Status \n")
assert "enneade:sentry" in route("sentry")
assert "enneade:sentry" in route("Statut  Sentry")
assert route("status de la PR ?") == ""
assert route("ping") == ""
print("ok")
