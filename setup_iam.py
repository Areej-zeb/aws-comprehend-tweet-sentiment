"""Step 1 (optional but recommended): create the least-privilege IAM role +
policy that the sentiment script assumes.

Creates:
  - customer-managed policy  ComprehendDetectSentimentPolicy  (DetectSentiment only)
  - role                     comprehend-sentiment-role        (trusts this account)
and attaches the policy to the role.

Safe to re-run: an existing role/policy is reused, not duplicated.

Usage:  python setup_iam.py
"""

import json

import boto3

from config import POLICY_NAME, REGION, ROLE_NAME

iam = boto3.client("iam")
sts = boto3.client("sts", region_name=REGION)

# Least-privilege: the ONLY action this task needs.
PERMISSION_POLICY = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "ComprehendDetectSentiment",
            "Effect": "Allow",
            "Action": ["comprehend:DetectSentiment"],
            "Resource": "*",
        }
    ],
}


def trust_policy(account_id: str) -> dict:
    """Allow any principal in THIS account (with sts:AssumeRole) to assume the role."""
    return {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"AWS": f"arn:aws:iam::{account_id}:root"},
                "Action": "sts:AssumeRole",
            }
        ],
    }


def ensure_policy(account_id: str) -> str:
    policy_arn = f"arn:aws:iam::{account_id}:policy/{POLICY_NAME}"
    try:
        iam.create_policy(
            PolicyName=POLICY_NAME,
            PolicyDocument=json.dumps(PERMISSION_POLICY),
            Description="Least-privilege: Comprehend DetectSentiment only.",
        )
        print(f"Created policy: {POLICY_NAME}")
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"Policy already exists: {POLICY_NAME}")
    return policy_arn


def ensure_role(account_id: str) -> None:
    try:
        iam.create_role(
            RoleName=ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(trust_policy(account_id)),
            Description="Assumed by the Comprehend sentiment script (least privilege).",
        )
        print(f"Created role: {ROLE_NAME}")
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"Role already exists: {ROLE_NAME}")


def main() -> None:
    account_id = sts.get_caller_identity()["Account"]
    policy_arn = ensure_policy(account_id)
    ensure_role(account_id)
    iam.attach_role_policy(RoleName=ROLE_NAME, PolicyArn=policy_arn)
    print(f"Attached {POLICY_NAME} -> {ROLE_NAME}")
    print(f"\nRole ARN: arn:aws:iam::{account_id}:role/{ROLE_NAME}")
    print("Done. Next step:  python detect_sentiment.py")


if __name__ == "__main__":
    main()
