# Works with Compose v2 ("docker compose") or the older standalone "docker-compose".
# Needs python3 on the host (also used by `make test`); does not need curl.
COMPOSE := $(shell if docker compose version >/dev/null 2>&1; then echo "docker compose"; \
            elif command -v docker-compose >/dev/null 2>&1; then echo "docker-compose"; fi)
GET := python3 scripts/get.py

.PHONY: up down test health crash logs ps check-compose

check-compose:
	@test -n "$(COMPOSE)" || { echo "Docker Compose not found. Install the compose plugin (e.g. 'sudo apt install docker-compose-v2' or 'docker-compose-plugin') or docker-compose."; exit 1; }

up: check-compose   ## build, start detached, wait until /healthz answers
	$(COMPOSE) up -d --build
	@for i in $$(seq 1 30); do \
	  $(GET) /healthz >/dev/null 2>&1 && { echo "healthy"; exit 0; }; \
	  sleep 1; \
	done; \
	echo "NOT healthy after 30s. Last probe:"; $(GET) /healthz; \
	echo "--- container status:"; $(COMPOSE) ps; \
	echo "--- last logs:"; $(COMPOSE) logs --tail=20 web; exit 1

down: check-compose
	$(COMPOSE) down

test:    ## unit tests, no Docker needed
	python3 -m unittest discover -s tests -v

health:
	$(GET) /healthz

crash: check-compose   ## kill the process, watch Docker bring it back
	-$(GET) /crash
	sleep 4; $(COMPOSE) ps; $(GET) /healthz

ps: check-compose
	$(COMPOSE) ps

logs: check-compose
	$(COMPOSE) logs -f web
