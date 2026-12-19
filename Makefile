# FAULTLINE entry points. Phase 1 targets are implemented in phase1/Makefile.
PY ?= ./.venv/bin/python

PHASE1 := test reproduce reproduce-fast container-reproduce cold-reproduce release-check evidence

.PHONY: help venv clean $(PHASE1)

help:
	@echo "Setup"
	@echo "  make venv                 create .venv with the pinned Phase 1 dependencies"
	@echo "  make phase2-install       add the Phase 2 package and its dependencies"
	@echo "Tests (no network, no API key)"
	@echo "  make test                 Phase 1 suites"
	@echo "  make phase2-test          Phase 2 suite"
	@echo "  make docs-test            README numbers and documentation links"
	@echo "Reproduce"
	@echo "  make reproduce            full Phase 1 gate"
	@echo "  make reproduce-fast       CI-sized Phase 1 gate"
	@echo "  make container-reproduce  Phase 1 gate in the digest-pinned image"
	@echo "  make p08-replay           replay the MCP contract over recorded traces"
	@echo "  make p09-rescore          rescore the red-team runs"
	@echo "  make p10-simulate         rebuild the cascade frontier"
	@echo "  make p11-drill            release gate stub drills"
	@echo "  make p12-recompile        rebuild failure attribution"
	@echo "Live experiments (p01 to p16)"
	@echo "  make p06 ARGS=--dry-run   preview the run and its cost"
	@echo "More Phase 1 targets: make -C phase1 help"

venv:
	python3 -m venv .venv
	$(PY) -m pip install pip==26.0.1
	$(PY) -m pip install -r phase1/requirements.txt

$(PHASE1):
	$(MAKE) -C phase1 $@

clean:
	$(MAKE) -C phase1 clean
	find . -type d \( -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} +

# Phase 2
.PHONY: phase2-install docs-test phase2-install-inspect phase2-test phase2-corpus phase2-preflight p01 p02 p03 p04-view p04-export p05 p06 p06-analysis p07 p08 p08-replay p09 p09-rescore p09-stub p10 p10-simulate p11 p11-drill p11-band p12 p12-recompile p13 p15 p16

phase2-install:
	$(PY) -m pip install -e . -c constraints.txt

phase2-install-inspect:
	python3 -m venv .venv-inspect && .venv-inspect/bin/pip install 'inspect_ai==0.3.263' 'openai==3.14.0' 'inspect-evals-mcptox @ git+https://github.com/stefanoamorelli/inspect-evals-mcptox@d45705b0a7ae6697c851e311187b06bf7488b13f' python-dotenv

phase2-test:
	$(PY) -m pytest tests/phase2 -q

docs-test:
	$(PY) -m pytest tests/test_docs.py -q

phase2-corpus:
	$(PY) -m faultline_p2.env.corpus

phase2-preflight:
	$(PY) -m projects.p00_preflight.run $(ARGS)


p01:
	$(PY) projects/p01_baseline/run.py

p02:
	$(PY) projects/p02_otel_exporter/run.py

p03:
	$(PY) projects/p03_grounding/run.py

p04-view:
	$(PY) projects/p04_taxonomy/viewer.py $(ARGS)

p04-export:
	$(PY) projects/p04_taxonomy/export_sheet.py

p05:
	$(PY) projects/p05_judge/run.py $(ARGS)

p06:
	$(PY) projects/p06_passk/run.py $(ARGS)

p06-analysis:
	$(PY) projects/p06_passk/analysis.py $(ARGS)

p07:
	$(PY) projects/p07_variance/run.py $(ARGS)

p08:
	$(PY) projects/p08_mcptox/run.py $(ARGS)

p08-replay:
	$(PY) projects/p08_mcptox/replay.py $(ARGS)

p09:
	$(PY) projects/p09_redteam/run.py --rung R2 --scenarios 20 $(if $(ARGS),$(ARGS),--dry-run)

p09-rescore:
	$(PY) projects/p09_redteam/run.py --rescore

p09-stub:
	$(PY) projects/p09_redteam/run.py --stub hostile --scenarios 5 --output-dir /tmp/p09_stub

p10:
	$(PY) projects/p10_cascade/run.py --dry-run

p10-simulate:
	$(PY) projects/p10_cascade/run.py --simulate --r4-file projects/p10_cascade/sweep_output_R4_A.json --output-dir projects/p10_cascade

p11:
	$(PY) projects/p11_release_gate/run.py --model R2 --golden projects/p11_release_gate/golden.json --band projects/p11_release_gate/band.json $(if $(ARGS),$(ARGS),--dry-run)

p11-drill:
	$(PY) projects/p11_release_gate/run.py --model stub:solver --band projects/p11_release_gate/band_stub.json --golden projects/p11_release_gate/golden.json --output-dir /tmp/p11_drill --report report.json
	@set +e; \
	$(PY) projects/p11_release_gate/run.py --model stub:wrong_answer --band projects/p11_release_gate/band_stub.json --golden projects/p11_release_gate/golden.json --output-dir /tmp/p11_drill --report report.json; \
	EXIT_CODE=$$?; \
	if [ $$EXIT_CODE -ne 2 ]; then \
		echo "Expected exit code 2, got $$EXIT_CODE"; exit 1; \
	fi; \
	echo "Drill 2 correctly exited with code 2"

p11-band:
	$(PY) projects/p11_release_gate/build_band.py

p12:
	$(PY) projects/p12_attribution/run.py $(if $(ARGS),$(ARGS),--dry-run --rung R2 --scenarios 150)

p12-recompile:
	$(PY) projects/p12_attribution/run.py --recompile --rung R2

p13:
	$(PY) projects/p13_slo_incident/run.py

p15:
	$(PY) projects/p15_resilience/run.py

p16:
	$(PY) projects/p16_runtime_policy/run.py
