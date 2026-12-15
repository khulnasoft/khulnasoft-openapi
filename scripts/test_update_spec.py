import copy
import sys
from pathlib import Path

import yaml

# Ensure scripts/ is importable when run from repo root.
SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from update_spec import extract_oai_meta, merge_oai_meta  # noqa: E402

ROOT_DIR = SCRIPTS_DIR.parent
SPEC_PATH = ROOT_DIR / "openapi.yaml"


def load_spec():
    with open(SPEC_PATH, "r") as f:
        return yaml.safe_load(f)


def test_preserves_root_oai_meta_when_publisher_payload_missing_it():
    current_spec = load_spec()
    expected_groups = copy.deepcopy(current_spec["oaiMeta"]["groups"])

    # Publisher payload without root metadata.
    fresh_spec = copy.deepcopy(current_spec)
    fresh_spec.pop("oaiMeta", None)

    preserved = extract_oai_meta(current_spec)
    merged = merge_oai_meta(fresh_spec, preserved)

    assert "oaiMeta" in merged, "root oaiMeta should be restored"
    assert merged["oaiMeta"]["groups"] == expected_groups, "documentation groups must remain unchanged"


def test_schema_oai_meta_round_trip_preserves_structure():
    spec = {
        "openapi": "3.0.0",
        "components": {
            "schemas": {
                "Widget": {
                    "type": "object",
                    "oaiMeta": {"name": "Widget", "group": "widgets", "nested": {"a": 1}},
                    "properties": {"id": {"type": "string"}},
                }
            }
        },
    }
    original_schema_meta = copy.deepcopy(spec["components"]["schemas"]["Widget"]["oaiMeta"])

    # Simulate publisher payload missing schema-level oaiMeta.
    fresh_spec = copy.deepcopy(spec)
    del fresh_spec["components"]["schemas"]["Widget"]["oaiMeta"]

    preserved = extract_oai_meta(spec)
    merged = merge_oai_meta(fresh_spec, preserved)

    assert merged["components"]["schemas"]["Widget"]["oaiMeta"] == original_schema_meta
    # Ensure no extra wrapper was introduced.
    assert "oaiMeta" not in merged["components"]["schemas"]["Widget"]["oaiMeta"]


if __name__ == "__main__":
    test_preserves_root_oai_meta_when_publisher_payload_missing_it()
    test_schema_oai_meta_round_trip_preserves_structure()
    print("ok")
