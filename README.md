# Active Directory Home Lab with Python Automation

![Platform](https://img.shields.io/badge/Platform-Windows_Server_2025-blue)
![Client](https://img.shields.io/badge/Client-Windows_11-blue)
![Python](https://img.shields.io/badge/Python-3.14%2B-green)
![Tool](https://img.shields.io/badge/Tool-Active_Directory-orange)
![VM](https://img.shields.io/badge/VM-Microsoft_Azure-lightblue)

## Overview

A fully functional Active Directory home lab built on a Windows Server 2025 virtual machine hosted on Microsoft Azure, extended with Python automation scripts for bulk user management and audit reporting. This project demonstrates the core skills used daily in IT support and systems administration roles — from provisioning cloud infrastructure to automating repetitive AD tasks with Python.

The user creation script uses Python's `subprocess` module to call PowerShell's native `New-ADUser` cmdlet, which mirrors how real sysadmin automation scripts are written in enterprise environments.

---

## Project Structure

```
active-directory-home-lab/
├── create_ad_users.py       # Bulk user creation via PowerShell subprocess
├── audit_ad_users.py        # User audit report generator
├── users.csv                # Sample user input data
├── screenshots/             # Lab documentation screenshots
└── README.md
```

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Microsoft Azure | Cloud VM hosting |
| Windows Server 2025 | Domain Controller host OS |
| Windows 11 | Client machine used to domain join CLIENT01 and test domain user login |
| Active Directory Domain Services | User and resource management |
| Python 3 | Automation scripting |
| subprocess (built-in) | Calls PowerShell AD cmdlets from Python |
| csv / logging (built-in) | Data handling and audit logging |
| pywin32 | Windows API bindings required by the AD environment |
| Git / GitHub | Version control and portfolio hosting |

---

## Installation

Only one external library needs to be installed on the Domain Controller VM:

```bash
pip install pywin32
```

All other modules (`subprocess`, `csv`, `logging`, `argparse`, `datetime`) are part of Python's standard library.

---

## Screenshots

### Phase 1 — Azure VM Setup

**Screenshot 1 — Azure Portal showing DC01 with Status: Running**
![Azure VM Running](screenshots/01_azure_vm_running.png)

---

### Phase 2 — Active Directory Installation

**Screenshot 2 — Add Roles and Features wizard with Active Directory Domain Services checked**
![AD DS Role Installation](screenshots/02_ad_ds_role_install.png)

**Screenshot 3 — Domain Services Configuration Wizard showing valdezlab.local as the root domain**
![Domain Config Wizard](screenshots/03_domain_config_wizard.png)

**Screenshot 4 — Server Manager after reboot showing AD DS installed with green status**
![Server Manager AD DS Green](screenshots/04_server_manager_adds_green.png)

---

### Phase 3 — Active Directory Configuration

**Screenshot 5 — Active Directory Users and Computers showing valdezlab.local tree with IT Department OU**
![AD Users and Computers](screenshots/05_ad_users_computers.png)

**Screenshot 6 — IT Department OU showing the manually created test user**
![IT Department Test User](screenshots/06_it_department_test_user.png)

---

### Phase 4 — Python Setup on the VM

**Screenshot 7 — Command Prompt showing python --version and pip install pywin32 completing successfully**
![Python Install](screenshots/07_python_install.png)

---

### Phase 5 — GitHub Clone on the VM

**Screenshot 8 — PowerShell showing dir output with all project files cloned from GitHub**
![GitHub Clone](screenshots/08_github_clone_dir.png)

---

### Phase 6 — Python Scripts in Action

**Screenshot 9 — PowerShell showing create_ad_users.py output with SUCCESS lines for all 7 users**
![Create Users Script Output](screenshots/09_create_users_output.png)

**Screenshot 10 — The generated .log file opened in Notepad showing timestamped creation entries**
![Log File](screenshots/10_log_file.png)

**Screenshot 11 — Active Directory Users and Computers showing all 7 users populated in IT Department by the script**
![AD Users Created by Script](screenshots/11_ad_users_created.png)

**Screenshot 12 — PowerShell showing audit_ad_users.py department summary table**
![Audit Script Output](screenshots/12_audit_script_output.png)

**Screenshot 13 — The generated CSV audit report opened in Excel**
![CSV Audit Report](screenshots/13_csv_audit_report.png)

---

### Phase 7 — Domain Join Proof

**Screenshot 14 — CLIENT01 System Properties showing it is a member of valdezlab.local**
![CLIENT01 Domain Join](screenshots/14_client01_domain_join.png)

**Screenshot 15 — CLIENT01 login screen showing VALDEZLAB\jsmith being entered**
![CLIENT01 Domain Login](screenshots/15_client01_login_screen.png)

**Screenshot 16 — CLIENT01 desktop after successfully logging in as jsmith (user created by the Python script)**
![CLIENT01 Desktop as Domain User](screenshots/16_client01_desktop_domain_user.png)

---

## Scripts

### `create_ad_users.py` — Bulk User Creation

Reads a CSV file of users and automatically creates Active Directory accounts using Python's `subprocess` module to call PowerShell's `New-ADUser` cmdlet. Sets a temporary password, requires a password change at first login, and logs every action to a timestamped log file.

**How to run (on the Domain Controller):**
```bash
python create_ad_users.py --csv users.csv --ou "OU=IT Department,DC=valdezlab,DC=local"
```

**CSV format:**
```
FirstName,LastName,Username,Department,Email
John,Smith,jsmith,IT Support,jsmith@valdezlab.local
```

**What it does:**
- Reads each row from the CSV
- Calls PowerShell's New-ADUser cmdlet via subprocess for each user
- Sets display name, department, UPN, and email attributes
- Forces a password change at first login
- Handles already-existing users gracefully with a SKIPPED warning
- Logs all results to a timestamped `.log` file

---

### `audit_ad_users.py` — User Audit Report

Queries Active Directory for all users in the specified OU and produces a CSV export plus a formatted console summary broken down by department and account status. Handles edge cases where users have no department assigned.

**How to run:**
```bash
python audit_ad_users.py --ou "OU=IT Department,DC=valdezlab,DC=local"
```

**Sample output:**
```
==================================================
  ACTIVE DIRECTORY USER AUDIT SUMMARY
==================================================
  Total users found : 8
  Enabled accounts  : 8
  Disabled accounts : 0
--------------------------------------------------
  Department                 Total   Enabled
--------------------------------------------------
  Finance                        2         2
  HR                             2         2
  IT Support                     3         3
  Unknown                        1         1
==================================================
```

**Output files:**
- A timestamped CSV: `ad_audit_report_YYYYMMDD_HHMMSS.csv`
- Formatted department summary printed to the console

---

## Lab Setup Summary

1. Provisioned a Windows Server 2025 VM on Microsoft Azure (Standard_B2s)
2. Installed Active Directory Domain Services via Server Manager
3. Promoted the server to a Domain Controller for `valdezlab.local`
4. Created an Organizational Unit called IT Department
5. Installed Python 3 and pywin32 on the VM
6. Cloned this repository directly onto the VM from GitHub
7. Ran `create_ad_users.py` to bulk-create 7 domain users from CSV
8. Ran `audit_ad_users.py` to generate a department audit report
9. Created a second VM (Windows 11), joined it to the domain, and logged in as a user created by the Python script

---

## What I Learned

- How to provision and manage virtual machines in Microsoft Azure
- How to install and configure Active Directory Domain Services on Windows Server 2025
- The structure of Active Directory: domains, Organizational Units, users, and groups
- How to automate AD tasks using Python's subprocess module to call PowerShell cmdlets
- How to handle real-world edge cases in scripts (None values, missing fields, duplicate users)
- The importance of logging and audit trails in enterprise IT environments
- How to join a Windows workstation to an Active Directory domain
- Version control with Git and GitHub for IT project documentation

---

## Real-World Relevance

In a help desk or systems administration environment, IT technicians regularly:
- **Onboard batches of new employees** — exactly what `create_ad_users.py` automates
- **Audit user accounts** for compliance and security reviews — what `audit_ad_users.py` produces
- **Troubleshoot domain join issues** on workstations — practiced in the CLIENT01 bonus phase
- **Document and version-control** scripts and procedures — demonstrated via GitHub

This lab simulates that full workflow end to end.
