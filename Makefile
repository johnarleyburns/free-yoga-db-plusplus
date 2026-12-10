.PHONY: build validate

build:
	python3 tools/build_authored_content.py
	python3 tools/build_routines.py
	python3 tools/build_database.py

validate:
	python3 tools/validate_authored_content.py
	python3 tools/validate_database.py
	python3 tools/validate_schema.py
