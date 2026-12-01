.PHONY: test audit summary

test:
	PYTHONPATH=. pytest -q

audit:
	python3 tools/exam_cli.py audit

summary:
	python3 tools/exam_cli.py summary
