PY ?= python3

.PHONY: install dev-install run test typecheck

install: .venv
	. .venv/bin/activate; pip install -r requirements.txt

dev-install: .venv
	. .venv/bin/activate; pip install -r requirements.txt -r requirements-dev.txt

run:
	. .venv/bin/activate; streamlit run app.py

test:
	. .venv/bin/activate; pytest -q

typecheck:
	. .venv/bin/activate; mypy app.py

.venv:
	$(PY) -m venv .venv

