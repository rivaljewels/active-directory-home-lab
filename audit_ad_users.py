"""
audit_ad_users.py
-----------------
Pulls all Active Directory users and exports a CSV audit report.
Also prints a summary table broken down by department.

Requirements:
    pip install pyad pandas tabulate

Usage:
    python audit_ad_users.py --ou "OU=IT Department,DC=valdezlab,DC=local"
"""

import csv
import logging
import argparse
from datetime import datetime

try:
    import pyad.adquery as adquery
    AD_AVAILABLE = True
except ImportError:
    AD_AVAILABLE = False
    print("[WARNING] pyad not found. Running in DEMO mode with sample data.")

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")

# Sample data used when AD is not available (demo / development mode)
DEMO_USERS = [
    {"Username": "jsmith",   "DisplayName": "John Smith",    "Department": "IT Support",    "Email": "jsmith@valdezlab.local",   "Enabled": True},
    {"Username": "mjones",   "DisplayName": "Maria Jones",   "Department": "IT Support",    "Email": "mjones@valdezlab.local",   "Enabled": True},
    {"Username": "bwilson",  "DisplayName": "Bob Wilson",    "Department": "HR",            "Email": "bwilson@valdezlab.local",  "Enabled": False},
    {"Username": "ataylor",  "DisplayName": "Amy Taylor",    "Department": "Finance",       "Email": "ataylor@valdezlab.local",  "Enabled": True},
    {"Username": "clee",     "DisplayName": "Chris Lee",     "Department": "IT Support",    "Email": "clee@valdezlab.local",     "Enabled": True},
    {"Username": "dgarcia",  "DisplayName": "Diana Garcia",  "Department": "HR",            "Email": "dgarcia@valdezlab.local",  "Enabled": True},
    {"Username": "emartinez","DisplayName": "Eric Martinez", "Department": "Finance",       "Email": "emartinez@valdezlab.local","Enabled": False},
]


def query_ad_users(ou_path):
    """Query all users from the specified OU and return a list of dicts."""
    q = adquery.ADQuery()
    q.execute_query(
        attributes=["sAMAccountName", "displayName", "department", "mail", "userAccountControl"],
        where_clause="objectClass = 'user'",
        base_dn=ou_path
    )
    users = []
    for row in q.get_results():
        # userAccountControl flag 2 means account is disabled
        enabled = not bool(row.get("userAccountControl", 0) & 2)
        users.append({
            "Username":    row.get("sAMAccountName", ""),
            "DisplayName": row.get("displayName", ""),
            "Department":  row.get("department", "Unknown"),
            "Email":       row.get("mail", ""),
            "Enabled":     enabled,
        })
    return users


def export_to_csv(users, output_file):
    """Write the user list to a CSV file."""
    fieldnames = ["Username", "DisplayName", "Department", "Email", "Enabled"]
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(users)
    logger.info(f"Audit report saved to: {output_file}")


def print_summary(users):
    """Print a department breakdown summary to the console."""
    dept_counts = {}
    enabled_counts = {}

    for u in users:
        dept = u.get("Department") or "Unknown"
        dept_counts[dept]   = dept_counts.get(dept, 0) + 1
        if u.get("Enabled"):
            enabled_counts[dept] = enabled_counts.get(dept, 0) + 1

    print("\n" + "=" * 50)
    print("  ACTIVE DIRECTORY USER AUDIT SUMMARY")
    print("=" * 50)
    print(f"  Total users found : {len(users)}")
    print(f"  Enabled accounts  : {sum(1 for u in users if u.get('Enabled'))}")
    print(f"  Disabled accounts : {sum(1 for u in users if not u.get('Enabled'))}")
    print("-" * 50)
    print(f"  {'Department':<25} {'Total':>6}  {'Enabled':>8}")
    print("-" * 50)
    for dept, total in sorted(dept_counts.items(), key=lambda x: x[0] or ""):
        enabled = enabled_counts.get(dept, 0)
        print(f"  {dept:<25} {total:>6}  {enabled:>8}")
    print("=" * 50 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Audit AD users and export a CSV report.")
    parser.add_argument("--ou", default="OU=IT Department,DC=valdezlab,DC=local",
                        help="Distinguished name of the OU to audit")
    args = parser.parse_args()

    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"ad_audit_report_{timestamp}.csv"

    logger.info("Starting AD user audit...")

    if AD_AVAILABLE:
        users = query_ad_users(args.ou)
    else:
        logger.info("Using demo data (pyad not available).")
        users = DEMO_USERS

    logger.info(f"Found {len(users)} user(s).")
    export_to_csv(users, output_file)
    print_summary(users)


if __name__ == "__main__":
    main()
