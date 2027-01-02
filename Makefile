PY ?= python

all:
	$(PY) build.py

check:
	$(PY) check.py

measure:
	$(PY) build.py --measure

.PHONY: all check measure
