"""
create_ad_users.py
------------------
Bulk-creates Active Directory users from a CSV file.
Uses Python subprocess to call PowerShell AD cmdlets directly,
which is a reliable and common pattern in real sysadmin environments.

Requirements:
    - Must be run on the Domain Controller
    - Run PowerShell as Administrator
    - RSAT Active Directory module must be available (default on DC)

Usage:
    python create_ad_users.py --csv users.csv --ou "OU=IT Department,DC=valdezlab,DC=local"
"""

import csv
import logging
import argparse
import subprocess
from datetime import datetime

# Logging setup
log_filename = f"ad_user_creation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

DEFAULT_PASSWORD = "Welcome1!"
DEFAULT_OU       = "OU=IT Department,DC=valdezlab,DC=local"


def load_users_from_csv(filepath):
    users = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            users.append({k: v.strip() for k, v in row.items()})
    logger.info(f"Loaded {len(users)} user(s) from '{filepath}'")
    return users


def create_user(user, ou_path):
    first      = user["FirstName"]
    last       = user["LastName"]
    username   = user["Username"]
    department = user.get("Department", "General")
    email      = user.get("Email", f"{username}@valdezlab.local")
    upn        = f"{username}@valdezlab.local"
    fullname   = f"{first} {last}"

    ps_command = (
        f"New-ADUser "
        f"-Name '{fullname}' "
        f"-GivenName '{first}' "
        f"-Surname '{last}' "
        f"-SamAccountName '{username}' "
        f"-UserPrincipalName '{upn}' "
        f"-Department '{department}' "
        f"-EmailAddress '{email}' "
        f"-AccountPassword (ConvertTo-SecureString '{DEFAULT_PASSWORD}' -AsPlainText -Force) "
        f"-ChangePasswordAtLogon $true "
        f"-Enabled $true "
        f"-Path '{ou_path}'"
    )

    try:
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            logger.info(f"[SUCCESS] Created user: {fullname}  (login: {username})")
            return True
        else:
            error = result.stderr.strip().replace("\r\n", " ")
            if "already exists" in error.lower():
                logger.warning(f"[SKIPPED] User '{username}' already exists in AD")
            else:
                logger.error(f"[FAILED]  Could not create '{username}': {error}")
            return False

    except Exception as e:
        logger.error(f"[FAILED]  Unexpected error creating '{username}': {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Bulk-create AD users from a CSV file.")
    parser.add_argument("--csv", default="users.csv", help="Path to the CSV file")
    parser.add_argument("--ou",  default=DEFAULT_OU,  help="Distinguished name of the target OU")
    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info("Active Directory Bulk User Creation Script")
    logger.info(f"Target OU : {args.ou}")
    logger.info(f"CSV file  : {args.csv}")
    logger.info("=" * 60)

    users = load_users_from_csv(args.csv)
    success_count = 0
    fail_count    = 0

    for user in users:
        ok = create_user(user, args.ou)
        if ok:
            success_count += 1
        else:
            fail_count += 1

    logger.info("=" * 60)
    logger.info(f"DONE — Created: {success_count}  |  Failed: {fail_count}")
    logger.info(f"Full log saved to: {log_filename}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()