# lakeflow-unit-testing-cicd-demo

A minimal, reproducible demo of **Python unit testing for Databricks Lakeflow Declarative Pipelines (Beta)** using `TestPipeline`, `test_spark`, the Databricks CLI, and GitHub Actions.

## Repository Structure

```text
lakeflow-unit-testing-cicd-demo/
├── databricks.yml                      # Bundle config with targets (ci, prod) & testing block
├── README.md                           # Quick setup steps
├── transformations/
│   └── orders_pipeline.py              # Triggered Lakeflow pipeline (bronze -> silver)
├── tests/
│   └── test_orders_pipeline.py         # pytest unit tests using TestPipeline & test_spark
└── .github/
    └── workflows/
        └── pipeline-tests.yml          # GitHub Actions CI gate (deploy -> test -> JUnit XML)
```

## Quick Start

1. **Clone this repository** and authenticate the Databricks CLI (v1.27.0+) to your workspace.
2. **Enable the Preview toggle**: In Databricks, go to **Settings → Previews** and turn on **Pipelines Unit Testing**.
3. **Update Catalog/Schema** (if needed): Both `orders_pipeline.py`, `tests/test_orders_pipeline.py`, and `databricks.yml` default to `workspace.default`. Update them to match your target catalog/schema (e.g., `main.default`).
4. **Deploy and run tests**:
   ```bash
   databricks pipelines deploy
   databricks pipelines test orders --junit-xml results.xml
   ```

## GitHub Actions Setup

Add these repository secrets under **Settings → Secrets and variables → Actions**:
- `DATABRICKS_HOST` — Your Databricks workspace URL
- `SP_TOKEN` — Your service principal token (recommended for CI/CD)

Any pull request modifying `transformations/`, `tests/`, or `databricks.yml` will automatically deploy the bundle, run the isolated unit tests, and upload `results.xml`.
