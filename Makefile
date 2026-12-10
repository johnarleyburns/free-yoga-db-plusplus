.PHONY: build validate test

build:
	python3 tools/build_authored_content.py
	python3 tools/build_routines.py
	python3 tools/build_database.py

validate:
	python3 tools/validate_authored_content.py
	python3 tools/validate_database.py
	python3 tools/validate_schema.py

test:
	PYTHONPATH=packages/python python3 -m unittest discover -s packages/python/tests -v
	cd packages/typescript && node --test
	cd packages/kotlin/fydbpp && ./gradlew test --console=plain
