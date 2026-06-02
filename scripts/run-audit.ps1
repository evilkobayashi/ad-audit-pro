<#
.SYNOPSIS
    Active Directory security audit — collects data and exports JSON for the Python reporter.
.PARAMETER Domain
    Domain name (e.g. contoso.local). Uses current domain if omitted.
.PARAMETER OutputDir
    Directory to write audit-data.json and the final HTML report.
.PARAMETER InactiveDays
    Accounts not logged in for this many days are flagged. Default: 90.
#>
param(
    [string]$Domain = $env:USERDNSDOMAIN,
    [string]$OutputDir = "reports",
    [int]$InactiveDays = 90,
    [int]$PasswordAgeDays = 180
)

Import-Module ActiveDirectory -ErrorAction Stop

$cutoffLogin = (Get-Date).AddDays(-$InactiveDays)
$cutoffPwd   = (Get-Date).AddDays(-$PasswordAgeDays)

$report = @{
    inactive = @(Get-ADUser -Filter {LastLogonDate -lt $cutoffLogin -and Enabled -eq $true} `
                 -Properties LastLogonDate | Select SamAccountName, LastLogonDate, Enabled)

    stale_passwords = @(Get-ADUser -Filter {PasswordLastSet -lt $cutoffPwd -and Enabled -eq $true} `
                        -Properties PasswordLastSet | Select SamAccountName, PasswordLastSet, Enabled)

    domain_admins = @(Get-ADGroupMember "Domain Admins" -Recursive | Select SamAccountName, objectClass)

    pwd_never_exp = @(Get-ADUser -Filter {PasswordNeverExpires -eq $true -and Enabled -eq $true} `
                      -Properties PasswordNeverExpires | Select SamAccountName, Enabled)
}

New-Item -ItemType Directory -Force $OutputDir | Out-Null
$outFile = Join-Path $OutputDir "audit-data.json"
$report | ConvertTo-Json -Depth 4 | Out-File $outFile -Encoding UTF8
Write-Host "[+] Audit data saved to $outFile"
Write-Host "[+] Run: python report.py --input $outFile"
