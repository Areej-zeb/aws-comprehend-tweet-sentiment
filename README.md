# Sentiment Analysis of Tweets with Amazon Comprehend

Use a Python + Boto3 script to call Amazon Comprehend's `detect_sentiment` API
on a set of tweets and print the sentiment (POSITIVE / NEGATIVE / NEUTRAL /
MIXED) plus the confidence scores. Runs under a **least-privilege IAM role**
that the script assumes before calling Comprehend.

## Project layout

```
comprehend-sentiment/
├── tweets.py            # the sample tweets to analyse
├── config.py            # region + IAM role/policy names + USE_ROLE flag
├── setup_iam.py         # Step 1: create least-privilege role + policy
├── detect_sentiment.py  # Step 2: assume role, run detect_sentiment, print + save
├── cleanup_iam.py       # Optional: delete the role + policy when done
├── requirements.txt     # boto3
└── results/             # JSON + CSV output lands here after you run the script
```

## Prerequisites

- Python 3.10 and `boto3` (`pip install boto3 --user`).
- Temporary AWS credentials from the access portal (AdministratorAccess role)
  loaded into the PowerShell session as environment variables

## The IAM role (why it's here)

For a script you run manually with your own admin credentials, a role is not
strictly required. It is included to demonstrate **least privilege** — the
standard AWS best practice:

- `setup_iam.py` creates a policy that allows **only** `comprehend:DetectSentiment`
  and a role that carries it.
- `detect_sentiment.py` **assumes that role** (via STS) and calls Comprehend with
  the role's temporary credentials — so the actual API call runs with the minimum
  permission needed, not full admin.

If you don't want the role, set `USE_ROLE = False` in `config.py` and the script
runs with your default credentials instead.

## Step 1: Create the least-privilege role

```powershell
cd C:\Users\LENOVO\Desktop\week1\comprehend-sentiment
python setup_iam.py
```

Creates `ComprehendDetectSentimentPolicy` + `comprehend-sentiment-role` and
prints the role ARN.

## Step 2: Detect sentiment

```powershell
python detect_sentiment.py
```

What it does:

- Assumes `comprehend-sentiment-role` (unless `USE_ROLE = False`).
- Calls `comprehend.detect_sentiment(Text=..., LanguageCode="en")` on each tweet.
- Prints the sentiment + scores for each tweet.
- Saves `results/sentiment_<timestamp>.json` and `.csv`.

Example output:

```
Assumed role: arn:aws:iam::481719141347:role/comprehend-sentiment-role

[1] POSITIVE
    tweet : I absolutely love the new update, it makes everything so much faster!
    scores: Positive=99.8%  Negative=0.0%  Neutral=0.1%  Mixed=0.0%

[2] NEGATIVE
    tweet : Worst customer service ever. I waited two hours and nobody helped me.
    scores: Positive=0.1%  Negative=98.9%  Neutral=0.9%  Mixed=0.1%
```

## Understanding the output

- **Sentiment** — Comprehend's overall verdict: `POSITIVE`, `NEGATIVE`,
  `NEUTRAL`, or `MIXED`.
- **SentimentScore** — four probabilities (0–1) that sum to ~1; the highest one
  is the chosen sentiment. `MIXED` means the text carries both positive and
  negative signals (e.g. "gorgeous screen but terrible battery").