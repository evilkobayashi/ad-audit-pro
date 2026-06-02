# ad-audit-pro

Active Directory security audit tool. Finds inactive accounts, stale passwords, excessive privileges, and misconfigured GPOs. Generates an HTML report you can send to management.

## Problem

AD environments accumulate risk over time: ex-employees whose accounts are never disabled, service accounts with Domain Admin rights, passwords that haven't changed in 3 years. This tool automates the audit that most sysadmins do manually once a year (or never).

## Features

- Finds accounts inactive for N+ days
- Flags accounts with passwords older than N days
- Lists all members of privileged groups (Domain Admins, Enterprise Admins, etc.)
- Detects accounts with `PasswordNeverExpires` set
- Finds disabled accounts still in privileged groups
- Checks for accounts with `AdminCount=1` but not in admin groups (orphaned AdminSDHolder)
- Exports findings as HTML report with severity tags
- PowerShell module + Python wrapper for cross-platform reporting

## Quick start (Windows with RSAT)

```powershell
# Run on a domain-joined machine with AD PowerShell module
.\scripts\run-audit.ps1 -Domain yourdomain.local -OutputDir reports
```

## Quick start (Python report from existing export)

```bash
pip install -r requirements.txt
python report.py --input audit-data.json --output report.html
```

## Sample findings

```
CRITICAL  Domain Admins members (12):     joao.silva, maria.admin, svc-backup, [9 more]
HIGH      Accounts inactive 90+ days:     47 accounts
HIGH      Passwords older than 180 days:  31 accounts
MEDIUM    PasswordNeverExpires enabled:   18 accounts
LOW       Disabled accounts in groups:    5 accounts
```

## PowerShell audit script

```powershell
# Collects data and exports JSON for the Python reporter
Import-Module ActiveDirectory
$report = @{
    inactive       = Get-ADUser -Filter {LastLogonDate -lt (Get-Date).AddDays(-90) -and Enabled -eq $true}
    stale_passwords = Get-ADUser -Filter {PasswordLastSet -lt (Get-Date).AddDays(-180) -and Enabled -eq $true}
    domain_admins  = Get-ADGroupMember "Domain Admins"
    pwd_never_exp  = Get-ADUser -Filter {PasswordNeverExpires -eq $true -and Enabled -eq $true}
}
$report | ConvertTo-Json -Depth 3 | Out-File audit-data.json
```

## Configuration

```yaml
thresholds:
  inactive_days: 90
  password_age_days: 180
  stale_computer_days: 180

privileged_groups:
  - "Domain Admins"
  - "Enterprise Admins"
  - "Schema Admins"
  - "Backup Operators"
  - "Account Operators"
```

## Real-world use cases

- **Security audits**: quarterly compliance check for ISO 27001 / LGPD
- **Offboarding**: find orphaned accounts from ex-employees
- **Penetration testing prep**: identify weak points before an engagement
- **IT handover**: document AD state when taking over a new environment

## Stack

`PowerShell` `Python 3.10+` `Active Directory` `HTML reports` `YAML`
