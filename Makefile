# conductor_init is the single source of truth. README.md and example/ are
# generated from it, so the playbook text and the sample tree cannot drift away
# from what the script actually writes. Commit the output of `make regen`.

.PHONY: regen readme example check clean

regen: readme example

readme:
	cat README.head.md > README.md
	./conductor_init --help >> README.md
	@echo "regenerated README.md"

example:
	rm -rf example
	./conductor_init --name "Example Project" --target-dir example >/dev/null
	@echo "regenerated example/"

check: regen
	@git diff --quiet -- README.md example || { \
	  echo "README.md or example/ is stale - commit the result of 'make regen'"; \
	  exit 1; }
	@echo "generated files are current"

clean:
	rm -rf example README.md
