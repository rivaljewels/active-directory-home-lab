"""
create_ad_users.py
------------------
Bulk-creates Active Directory users from a CSV file using the pyad library.
Designed to run ON the Windows Server Domain Controller VM.

Requirements:
    pip install pyad
    Must be run as a Domain Admin user on the DC.

Usage:
    python create_ad_users.py --csv users.csv --ou "OU=IT Department,DC=valdezlab,DC=local"
"""

import csv
import logging
import argparse
from datetime import datetime

# Try to import pyad (only works on Windows with AD access)
try:
    import pyad.aduser as aduser
    import pyad.adcontainer as adcontainer
    import pyad.pyadexceptions as pyadexceptions
    AD_AVAILABLE = True
except ImportError:
    AD_AVAILABLE = False
    print("[WARNING] pyad not found. Running in DEMO mode — no users will be created.")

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
    """Read user records from CSV.
    Expected columns: FirstName, LastName, Username, Department, Email
    """
    users = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            users.append({k: v.strip() for k, v in row.items()})
    logger.info(f"Loaded {len(users)} user(s) from '{filepath}'")
    return users


def create_user(user, ou_path):
    """
    Creates a single AD user inside the specified OU.
    Returns True on success, False on failure.
    """
    username   = user["Username"]
    first      = user["FirstName"]
    last       = user["LastName"]
    department = user.get("Department", "General")
    email      = user.get("Email", f"{username}@valdezlab.local")

    if not AD_AVAILABLE:
        # Demo mode: log what would happen without connecting to AD
        logger.info(f"[DEMO] Would create: {first} {last}  |  Login: {username}  |  Dept: {department}")
        return True

    try:
        ou = adcontainer.ADContainer.from_dn(ou_path)
        new_user = aduser.ADUser.create(
            username,
            ou,
            password=DEFAULT_PASSWORD,
            optional_attributes={
                "givenName":         first,
                "sn":                last,
                "displayName":       f"{first} {last}",
                "department":        department,
                "mail":              email,
                "userPrincipalName": f"{username}@valdezlab.local",
            }
        )
        new_user.force_pwd_change_on_login()  # Require password change at first login
        new_user.enable()                     # Accounts are disabled by default in pyad

        logger.info(f"[SUCCESS] Created user: {first} {last}  (login: {username})")
        return True

    except pyadexceptions.invalidResults as e:
        logger.error(f"[FAILED]  User '{username}' already exists or invalid data: {e}")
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
