#!/usr/bin/env python3
"""Generate HTML audit report from JSON export."""
import click, json
from pathlib import Path
from datetime import datetime

TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>AD Audit Report</title>
<style>
body{font-family:sans-serif;background:#0d1117;color:#c9d1d9;padding:2rem}
h1{color:#39d353}h2{color:#58a6ff;margin-top:2rem}
.critical{color:#f85149}.high{color:#ff7b72}.medium{color:#ffa657}.low{color:#e3b341}
table{border-collapse:collapse;width:100%;margin-top:.5rem}
th{text-align:left;padding:8px;background:#161b22;color:#8b949e}
td{padding:8px;border-bottom:1px solid #21262d}
</style></head><body>
<h1>Active Directory Security Audit</h1>
<p>Generated: {date}</p>
{sections}
</body></html>"""

@click.command()
@click.option("--input", "input_file", required=True)
@click.option("--output", "output_file", default="reports/report.html")
def main(input_file, output_file):
    data = json.loads(Path(input_file).read_text())
    sections = ""
    for key, findings in data.items():
        severity = {"inactive": "high", "stale_passwords": "high",
                    "domain_admins": "critical", "pwd_never_exp": "medium"}.get(key, "low")
        count = len(findings) if isinstance(findings, list) else "N/A"
        sections += f'<h2><span class="{severity}">[{severity.upper()}]</span> {key.replace("_"," ").title()} ({count})</h2>'
        if isinstance(findings, list) and findings:
            rows = "".join(f"<tr><td>{f.get('SamAccountName','?')}</td><td>{f.get('Enabled','?')}</td></tr>"
                           for f in findings[:50])
            sections += f"<table><tr><th>Account</th><th>Enabled</th></tr>{rows}</table>"
    Path(output_file).parent.mkdir(exist_ok=True)
    Path(output_file).write_text(TEMPLATE.format(date=datetime.now().strftime("%Y-%m-%d %H:%M"), sections=sections))
    print(f"Report written to {output_file}")

if __name__ == "__main__":
    main()
