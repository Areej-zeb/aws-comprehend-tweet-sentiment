# Sentiment Analysis of Tweets with Amazon Comprehend

**Author:** Areej Zeb
**Date:** 2026-07-10

---

## 1. Objective

Write a Python + Boto3 script to call Amazon Comprehend's `detect_sentiment` API
on a set of tweets and print the sentiment (POSITIVE / NEGATIVE / NEUTRAL /
MIXED) for each. The script is run under a **least-privilege IAM role** it
assumes before making the call.

## 2. Logic of the task

At a high level the task takes some **text**, sends it to a service that can
**understand language**, and **reports** the sentiment back.

- Provide a list of tweets in the script.
- For each tweet, ask **Amazon Comprehend** "what is the sentiment of this text?"
  It replies with a **sentiment label** and four **confidence scores**
  (Positive, Negative, Neutral, Mixed) that add up to ~1.
- Print each result and save them to JSON/CSV.

Layered on top of this is a **security best practice**: instead of calling
Comprehend with full administrator credentials, the script first **assumes a
role that is allowed to do only one thing**, `comprehend:DetectSentiment`. So
the analysis runs with the minimum permission it needs.

The pipeline is: **provide text → assume a least-privilege role → analyse
sentiment → print & store.**

**Data flow:**

```
tweets.py ──► STS AssumeRole (comprehend-sentiment-role) ──► Comprehend detect_sentiment
                                                                     │
                              results/*.json + results/*.csv  ◄──────┘
```

## 3. AWS services used, and what each one does

**Amazon Comprehend**
A managed natural-language-processing (NLP) service. Its `detect_sentiment`
operation reads a piece of text and returns the overall sentiment plus a
confidence score for each of the four categories. We never train or manage a
model — it is a ready-made API call.

**AWS IAM (Identity and Access Management)**
Holds the **policy** (what is allowed) and the **role** (an identity that carries
that policy). Here we create a policy that allows only `comprehend:DetectSentiment`
and a role that uses it.

**AWS STS (Security Token Service)**
Issues short-lived credentials. The script calls `sts:AssumeRole` to "become" the
least-privilege role and receives temporary keys scoped to just that permission.

**Boto3**
The AWS SDK for Python — the glue that lets the script talk to STS and Comprehend
(`boto3.client("sts")`, `boto3.client("comprehend")`).

## 4. Project structure

| File | Purpose |
|---|---|
| `tweets.py` | The sample tweets to analyse. |
| `config.py` | Region, IAM role/policy names, and a `USE_ROLE` toggle. |
| `setup_iam.py` | Creates the least-privilege IAM policy + role. |
| `detect_sentiment.py` | Assumes the role, calls `detect_sentiment`, prints + saves. |
| `cleanup_iam.py` | Deletes the role + policy when finished. |

## 5. The IAM role and least privilege

For a script run manually with your own admin credentials, a role is **not
strictly required**. It is included here to demonstrate the standard AWS best
practice of **least privilege**, granting only the permission the task actually
uses.

- **The policy** allows a single action:

  ```json
  {
    "Effect": "Allow",
    "Action": ["comprehend:DetectSentiment"],
    "Resource": "*"
  }
  ```

- **The role** carries that policy, and its trust policy lets principals in this
  account assume it.
- **The script assumes the role** via STS and builds the Comprehend client from
  the role's temporary credentials, so the `detect_sentiment` call runs with
  *only* that one permission, not full admin.

Because a freshly created role takes a few seconds to propagate through IAM, the
script retries the `AssumeRole` call a few times before falling back to default
credentials.

## 6. The workflow, step by step

### Step 0: Environment & credentials
- **Python 3.10** with `boto3`.
- Temporary credentials for the sandbox's `AdministratorAccess` role are loaded
  into the PowerShell session as environment variables. These admin credentials
  are what allow us to *create* the IAM role and *assume* it.

### Step 1: Central configuration (`config.py`)
Holds the region, the role/policy names, and `USE_ROLE`:

```python
REGION      = "us-east-1"
ROLE_NAME   = "comprehend-sentiment-role"
POLICY_NAME = "ComprehendDetectSentimentPolicy"
USE_ROLE    = True  
```

### Step 2: Create the least-privilege role (`setup_iam.py`)
Creates the policy (DetectSentiment only), creates the role, and attaches the
policy to it. Safe to re-run, existing resources are reused.

### Step 3: Detect sentiment (`detect_sentiment.py`)
1. **Assume the role** via STS to get temporary, scoped credentials.
2. **Call Comprehend** on each tweet:

   ```python
   resp = comprehend.detect_sentiment(Text=tweet, LanguageCode="en")
   sentiment = resp["Sentiment"]          # POSITIVE / NEGATIVE / NEUTRAL / MIXED
   scores    = resp["SentimentScore"]     # {Positive, Negative, Neutral, Mixed}
   ```
3. **Print** each tweet's sentiment + scores.
4. **Save** the results to `results/sentiment_<timestamp>.json` and `.csv`.

### Step 4: Cleanup (`cleanup_iam.py`)
Detaches the policy and deletes the role and policy so the sandbox is left clean.

## 7. Input tweets

Six tweets were chosen as a deliberate mix so all four sentiment categories
appear in the output:

| Tweet | Expected |
|---|---|
| "I absolutely love the new update, it makes everything so much faster!" | Positive |
| "Worst customer service ever. I waited two hours and nobody helped me." | Negative |
| "The package arrived today and was left at the front desk." | Neutral (factual) |
| "The screen is gorgeous but the battery life is honestly terrible." | Mixed |
| "Can't wait for the weekend, this week has been amazing!" | Positive |
| "Not sure how I feel about the new layout yet." | Neutral/uncertain |

## 8. Results

The script analysed all six tweets successfully. Scores shown as %:

| Tweet (short) | Sentiment | Positive | Negative | Neutral | Mixed |
|---|---|---|---|---|---|
| "...love the new update..." | **POSITIVE** | 100.0 | 0.0 | 0.0 | 0.0 |
| "Worst customer service ever..." | **NEGATIVE** | 0.0 | 100.0 | 0.0 | 0.0 |
| "The package arrived today..." | **NEUTRAL** | 26.6 | 13.6 | 59.1 | 0.7 |
| "...gorgeous but battery... terrible." | **MIXED** | 0.0 | 0.2 | 0.0 | 99.7 |
| "Can't wait for the weekend..." | **POSITIVE** | 99.9 | 0.0 | 0.1 | 0.0 |
| "Not sure how I feel about the new layout yet." | **NEGATIVE** | 1.0 | 56.1 | 33.6 | 9.4 |

**Reading the results:**
- The clear-cut tweets score ~100%, Comprehend is very confident.
- The **MIXED** result on "gorgeous screen *but* terrible battery" is the
  interesting one: Comprehend detects the positive *and* negative signals in the
  same sentence and labels it Mixed at 99.7%.
- The last tweet, "Not sure how I feel...", is a genuinely **borderline** case:
  it came back NEGATIVE but at only **56.1%**, with 33.6% Neutral. This shows why
  the **confidence scores matter**, a low top score signals an ambiguous
  sentence, not a firm verdict.

## 9. Where results are stored

Each run writes a timestamped result set:

1. `results/sentiment_<timestamp>.json` full detail (all four scores per tweet).
2. `results/sentiment_<timestamp>.csv` flat table (opens in Excel).

## 10. Cleanup

`python cleanup_iam.py` deletes the role and policy so nothing lingers in the
account.

## 11. Key takeaways

- Comprehend returns a **label plus four confidence scores**, the scores reveal
  how certain (or borderline) each classification is.
- **MIXED** is a real category: text can carry positive and negative signals at
  once.
- The task follows a **least-privilege** pattern: the analysis runs under a role
  that can do *only* `comprehend:DetectSentiment`.
