"""
GDPR Data Inventory Audit Simulator
=====================================
Simulates a GDPR Article 30 Records of Processing Activities (RoPA)
audit on a synthetic enterprise dataset. Identifies personal data
categories, flags compliance risks, and produces a structured report.

Relevance:
- GDPR Article 30 requires organisations to maintain records of
  processing activities. Data Management Analysts at consulting firms
  like Accenture regularly support clients in building and auditing
  these inventories, especially in Financial Services.

Skills demonstrated:
- Personal data identification and classification
- GDPR risk categorisation (standard vs special category data)
- Data quality and completeness assessment
- Compliance risk scoring
- Structured audit reporting and visualisation

Author: Mitesh Patole
Dataset: Synthetic enterprise HR and CRM data (reproducible)
Reference: GDPR Articles 4, 9, 30 | EDPB Guidelines
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

NAVY, STEEL, TEAL, CORAL, AMBER, GREEN, MUTED = (
    '#0D2B4E','#1A3A5C','#2E86AB','#E84855','#F59E0B','#10B981','#6B7280')

print("="*65)
print("  GDPR Data Inventory Audit — Article 30 RoPA Assessment")
print("="*65)

np.random.seed(42)
n = 2000

# ── 1. Synthetic enterprise dataset ─────────────────────────────
genders      = ['Male', 'Female', 'Non-binary', 'Prefer not to say']
nationalities = ['German', 'French', 'Italian', 'Spanish', 'Polish',
                 'Turkish', 'Indian', 'US American', 'British', 'Other']
purposes     = ['HR Management', 'Payroll Processing', 'Customer Service',
                'Marketing', 'Security & Access Control', 'Analytics & Reporting']
legal_basis  = ['Contract', 'Legitimate Interest', 'Consent', 'Legal Obligation']
departments  = ['HR', 'Finance', 'Sales', 'IT', 'Operations', 'Legal', 'Marketing']
systems      = ['SAP HR', 'Salesforce CRM', 'Workday', 'Oracle ERP',
                'Internal DB', 'Email Server', 'Access Control System']

start = datetime(2020, 1, 1)
dates = [start + timedelta(days=int(d)) for d in np.random.randint(0, 1500, n)]

df = pd.DataFrame({
    'RecordID':          [f'REC-{i:05d}' for i in range(n)],
    'DataSubjectType':   np.random.choice(['Employee', 'Customer', 'Contractor', 'Applicant'], n,
                                           p=[0.40, 0.35, 0.15, 0.10]),
    'ProcessingPurpose': np.random.choice(purposes, n),
    'LegalBasis':        np.random.choice(legal_basis, n, p=[0.40, 0.25, 0.20, 0.15]),
    'Department':        np.random.choice(departments, n),
    'System':            np.random.choice(systems, n),
    'DataCreatedDate':   dates,
    'RetentionYears':    np.random.choice([1, 3, 5, 7, 10], n, p=[0.10, 0.30, 0.35, 0.15, 0.10]),
    # Personal data fields
    'HasName':           np.ones(n, dtype=bool),
    'HasEmail':          np.random.choice([True, False], n, p=[0.85, 0.15]),
    'HasPhone':          np.random.choice([True, False], n, p=[0.70, 0.30]),
    'HasAddress':        np.random.choice([True, False], n, p=[0.60, 0.40]),
    'HasNationalID':     np.random.choice([True, False], n, p=[0.40, 0.60]),
    'HasDateOfBirth':    np.random.choice([True, False], n, p=[0.55, 0.45]),
    'HasGender':         np.random.choice([True, False], n, p=[0.65, 0.35]),
    'HasNationality':    np.random.choice([True, False], n, p=[0.30, 0.70]),
    'HasSalary':         np.random.choice([True, False], n, p=[0.35, 0.65]),
    'HasBankDetails':    np.random.choice([True, False], n, p=[0.25, 0.75]),
    'HasHealthData':     np.random.choice([True, False], n, p=[0.15, 0.85]),
    'HasBiometricData':  np.random.choice([True, False], n, p=[0.08, 0.92]),
    'HasPoliticalViews': np.random.choice([True, False], n, p=[0.02, 0.98]),
    'HasTradeUnion':     np.random.choice([True, False], n, p=[0.05, 0.95]),
    'IsEncrypted':       np.random.choice([True, False], n, p=[0.65, 0.35]),
    'IsPseudonymised':   np.random.choice([True, False], n, p=[0.45, 0.55]),
    'HasDPA':            np.random.choice([True, False], n, p=[0.70, 0.30]),
    'IsTransferredEEA':  np.random.choice([True, False], n, p=[0.20, 0.80]),
    'HasSafeguards':     np.random.choice([True, False], n, p=[0.60, 0.40]),
})

# Inject compliance issues
df.loc[np.random.choice(n, 60, replace=False), 'LegalBasis'] = np.nan
df.loc[np.random.choice(n, 40, replace=False), 'RetentionYears'] = np.nan
df.loc[np.random.choice(n, 25, replace=False), 'Department'] = np.nan

print(f"\n[1] Records loaded: {len(df):,} processing activities")

# ── 2. Data Classification ───────────────────────────────────────
# GDPR Art. 9 Special Category Data fields
special_category_fields = [
    'HasHealthData', 'HasBiometricData', 'HasPoliticalViews', 'HasTradeUnion']
standard_fields = [
    'HasName', 'HasEmail', 'HasPhone', 'HasAddress',
    'HasNationalID', 'HasDateOfBirth', 'HasGender',
    'HasNationality', 'HasSalary', 'HasBankDetails']

df['SpecialCategoryCount'] = df[special_category_fields].sum(axis=1)
df['StandardFieldCount']   = df[standard_fields].sum(axis=1)
df['TotalPersonalFields']  = df['SpecialCategoryCount'] + df['StandardFieldCount']
df['HasSpecialCategory']   = df['SpecialCategoryCount'] > 0

# ── 3. Risk Scoring ──────────────────────────────────────────────
def calc_risk(row):
    score = 0
    # Special category data = high base risk
    score += row['SpecialCategoryCount'] * 20
    # Volume of standard personal data
    score += row['StandardFieldCount'] * 5
    # Missing legal basis
    if pd.isna(row['LegalBasis']): score += 30
    # No encryption
    if not row['IsEncrypted']: score += 15
    # Third country transfer without safeguards
    if row['IsTransferredEEA'] and not row['HasSafeguards']: score += 25
    # No DPA in place where needed
    if not row['HasDPA']: score += 10
    # Long retention
    if pd.notna(row['RetentionYears']) and row['RetentionYears'] >= 7: score += 10
    return min(score, 100)

df['RiskScore'] = df.apply(calc_risk, axis=1)
df['RiskLevel'] = pd.cut(df['RiskScore'],
    bins=[0, 25, 50, 75, 100],
    labels=['Low', 'Medium', 'High', 'Critical'],
    include_lowest=True)

# ── 4. Audit Results ─────────────────────────────────────────────
print("\n[2] GDPR COMPLIANCE ASSESSMENT")
print("="*55)

missing_lb  = df['LegalBasis'].isna().sum()
no_encrypt  = (~df['IsEncrypted']).sum()
xt_no_safe  = (df['IsTransferredEEA'] & ~df['HasSafeguards']).sum()
spec_no_lb  = (df['HasSpecialCategory'] & df['LegalBasis'].isna()).sum()
no_dpa      = (~df['HasDPA']).sum()

print(f"\n  COMPLIANCE GAPS:")
print(f"  Missing legal basis (Art. 6):          {missing_lb:>5} records")
print(f"  Special category, no legal basis (Art.9): {spec_no_lb:>3} records  ← HIGH RISK")
print(f"  No encryption at rest:                 {no_encrypt:>5} records")
print(f"  Cross-border transfer, no safeguards:  {xt_no_safe:>5} records")
print(f"  Missing DPA / processing agreement:    {no_dpa:>5} records")

print(f"\n  RISK DISTRIBUTION:")
risk_dist = df['RiskLevel'].value_counts().sort_index()
for level, count in risk_dist.items():
    bar = '█' * (count // 20)
    print(f"  {level:<10} {count:>5,}  {bar}")

print(f"\n  Average Risk Score: {df['RiskScore'].mean():.1f}/100")
print(f"  Critical Records:   {(df['RiskLevel'] == 'Critical').sum():,}")

# ── 5. Department & System Breakdown ────────────────────────────
print("\n[3] PROCESSING ACTIVITIES BY DEPARTMENT")
dept_summary = df.groupby('Department').agg(
    Records=('RecordID','count'),
    AvgRisk=('RiskScore','mean'),
    SpecialCat=('HasSpecialCategory','sum'),
    Critical=('RiskLevel', lambda x: (x == 'Critical').sum())
).reset_index().sort_values('AvgRisk', ascending=False)

print(f"  {'Department':<12} {'Records':>8} {'Avg Risk':>10} {'Special Cat':>12} {'Critical':>10}")
print("  " + "-"*56)
for _, r in dept_summary.iterrows():
    if pd.notna(r['Department']):
        print(f"  {str(r['Department']):<12} {int(r['Records']):>8,} "
              f"{r['AvgRisk']:>9.1f} {int(r['SpecialCat']):>12,} {int(r['Critical']):>10,}")

# ── 6. Retention Analysis ────────────────────────────────────────
today = datetime.now()
df['DataAgeYears'] = df['DataCreatedDate'].apply(
    lambda d: (today - d).days / 365)
df['RetentionBreached'] = (
    df['DataAgeYears'] > df['RetentionYears'].fillna(5))
print(f"\n[4] RETENTION ANALYSIS")
print(f"    Records exceeding retention period: {df['RetentionBreached'].sum():,}")

# ── 7. Visualisations ────────────────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle('GDPR Data Inventory Audit — Compliance Dashboard',
             fontsize=14, fontweight='bold', color=NAVY)

# Risk level distribution
ax = axes[0, 0]
risk_colors = {'Low': GREEN, 'Medium': AMBER, 'High': CORAL, 'Critical': '#7C1D1D'}
rc = df['RiskLevel'].value_counts()
bars = ax.bar(rc.index, rc.values,
              color=[risk_colors.get(l, MUTED) for l in rc.index],
              edgecolor='white', linewidth=1.5)
ax.set_title('Risk Level Distribution', color=NAVY, fontweight='bold')
ax.set_ylabel('Number of Records')
for bar, v in zip(bars, rc.values):
    ax.text(bar.get_x() + bar.get_width()/2, v+8, f'{v:,}',
            ha='center', fontsize=9, color=MUTED)

# Special category data by purpose
ax = axes[0, 1]
spec_by_purpose = df.groupby('ProcessingPurpose')['HasSpecialCategory'].sum().sort_values()
spec_by_purpose.plot(kind='barh', ax=ax, color=CORAL, edgecolor='white')
ax.set_title('Special Category Data\nby Processing Purpose', color=NAVY, fontweight='bold')
ax.set_xlabel('Records with Special Category Data')
ax.tick_params(axis='y', labelsize=8)

# Legal basis distribution
ax = axes[0, 2]
lb_counts = df['LegalBasis'].fillna('MISSING').value_counts()
ax.pie(lb_counts.values, labels=lb_counts.index,
       colors=[NAVY, TEAL, STEEL, AMBER, CORAL],
       autopct='%1.0f%%', startangle=90, textprops={'fontsize': 8})
ax.set_title('Legal Basis Distribution\n(Art. 6 GDPR)', color=NAVY, fontweight='bold')

# Risk score histogram
ax = axes[1, 0]
ax.hist(df['RiskScore'], bins=25, color=STEEL, edgecolor='white', alpha=0.85)
ax.axvline(df['RiskScore'].mean(), color=CORAL, linestyle='--', lw=2,
           label=f'Mean: {df["RiskScore"].mean():.1f}')
ax.set_title('Risk Score Distribution', color=NAVY, fontweight='bold')
ax.set_xlabel('Risk Score'); ax.set_ylabel('Count'); ax.legend()

# Department avg risk
ax = axes[1, 1]
dept_risk = dept_summary.dropna(subset=['Department']).sort_values('AvgRisk', ascending=True)
bars = ax.barh(dept_risk['Department'], dept_risk['AvgRisk'],
               color=[risk_colors['High'] if v > 50 else TEAL
                      for v in dept_risk['AvgRisk']])
ax.set_title('Average Risk Score\nby Department', color=NAVY, fontweight='bold')
ax.set_xlabel('Avg Risk Score')
ax.axvline(50, color=CORAL, linestyle='--', lw=1.5, alpha=0.7, label='Threshold=50')
ax.legend(fontsize=8)

# Compliance gap summary
ax = axes[1, 2]
gap_names  = ['Missing\nLegal Basis', 'No\nEncryption', 'Transfer\nNo Safeguards',
               'Missing\nDPA', 'Special+\nNo LB']
gap_values = [missing_lb, no_encrypt, xt_no_safe, no_dpa, spec_no_lb]
gap_colors = [AMBER, STEEL, CORAL, AMBER, '#7C1D1D']
bars = ax.bar(gap_names, gap_values, color=gap_colors, edgecolor='white')
ax.set_title('Compliance Gaps Summary', color=NAVY, fontweight='bold')
ax.set_ylabel('Records Affected')
for bar, v in zip(bars, gap_values):
    ax.text(bar.get_x() + bar.get_width()/2, v+2, str(v),
            ha='center', fontsize=9, color=MUTED)

plt.tight_layout()
plt.savefig('gdpr_audit_dashboard.png', dpi=150, bbox_inches='tight')
plt.close()
print("\n[5] Dashboard saved → gdpr_audit_dashboard.png")

# ── 8. Export audit report ───────────────────────────────────────
report_cols = ['RecordID','DataSubjectType','ProcessingPurpose','LegalBasis',
               'Department','System','RiskScore','RiskLevel',
               'HasSpecialCategory','IsEncrypted','RetentionBreached']
df[report_cols].sort_values('RiskScore', ascending=False).to_csv(
    'gdpr_audit_report.csv', index=False)
print("[6] Audit report exported → gdpr_audit_report.csv")

print("\n" + "="*65)
print("  EXECUTIVE SUMMARY")
print("="*65)
print(f"  Total records audited:     {len(df):,}")
print(f"  Critical risk records:     {(df['RiskLevel']=='Critical').sum():,}")
print(f"  Compliance gaps found:     {missing_lb + no_encrypt + xt_no_safe + spec_no_lb} issues")
print(f"  Retention breaches:        {df['RetentionBreached'].sum():,}")
print(f"  Average risk score:        {df['RiskScore'].mean():.1f}/100")
print(f"\n  Key Recommendations:")
print(f"  1. Address {missing_lb} records lacking a documented legal basis (Art. 6)")
print(f"  2. Encrypt {no_encrypt} unencrypted records — highest priority for special category data")
print(f"  3. Establish safeguards for {xt_no_safe} third-country transfers (Art. 46)")
print(f"  4. Review {df['RetentionBreached'].sum()} records exceeding their retention period")
print("="*65)
