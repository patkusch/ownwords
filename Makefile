.PHONY: help check test bench trial web

help:
	@echo "make check   run everything CI runs"
	@echo "make test    run the tests"
	@echo "make bench   check that every planted error is still caught"
	@echo "make trial   check every saved trial rewrite again and count the results"
	@echo "make web     open the page for your browser"

check: test bench

test:
	python3 -m unittest discover -s tests

bench:
	python3 scripts/bench.py --gate

trial:
	python3 scripts/trial_check.py

web:
	python3 scripts/ownwords web
