# R-side project configuration.
# Uses the 'here' package to locate the project root via .git or .here.
# "here" is installed in the container (container/packages.R).

if (!requireNamespace("here", quietly = TRUE)) {
  stop("Run R through container/run; 'here' is installed there", call. = FALSE)
}

PROJ_ROOT          <- here::here()
DATA_DIR           <- here::here("data")
RAW_DATA_DIR       <- here::here("data", "raw")
INTERIM_DATA_DIR   <- here::here("data", "interim")
PROCESSED_DATA_DIR <- here::here("data", "processed")
EXTERNAL_DATA_DIR  <- here::here("data", "external")
MODELS_DIR         <- here::here("models")
REPORTS_DIR        <- here::here("reports")
FIGURES_DIR        <- here::here("reports", "figures")
TABLES_DIR         <- here::here("reports", "tables")  # tables and numbers.tex for papers
