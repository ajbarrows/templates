# R packages installed into the container image. Changing this file triggers a rebuild
# on the next container/run. Versioned Rocker images install from a dated Posit Package
# Manager snapshot, so the base image tag pins package versions too.
pkgs <- c(
  "here"
)

install.packages(pkgs)

missing <- pkgs[!vapply(pkgs, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing) > 0) {
  stop("Failed to install: ", paste(missing, collapse = ", "), call. = FALSE)
}
