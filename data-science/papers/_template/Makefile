# Commands for this paper; the manual is ../README.md. `make help` lists them.

# The venue being written for: venues/$(VENUE).tex. Change it when you move to another journal.
VENUE ?= article

PAPER := ../paper

## make             : build the draft to build/<venue>.pdf
.PHONY: pdf
pdf:
	@$(PAPER) build $(VENUE)

## make watch       : rebuild the draft every time a file is saved (Ctrl-C to stop)
.PHONY: watch
watch:
	@$(PAPER) watch $(VENUE)

## make round       : freeze the next round to send around, then commit and tag it
##                    (make round LABEL=submitted to label the round you submit)
.PHONY: round
round:
	@$(PAPER) round $(VENUE) $(if $(LABEL),--label "$(LABEL)")

## make diff FROM=v02 [TO=v04] : mark up changes between two rounds, or from a round to the draft
.PHONY: diff
diff:
	@test -n "$(FROM)" || { echo "Usage: make diff FROM=<round> [TO=<round>]" >&2; exit 1; }
	@$(PAPER) diff $(FROM) $(TO) --venue $(VENUE)

## make docx        : convert the draft to Word: build/<venue>.docx (needs pandoc)
.PHONY: docx
docx:
	@$(PAPER) docx $(VENUE)

## make rounds      : list the rounds
.PHONY: rounds
rounds:
	@$(PAPER) rounds

## make clean       : delete build/
.PHONY: clean
clean:
	rm -rf build

## make help        : show this list
.PHONY: help
help:
	@sed -n 's/^## //p' $(MAKEFILE_LIST)

.DEFAULT_GOAL := pdf
