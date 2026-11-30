.PHONY: help check test bench web

help:
	@echo "make check   run everything CI runs"
	@echo "make test    run the tests"
	@echo "make bench   check that every planted error is still caught"
	@echo "make web     open the page for your browser"

check: test bench

test:
	python3 -m unittest discover -s tests

bench:
	python3 scripts/bench.py --gate

web:
	python3 scripts/ownwords web
