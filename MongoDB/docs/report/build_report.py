"""Build the upgraded Word report from the original report + experiment results.

Usage (from MongoDB/):  python -X utf8 docs/report/build_report.py <original.docx> <output.docx>
All numbers come from JSON files produced by the lab scripts; the narrative text
that interprets them lives in narrative.py.
"""
import json
import sys
from pathlib import Path

import docx

sys.path.insert(0, str(Path(__file__).parent))
from docx_helpers import Writer, p_value  # noqa: E402
from edits_ch1_5 import edit_chapter1, edit_chapter3, edit_chapter4, edit_chapter5, edit_front_matter  # noqa: E402
from edits_end import edit_appendices, edit_conclusion, edit_references  # noqa: E402
from chapter6 import chapter6  # noqa: E402
from edits_ch2 import rewrite_chapter2  # noqa: E402
import narrative  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf8"))


def main(source, target):
    D = {
        "stats": load("benchmark/summary/statistical-tests.json"),
        "rcbd": load("benchmark/extension/rcbd/rcbd-analysis.json"),
        "attack": load("benchmark/extension/attack-matrix/attack-matrix.json"),
        "eq": load("benchmark/extension/encrypted-query/encrypted-query.json"),
        "km": load("benchmark/extension/key-management/key-management.json"),
        "sec5": load("benchmark/extension/security/security-test-results-C5.json"),
        "env": load("benchmark/extension/rcbd/evidence/environment-C4.json"),
        "validation": load("benchmark/evidence/validation/c4-vs-c3-negative-overhead-validation.json"),
        "rq": load("benchmark/extension/replica-qe/replica-qe.json"),
    }
    R = narrative.derive(D)

    doc = docx.Document(source)
    w = Writer(doc)
    charts = ROOT / "benchmark" / "extension" / "charts"
    edit_front_matter(doc, w, R)
    edit_chapter1(doc, w, R)
    rewrite_chapter2(doc, w, D)
    edit_chapter3(doc, w, R)
    edit_chapter4(doc, w, R)
    edit_chapter5(doc, w, R)
    chapter6(doc, w, D, R, charts)
    edit_conclusion(doc, w, R)
    edit_references(doc, w, R)
    edit_appendices(doc, w, R)

    # The TOC field is filled by update_and_export.ps1 (Microsoft Word) after saving.
    doc.core_properties.title = "Nghiên cứu, triển khai và đánh giá các cơ chế bảo mật trong MongoDB (bản nâng cấp)"
    doc.core_properties.revision = (doc.core_properties.revision or 1) + 1
    doc.save(target)
    print(f"saved {target}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
