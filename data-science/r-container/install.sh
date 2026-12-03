#!/usr/bin/env bash
# Runs once at image build time (Docker and Apptainer). Add system libraries here,
# R packages in packages.R.
set -euo pipefail

# System libraries needed by R packages, e.g. for sf: libgdal-dev libproj-dev libgeos-dev libudunits2-dev
SYSTEM_DEPS=()
if [ ${#SYSTEM_DEPS[@]} -gt 0 ]; then
    apt-get update
    apt-get install -y --no-install-recommends "${SYSTEM_DEPS[@]}"
    rm -rf /var/lib/apt/lists/*
fi

# Uncomment to render Quarto documents with R chunks inside the container.
# /rocker_scripts/install_quarto.sh

Rscript /tmp/container/packages.R
