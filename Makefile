.PHONY: mypy-check lint format format-check install

install:
	@#@ Install env variables
	cp .env.example .env

.PHONY: prereq
prereq:
	test -f .env || echo >> .env
	docker network create deps-network || true

mypy-check:
	@#@ Run typechecking using mypy
	docker compose run --rm core mypy deps_core --ignore-missing-imports

lint:
	@#@ Run linter
	docker compose run --rm core flake8 deps_core

format:
	@#@ Run formatting using black and isort
	docker compose run --rm core sh -c "black deps_core && isort deps_core"

format-check:
	@#@ Run formatting using black and isort
	docker compose run --rm core sh -c "black deps_core --check && isort deps_core --check"

tests:
	docker compose run --rm core pytest tests/unit

tests-integration:
	@#@ Skip integration tests

shell:
	@#@ Open poetry shell
	docker compose run --rm core bash

ci: | prereq format-check lint mypy-check tests
	@#@ Run CI checks
	@echo "Done"

clean:
	@#@ Clean junk files
	find . -name \*.pyc -delete
	find . -name __pycache__ -exec rm -rf {} \;
	rm -rf *.egg-info
