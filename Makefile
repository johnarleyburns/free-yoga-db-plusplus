.PHONY: build validate test parity release-candidate

SWIFT ?= $(shell command -v swift 2>/dev/null || { test -x "$$HOME/.local/share/swiftly/bin/swift" && echo "$$HOME/.local/share/swiftly/bin/swift"; })

build:
	python3 tools/build_authored_content.py
	python3 tools/build_routines.py
	python3 tools/build_database.py
	cp generated/free-yoga-db-plusplus.preview.json packages/swift/FreeYogaDBPlusPlus/Sources/FreeYogaDBPlusPlusData/Resources/free-yoga-db-plusplus.preview.json

validate:
	python3 tools/validate_authored_content.py
	python3 tools/validate_database.py
	python3 tools/validate_translations.py
	python3 tools/audit_media.py
	python3 tools/validate_schema.py

parity:
	python3 tools/build_fixtures.py

release-candidate: build validate
	python3 tools/build_release.py --allow-preview --force

test:
	PYTHONPATH=packages/python python3 -m unittest discover -s packages/python/tests -v
	cd packages/typescript && node --test
	cd packages/kotlin/fydbpp && ./gradlew test --console=plain
	@if command -v Rscript >/dev/null 2>&1; then \
		cd packages/r/fydbpp && Rscript -e 'testthat::test_local()'; \
	else \
		echo "Rscript not installed; skipping R tests"; \
	fi
	@if [ -n "$(SWIFT)" ]; then \
		"$(SWIFT)" test; \
	else \
		echo "swift not installed; skipping Swift tests"; \
	fi
