"""Step 2: call Amazon Comprehend detect_sentiment on a list of tweets and
print the sentiment (+ confidence scores) for each.

By default the script ASSUMES a least-privilege IAM role (config.USE_ROLE = True)
so it runs with only comprehend:DetectSentiment. If that role isn't set up yet,
it falls back to your default credentials and says so.

Results are also saved to results/sentiment_<timestamp>.json and .csv.

Usage:  python detect_sentiment.py
"""

import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from config import REGION, ROLE_NAME, ROLE_SESSION_NAME, USE_ROLE
from tweets import TWEETS

# Make sure emoji / non-ASCII text prints on Windows consoles without crashing.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def get_comprehend_client():
    """Return a Comprehend client. If USE_ROLE, assume the least-privilege role."""
    if not USE_ROLE:
        print("Using default credentials (USE_ROLE = False).")
        return boto3.client("comprehend", region_name=REGION)

    sts = boto3.client("sts", region_name=REGION)
    account_id = sts.get_caller_identity()["Account"]
    role_arn = f"arn:aws:iam::{account_id}:role/{ROLE_NAME}"

    # New roles can take a few seconds to become assumable (IAM is eventually
    # consistent), so retry a few times before giving up.
    for attempt in range(1, 6):
        try:
            creds = sts.assume_role(
                RoleArn=role_arn, RoleSessionName=ROLE_SESSION_NAME
            )["Credentials"]
            print(f"Assumed role: {role_arn}")
            return boto3.client(
                "comprehend",
                region_name=REGION,
                aws_access_key_id=creds["AccessKeyId"],
                aws_secret_access_key=creds["SecretAccessKey"],
                aws_session_token=creds["SessionToken"],
            )
        except ClientError as err:
            code = err.response["Error"]["Code"]
            if attempt < 5 and code in ("AccessDenied", "NoSuchEntity", "MalformedPolicyDocument"):
                print(f"  role not ready yet ({code}), retrying [{attempt}/5]...")
                time.sleep(3)
                continue
            print(
                f"Could not assume {role_arn} ({code}). "
                "Falling back to default credentials. "
                "Did you run 'python setup_iam.py' first?"
            )
            return boto3.client("comprehend", region_name=REGION)


def main() -> None:
    comprehend = get_comprehend_client()
    print(f"\nAnalysing {len(TWEETS)} tweets...\n")

    results = []
    for i, tweet in enumerate(TWEETS, 1):
        resp = comprehend.detect_sentiment(Text=tweet, LanguageCode="en")
        sentiment = resp["Sentiment"]
        scores = resp["SentimentScore"]
        results.append(
            {
                "tweet": tweet,
                "sentiment": sentiment,
                "scores": {k: round(v, 4) for k, v in scores.items()},
            }
        )
        print(f"[{i}] {sentiment}")
        print(f"    tweet : {tweet}")
        print(
            f"    scores: Positive={scores['Positive']:.1%}  "
            f"Negative={scores['Negative']:.1%}  "
            f"Neutral={scores['Neutral']:.1%}  "
            f"Mixed={scores['Mixed']:.1%}\n"
        )

    # --- save results (JSON + CSV) ---
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(exist_ok=True)

    json_path = out_dir / f"sentiment_{stamp}.json"
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    csv_path = out_dir / f"sentiment_{stamp}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["tweet", "sentiment", "positive", "negative", "neutral", "mixed"]
        )
        for r in results:
            s = r["scores"]
            writer.writerow(
                [r["tweet"], r["sentiment"], s["Positive"], s["Negative"], s["Neutral"], s["Mixed"]]
            )

    print(f"Saved: {json_path}")
    print(f"Saved: {csv_path}")


if __name__ == "__main__":
    main()
