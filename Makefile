
PYTHON := python

.PHONY: ingest validate dashboard test

# Optional monthly CSV path. Python default is used when empty.
SOURCE_FILE ?=

# Load the configured VUVL monthly CSV
ingest:
	$(PYTHON) pipeline/load_monthly.py $(if $(SOURCE_FILE),--source "$(SOURCE_FILE)",)

# Prepare and validate the cleaned dataset
validate:
	$(PYTHON) pipeline/prepare_data.py
	$(PYTHON) pipeline/validate_data.py

# Start the Streamlit dashboard
dashboard:
	$(PYTHON) -m streamlit run app.py

# Run automated tests
test:
	$(PYTHON) -m pytest -v
