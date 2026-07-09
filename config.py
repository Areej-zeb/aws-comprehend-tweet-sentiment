"""Shared settings for the Comprehend sentiment-analysis task."""

# Amazon Comprehend region (detect_sentiment is available in us-east-1).
REGION = "us-east-1"

# --- IAM (least-privilege demonstration) ---
# A dedicated role + policy are created so the sentiment script runs with ONLY
# the permission it needs (comprehend:DetectSentiment) instead of full admin.
ROLE_NAME = "comprehend-sentiment-role"
POLICY_NAME = "ComprehendDetectSentimentPolicy"
ROLE_SESSION_NAME = "sentiment-session"

# If True, detect_sentiment.py assumes ROLE_NAME (via STS) before calling
# Comprehend. If assumption fails (e.g. you skipped setup_iam.py), it falls
# back to your default credentials and prints a note.
USE_ROLE = True
