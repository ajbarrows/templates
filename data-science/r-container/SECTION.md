
## R

All R code runs in a container built from a [Rocker](https://rocker-project.org) image — never
with a locally installed R. `container/run` builds the image on first use (Apptainer if
installed, else Docker; override with `R_CONTAINER_ENGINE`) and mounts the project at its own path.

```bash
container/run Rscript R/load_data.R   # run a script
container/run                         # interactive R session
container/run --build                 # rebuild the image
```

- R packages: add them to `container/packages.R`; system libraries go in `container/install.sh`.
  The image rebuilds automatically when either changes.
- Base image: `FROM` in `container/Dockerfile` and `container/apptainer.def` (keep them equal).
- Paths: `source("R/config.R")` for path constants (`here::here()`); never hardcode paths.
