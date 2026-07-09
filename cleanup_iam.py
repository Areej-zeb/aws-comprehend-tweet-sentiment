"""Optional: delete the IAM role + policy created by setup_iam.py, so the
sandbox is left clean.

Usage:  python cleanup_iam.py
"""

import boto3
from botocore.exceptions import ClientError

from config import POLICY_NAME, REGION, ROLE_NAME

iam = boto3.client("iam")
sts = boto3.client("sts", region_name=REGION)


def main() -> None:
    account_id = sts.get_caller_identity()["Account"]
    policy_arn = f"arn:aws:iam::{account_id}:policy/{POLICY_NAME}"

    # The policy must be detached from the role before either can be deleted.
    try:
        iam.detach_role_policy(RoleName=ROLE_NAME, PolicyArn=policy_arn)
        print(f"Detached {POLICY_NAME} from {ROLE_NAME}")
    except ClientError as err:
        print(f"  detach skipped: {err.response['Error']['Code']}")

    try:
        iam.delete_role(RoleName=ROLE_NAME)
        print(f"Deleted role: {ROLE_NAME}")
    except ClientError as err:
        print(f"  role delete skipped: {err.response['Error']['Code']}")

    try:
        iam.delete_policy(PolicyArn=policy_arn)
        print(f"Deleted policy: {POLICY_NAME}")
    except ClientError as err:
        print(f"  policy delete skipped: {err.response['Error']['Code']}")

    print("Cleanup done.")


if __name__ == "__main__":
    main()
