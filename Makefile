PYTHON ?= python3
PY := .venv/bin/python
PORT ?= 8000

.PHONY: setup pipeline dashboard
setup:
	$(PYTHON) -m venv $(VENV_FLAGS) .venv
	$(PY) -m pip install -r requirements.txt

pipeline:
	$(PY) load_data.py
	$(PY) analysis.py

dashboard:
	$(PY) analysis.py
	$(PY) -m http.server $(PORT) --bind 0.0.0.0 --directory results
