# Sentiment Analysis with Amazon Comprehend

**Author:** Areej Zeb
**Date:** 2026-07-10

---

## How to read this document

This is a visual, step-by-step record of how the Comprehend sentiment-analysis
task was carried out.

> **Note on tooling:** the task was **implemented and run using the AWS CLI /
> Boto3 in the terminal** (Python scripts). The **terminal screenshots** show
> each step *executing*, and the **AWS Console screenshots** show the resulting
> resources (the IAM role, its least-privilege policy, and Comprehend) so the
> outcome of each step can be **visually verified in the console**.

---

## Step 1: Sign in to the sandbox (AWS access portal)

- Log in to the AWS access portal and open the **AdministratorAccess** role on
  the account.
- **What this step does:** gives you access to the sandbox AWS account.
- **Why it's needed:** Comprehend, IAM, and STS all live inside this account

---

## Step 2: Get temporary credentials for the CLI

![Step 2 — Access keys dialog](screenshots/image1.png)

- **What the screenshot shows:** the **"Get credentials"** dialog (click *Access
  keys* next to AdministratorAccess), with **Option 1 — Set AWS environment
  variables** and the **PowerShell** tab selected.
- **What this step does:** provides short-lived `AWS_ACCESS_KEY_ID`,
  `AWS_SECRET_ACCESS_KEY`, and `AWS_SESSION_TOKEN` values.
- **Why it's needed:** the admin credentials let us **create** the IAM role and
  **assume** it. Since the sandbox uses SSO (IAM Identity Center), we copy
  temporary keys instead of creating permanent ones.

---

## Step 3: Load credentials & confirm the environment on CLI

- Paste the three `$Env:AWS_...` lines into PowerShell, then run
  `python --version` and `pip show boto3` to confirm the tools are installed.
- **What this step does:** authenticates *this* terminal session and verifies
  Python 3.10 + Boto3 are ready.
- **Why it's needed:** without valid credentials in the session, every AWS call
  fails with `Unable to locate credentials`; without Boto3, the scripts can't run.

---

## Step 4: Create the least-privilege IAM role

![Step 4 — Running setup_iam.py](screenshots/image2.png)

- **What the screenshot shows:** running `python setup_iam.py`, with output
  `Created policy: ComprehendDetectSentimentPolicy`, `Created role:
  comprehend-sentiment-role`, `Attached ... -> ...`, and the printed **Role ARN**.
- **What this step does:** creates an IAM policy that allows **only**
  `comprehend:DetectSentiment`, creates a role, and attaches the policy to it.
- **Why it's needed:** it sets up the **least-privilege** identity the script
  will run under, instead of using full admin permissions.

---

## Step 5: Verify the role exists (IAM console)

![Step 5 — Role in IAM console](screenshots/image3.png)

- **What the screenshot shows:** **IAM → Roles**, with **comprehend-sentiment-role**
  in the list (or its summary page showing the ARN).
- **What this step does:** confirms in the GUI that the role the CLI created is
  really there.
- **Why it's needed:** visual proof that the IAM identity was set up in the
  account.

---

## Step 6: Verify the least-privilege policy (IAM console)

![Step 6 — Policy JSON in IAM console](screenshots/image4.png)

- **What the screenshot shows:** the role's **Permissions** tab → the
  **ComprehendDetectSentimentPolicy** JSON, showing the single allowed action
  `comprehend:DetectSentiment`.
- **What this step does:** confirms the role can do *only* that one thing.
- **Why it's needed:** this is the **proof of least privilege**.

---

## Step 7: Run sentiment detection (assume role + analyse)

![Step 7 — Running detect_sentiment.py](screenshots/image5.png)

- **What the screenshot shows:** running `python detect_sentiment.py`, with the
  `Assumed role: arn:aws:iam::...:role/comprehend-sentiment-role` line at the top,
  followed by each tweet's **sentiment + confidence scores** and the two `Saved:`
  lines.
- **What this step does:** assumes the least-privilege role via STS, then calls
  `detect_sentiment` on each tweet and saves the results.
- **Why it's needed:** this is the **core of the task**, it produces the
  sentiment for each tweet, and the "Assumed role" line proves it ran under the
  scoped role, not admin.

---

## Step 8 — See Comprehend working in the console

![Step 8 — Comprehend real-time analysis](screenshots/image6.png)

- **What the screenshot shows:** **Amazon Comprehend → Real-time analysis**, with
  one tweet pasted into the input box and the detected **Sentiment** + score
  breakdown shown in the results panel.
- **What this step does:** demonstrates the same service the script uses, in the
  GUI, on one example tweet.
- **Why it's needed:** gives a clear visual of *what Comprehend actually does*
  and confirms the script's results match the console's.

---

## Step 9 — Review the saved results

![Step 9 — Results JSON/CSV content](screenshots/image7.png)

- **What the screenshot shows:** the `sentiment_<timestamp>.csv` opened in Excel
  (or the JSON), with the tweet, sentiment, and four score columns visible.
- **What this step does:** shows the actual detected data (e.g. `POSITIVE`,
  `MIXED`).

---
