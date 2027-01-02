import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


report_path = Path(sys.argv[1])
report_name = sys.argv[2]
summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
if not summary_path:
    raise RuntimeError("GITHUB_STEP_SUMMARY is not set")

if not report_path.is_file():
    with open(summary_path, "a", encoding="utf-8") as summary:
        summary.write(f"## {report_name}\n\nJUnit report not found: `{report_path}`\n")
    raise SystemExit(f"JUnit report not found: {report_path}")

root = ET.parse(report_path).getroot()
suites = [element for element in root.iter() if element.tag == "testsuite"]
if not suites:
    suites = [root]

totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
rows = []
for suite in suites:
    cases = suite.findall("testcase")
    counts = {
        "tests": int(suite.get("tests", len(cases))),
        "failures": int(suite.get("failures", sum(case.find("failure") is not None for case in cases))),
        "errors": int(suite.get("errors", sum(case.find("error") is not None for case in cases))),
        "skipped": int(suite.get("skipped", sum(case.find("skipped") is not None for case in cases))),
    }
    for key, value in counts.items():
        totals[key] += value
    passed = max(0, counts["tests"] - counts["failures"] - counts["errors"] - counts["skipped"])
    name = suite.get("name", "Tests").replace("|", "\\|")
    rows.append(
        f"| {name} | {counts['tests']} | {passed} | "
        f"{counts['failures']} | {counts['errors']} | {counts['skipped']} |"
    )

total_passed = max(0, totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"])
with open(summary_path, "a", encoding="utf-8") as summary:
    summary.write(
        f"## {report_name}\n\n"
        "| Suite | Tests | Passed | Failures | Errors | Skipped |\n"
        "| --- | ---: | ---: | ---: | ---: | ---: |\n"
        + "\n".join(rows)
        + f"\n| **Total** | **{totals['tests']}** | **{total_passed}** | "
        f"**{totals['failures']}** | **{totals['errors']}** | **{totals['skipped']}** |\n\n"
    )
