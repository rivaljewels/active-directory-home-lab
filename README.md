# Active Directory Home Lab with Python Automation

![Platform](https://img.shields.io/badge/Platform-Windows_Server_2022_/_Windows_11-blue)
![Python](https://img.shields.io/badge/Python-3.10%2B-green)
![Tool](https://img.shields.io/badge/Tool-Active_Directory-orange)
![VM](https://img.shields.io/badge/VM-VirtualBox_/_Azure-lightblue)

## Overview

A fully functional Active Directory home lab built on a Windows Server 2019 virtual machine, extended with Python automation scripts for bulk user management and audit reporting. This project demonstrates the core skills used daily in IT support and systems administration roles.

---

## Screenshots

### Domain Controller Setup
> 📸 **Screenshot 1** — Server Manager showing Active Directory Domain Services installed and running  
> 📸 **Screenshot 2** — Active Directory Users and Computers window showing the `valdezlab.local` domain tree  
> 📸 **Screenshot 3** — The `IT Department` Organizational Unit with users populated inside it

### Python Scripts in Action
> 📸 **Screenshot 4** — Terminal output of `create_ad_users.py` showing successful user creation log  
> 📸 **Screenshot 5** — The generated `.log` file showing timestamped creation results  
> 📸 **Screenshot 6** — Terminal output of `audit_ad_users.py` showing the department summary table

### Domain Join Proof
> 📸 **Screenshot 7** — Windows 10 VM "System Properties" showing it joined to `valdezlab.local`  
> 📸 **Screenshot 8** — Windows 10 login screen showing a domain user created by the Python script logging in successfully

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Windows Server 2019 | Domain Controller host OS |
| Active Directory Domain Services | User and resource management |
| VirtualBox / Azure VM | Virtualization environment |
| Python 3 | Automation scripting |
| pyad | Python library for AD interaction |
| CSV | User data input/output format |

---

## Project Structure

```
active-directory-home-lab/
├── create_ad_users.py       # Bulk user creation from CSV
├── audit_ad_users.py        # User audit report generator
├── users.csv                # Sample user input data
└── README.md
```

---

## Scripts

### `create_ad_users.py` — Bulk User Creation

Reads a CSV file of users and automatically creates Active Directory accounts, sets a temporary password, requires a password change at first login, and logs every action (successes and failures) to a timestamped log file.

**How to run (on the Domain Controller):**
```bash
pip install pyad
python create_ad_users.py --csv users.csv --ou "OU=IT Department,DC=valdezlab,DC=local"
```

**CSV format:**
```
FirstName,LastName,Username,Department,Email
John,Smith,jsmith,IT Support,jsmith@valdezlab.local
```

**What it does:**
- Reads each row from the CSV
- Creates the AD user account in the specified Organizational Unit
- Sets display name, department, and email attributes
- Forces a password change on first login
- Logs all results to a `.log` file with timestamps

---

### `audit_ad_users.py` — User Audit Report

Queries Active Directory for all users and produces a CSV export plus a console summary broken down by department and account status.

**How to run:**
```bash
pip install pyad pandas
python audit_ad_users.py --ou "OU=IT Department,DC=valdezlab,DC=local"
```

**Output:**
- A timestamped CSV file: `ad_audit_report_YYYYMMDD_HHMMSS.csv`
- A formatted department summary printed to the console

---

## Lab Setup Steps

1. **Create a VM** in VirtualBox or Azure with Windows Server 2019 (2GB RAM, 50GB disk minimum)
2. **Install Active Directory Domain Services** via Server Manager → Add Roles and Features
3. **Promote to Domain Controller** and create domain `valdezlab.local`
4. **Create an Organizational Unit** called `IT Department` in Active Directory Users and Computers
5. **Install Python** on the server and run `pip install pyad`
6. **Run `create_ad_users.py`** with the included `users.csv` to populate users
7. **Run `audit_ad_users.py`** to verify and export a report
8. **Create a second VM** (Windows 10), join it to `valdezlab.local`, and log in as a domain user

---

## What I Learned

- How to install and configure Active Directory Domain Services on Windows Server
- The structure of AD: domains, Organizational Units, users, and groups
- How to write Python scripts that automate repetitive IT administration tasks
- Importance of logging for audit trails in enterprise environments
- How to join a workstation to a domain and authenticate with domain credentials
- The security principle of requiring password changes at first login

---

## Real-World Relevance

In a help desk environment, IT technicians regularly:
- Onboard batches of new employees (exactly what `create_ad_users.py` automates)
- Audit user accounts for compliance and security reviews (what `audit_ad_users.py` produces)
- Troubleshoot domain join issues on workstations

This lab simulates that full workflow end-to-end.
