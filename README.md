# GDPR Data Inventory Audit Simulator

A Python-based tool that simulates a GDPR Article 30 Records of Processing Activities (RoPA) audit on enterprise data. Identifies personal data categories, flags compliance risks, scores each processing activity, and generates a structured audit report.

## Overview

Under GDPR Article 30, organisations must maintain a record of all data processing activities. Data Management Analysts and consultants regularly support clients — especially in Financial Services — in building, auditing, and maintaining these inventories. This project simulates that workflow end-to-end.

## What this project covers

### Personal Data Classification
- Standard personal data (Art. 4): name, email, phone, address, date of birth, national ID, salary, bank details
- Special category data (Art. 9): health data, biometric data, political views, trade union membership
- Automatic flagging of records containing special category data

### Compliance Risk Scoring
Each processing activity is scored 0–100 based on:
- Volume and sensitivity of personal data fields
- Presence of a documented legal basis (Art. 6 / Art. 9)
- Encryption status at rest
- Third-country transfers without adequate safeguards (Art. 46)
- Data processing agreements in place
- Retention period compliance

Risk levels: **Low** | **Medium** | **High** | **Critical**

### Audit Outputs
- Compliance gap summary (missing legal basis, unencrypted data, safeguard failures)
- Risk distribution across all records
- Department and system-level breakdown
- Retention period breach analysis
- Structured CSV export ready for client review

## Dataset

Synthetic enterprise HR and CRM dataset (2,000 processing activity records). Designed to mirror real-world RoPA inventory structure with intentional compliance gaps injected for audit demonstration.

Generated with `numpy` seed 42.

## Sample Results

```
Total records audited:   2,000
Critical risk records:     127
Missing legal basis:        60  records (Art. 6 violation)
Special category, no LB:    14  records (Art. 9 HIGH RISK)
No encryption at rest:     703  records
Third-country, no safeguards: 184  records
Retention breaches:        919  records
Average risk score:       47.7 / 100
```

## How to run

```bash
pip install -r requirements.txt
python gdpr_audit.py
```

Outputs:
- `gdpr_audit_dashboard.png` — 6-panel compliance dashboard
- `gdpr_audit_report.csv` — full record-level audit report sorted by risk score

## Skills demonstrated

`Python` · `Pandas` · `GDPR Compliance` · `Risk Scoring` · `Data Classification` · `Audit Reporting` · `Matplotlib`

## Regulatory references

- GDPR Article 4 — Definitions (personal data, processing, special categories)
- GDPR Article 6 — Lawfulness of processing (legal basis)
- GDPR Article 9 — Processing of special categories of personal data
- GDPR Article 25 — Data protection by design and by default
- GDPR Article 30 — Records of processing activities (RoPA)
- GDPR Article 46 — Transfers subject to appropriate safeguards

## Author

**Mitesh Patole** — MSc Data Science, AI and Digital Business (GISMA University, Germany)  
[LinkedIn](https://linkedin.com/in/mitesh-patole-9a82b5219) · [GitHub](https://github.com/MiteshPatole)
