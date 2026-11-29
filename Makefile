# Usage: make test ex=02   |   make test-live ex=02   |   make app
EX_DIR = $(wildcard exercises/ex$(ex)_*)

.PHONY: setup seed check test test-live test-all app format format-check

setup:            ## install dependencies and create the database
	uv sync
	uv run python scripts/seed_db.py

seed:             ## recreate data/voltline.db from scratch
	uv run python scripts/seed_db.py

check:            ## verify your .env, API key and Langfuse connection
	uv run python scripts/check_setup.py

test:             ## free, offline tests for one exercise (no API calls)
	@test -n "$(EX_DIR)" || (echo "usage: make test ex=01" && exit 1)
	uv run pytest $(EX_DIR) -m "not live"

test-live:        ## all tests for one exercise, including live API tests
	@test -n "$(EX_DIR)" || (echo "usage: make test-live ex=01" && exit 1)
	uv run pytest $(EX_DIR)

test-all:         ## offline tests for every exercise
	uv run pytest exercises -m "not live"

app:              ## start the Streamlit playground
	uv run streamlit run app/streamlit_app.py

format:           ## auto-format all Python code with black
	uv run black .

format-check:     ## check formatting without changing files
	uv run black --check .
