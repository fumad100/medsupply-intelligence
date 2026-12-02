from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
ARTIFACTS_DIR = ROOT / "artifacts"
DOCS_DIR = ROOT / "docs"

OPENFDA_SHORTAGES_URL = "https://api.fda.gov/drug/shortages.json"
NHSBSA_CKAN_PACKAGE_URL = (
    "https://opendata.nhsbsa.net/api/3/action/package_show"
    "?id=english-prescribing-dataset-epd-with-snomed-code"
)

for directory in (RAW_DIR, PROCESSED_DIR, ARTIFACTS_DIR, DOCS_DIR):
    directory.mkdir(parents=True, exist_ok=True)

