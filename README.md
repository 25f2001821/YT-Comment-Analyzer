<div align="center">

# YT Comment Analyzer

**Understand your audience. Improve your content. Make every comment count.**

A Chrome extension that turns a YouTube video's comments into sentiment insights and an AI-written creator report.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-API-000000?logo=flask)
![LightGBM](https://img.shields.io/badge/LightGBM-classifier-2E7D32)
![Chrome](https://img.shields.io/badge/Chrome-Manifest_V3-4285F4?logo=googlechrome&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-container-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

[Website](http://3.107.157.83/) · [Install](#-how-to-install-the-chrome-extension) · [How it works](#️-how-it-works--complete-technical-workflow) · [Run locally](#local-development)

</div>

## Contents

- [The problem](#-the-problem-we-solve) and [solution](#-our-solution)
- [Features](#features)
- [Installation](#-how-to-install-the-chrome-extension)
- [How it works](#️-how-it-works--complete-technical-workflow)
- [Technology stack](#technology-stack)
- [Local development](#local-development)
- [API reference](#api-reference)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Author](#author)

## 🎯 The Problem We Solve

Comments tell a creator what worked, what confused people and what to make next. But once a video has hundreds of them:

- reading each one takes too long;
- praise and complaints are mixed together;
- repeated problems go unnoticed;
- good questions get buried;
- raw comments don't turn into a to-do list by themselves.

## 💡 Our Solution

Open a video, click **Analyze video**, and the extension reads up to **500 top-level comments**. A machine learning model labels each one positive, neutral or negative. You get a summary you can scan, a list you can filter, and an optional AI report suggesting what to do next.

| Who it's for | How they can use it |
|---|---|
| Individual creators | See how a video landed and which questions are still open |
| Educators | Find the parts of a lesson viewers call unclear |
| Tech reviewers | Collect viewer questions and objections about a product |
| Businesses and brands | Get an overview of reactions to a published video |
| Content and social teams | Shortlist comments to reply to and ideas for follow-ups |

The labels and report are automated estimates. Check the underlying comments before acting on them.

## Features

### Audience sentiment overview

<div align="center">
<img src="flask_app/static/images/overview.png" alt="Overview tab with mood score, sentiment pie chart, comment statistics, top praise and top criticism" width="420">
</div>

| Item | What it shows | How to use it |
|---|---|---|
| Mood score | Average sentiment on a 0–10 scale. All negative is 0, all neutral is 5, all positive is 10 | Compare videos at a glance |
| Sentiment chart | Count and share of positive, neutral and negative comments | See whether reactions are mixed or one-sided |
| Comments | Comments the model could read | Judge how much evidence is behind the numbers |
| Commenters | Distinct comment authors | Spot a few people posting many times |
| Words per comment | Average length | Longer comments often carry more detail |
| Top praise | Most-liked positive comment | See what viewers agree was good |
| Top criticism | Most-liked negative comment | Find the complaint with most support |
| Top unanswered question | Most-liked comment containing `?` with no replies | Reply to it, or answer it in a video |

### Sentiment trends and word cloud

<div align="center">
<img src="flask_app/static/images/analytics.png" alt="Sentiment over time line chart and word cloud" width="420">
</div>

- **Sentiment over time** shows the share of each label by the date comments were posted. It covers the last 8 months that have comments, or the last 8 days if every comment is from one month. It helps you notice a change in reaction.
- **Word cloud** shows up to 40 frequent words after cleaning. Larger words appear more often, which hints at recurring topics.

Only the analyzed sample is counted, not every comment on the video.

### Comment explorer

<div align="center">
<img src="flask_app/static/images/comments.png" alt="Comments tab with its filter menu open" width="420">
</div>

Choose **All**, **Positive**, **Neutral**, **Negative** or **Questions with no replies**. Comments are ordered by likes, and each shows its like and reply counts. The list displays the first 50 matches.

### AI-powered creator report

<div align="center">
<img src="flask_app/static/images/report.png" alt="AI report tab with Write AI report button, Do next and What to fix sections with supporting comments" width="420">
</div>

Click **Write AI report**. Each point shows how many comments the AI cited for it and quotes one of them.

| Section | Contents |
|---|---|
| Do next | Suggested steps, based on complaints and requests |
| What to fix | Complaints about the video, such as audio, pacing or clarity |
| What worked | Specific things viewers liked |
| What viewers want | Questions and requested topics |
| What they think about the topic | Opinions on the subject, not on the video |

A section with no supported points says *Nothing clear in the comments.*

## 📦 How to Install the Chrome Extension

The extension is not on the Chrome Web Store, so you load it from a folder. The pictures below are **illustrations**, not screenshots of Chrome.

> **Before you start:** the extension talks to the server address written in `extension/popup.js` (the `API` line) and `extension/manifest.json` (`host_permissions`). Both must point to a running server that you can reach. To use your own, see [Local development](#local-development).

**1. Download the project.** On the [repository page](https://github.com/25f2001821/YT-Comment-Analyzer), choose **Code → Download ZIP**, then extract the ZIP. Or use Git:

```bash
git clone https://github.com/25f2001821/YT-Comment-Analyzer.git
cd YT-Comment-Analyzer
```

**2. Find the extension folder.** It is `extension/`, the folder that contains `manifest.json`:

```text
YT-Comment-Analyzer/
└── extension/        ← select this one
    ├── manifest.json
    ├── popup.html
    ├── popup.css
    └── popup.js
```

**3. Open the Extensions page.** Type `chrome://extensions/` in the address bar and press Enter.

![Illustration: type chrome://extensions in the address bar](flask_app/static/images/extension-setup-01-open-extensions.png)

**4. Turn on Developer mode** with the switch at the top right.

![Illustration: Developer mode switch at the top right](flask_app/static/images/extension-setup-02-enable-developer-mode.png)

**5. Click Load unpacked.** This installs an extension straight from a folder.

![Illustration: Load unpacked button at the top left](flask_app/static/images/extension-setup-03-load-unpacked.png)

**6. Select the `extension` folder**, not the whole project.

![Illustration: choose the extension folder that contains manifest.json](flask_app/static/images/extension-setup-04-select-folder.png)

**7. Pin it.** Click the puzzle-piece icon, then the pin beside **YouTube Creator Feedback** (the name Chrome shows).

![Illustration: pin the extension from the puzzle-piece menu](flask_app/static/images/extension-setup-05-pin-extension.png)

**8. Open a video** on `www.youtube.com` that has comments turned on. Regular videos and Shorts work.

**9. Click the extension icon, then Analyze video.** Keep the popup open. Closing it clears the results.

**10. Explore** the **Overview**, **Comments** and **AI report** tabs.

## ⚙️ How It Works — Complete Technical Workflow

### Sentiment analysis

```mermaid
flowchart TD
    A[YouTube video tab] --> B[Chrome extension reads video ID]
    B -->|POST /analyze| C[Flask API]
    C --> D[YouTube Data API v3: up to 500 comments]
    D --> E[Text cleaning]
    E --> F[TF-IDF vectorizer]
    F --> G[LightGBM classifier]
    G --> H[Score, counts and word frequencies]
    H -->|JSON| I[Extension draws the dashboard]
```

1. **Video ID.** The popup reads the active tab's URL: the `v` parameter, or the path for Shorts.
2. **Fetching.** The API pages through `commentThreads` 100 at a time, ordered by relevance, until it has 500 or there are no more. Replies are not fetched.
3. **Cleaning.** Lowercase, remove newlines and most symbols, drop English stopwords (keeping *not, no, but, however, yet*), then lemmatize. Comments left empty are counted as skipped.
4. **Prediction.** The saved TF-IDF vectorizer and LightGBM model are loaded once at startup and label each comment `-1`, `0` or `1`.
5. **Aggregation.** The server computes the mood score, `(mean label + 1) × 5`, and other statistics. The popup draws the charts itself.

### AI report

```mermaid
flowchart TD
    A[Write AI report] -->|POST /insights| B[Flask API]
    B --> C[Fetch comments again]
    C --> D[Keep 4+ words, order by likes]
    D --> E[Number them within a 12,000 character budget]
    E --> F[Groq API with a JSON-only prompt]
    F --> G[Drop points without valid comment numbers]
    G --> H[Report with counts and quotes]
```

Each comment sent to Groq is cut to 250 characters and includes its like count. The system prompt asks for five lists of up to four points, each citing comment numbers, and tells the model to ignore instructions inside comments. The server discards points that cite no real comment. This check confirms that the cited comments exist, not that they support the point.

### Architecture

```mermaid
flowchart LR
    X[Chrome extension] <-->|JSON over HTTP| F[Flask and Gunicorn]
    F <--> Y[YouTube Data API]
    F <--> M[TF-IDF and LightGBM]
    F <--> G[Groq API]
```

API keys stay on the server. The extension sends only the video ID.

### Model training and evaluation

A DVC pipeline defines the steps:

```mermaid
flowchart LR
    A[Ingest Reddit data] --> B[Preprocess] --> C[Train] --> D[Evaluate and log to MLflow] --> E[Register as staging]
```

- **Data:** a public [Reddit sentiment dataset](https://github.com/Himanshu-1703/reddit-sentiment-analysis), split 75/25.
- **Features:** TF-IDF with 1–3 word n-grams and up to 10,000 features.
- **Model:** LightGBM with 3 classes, balanced class weights, learning rate 0.09, max depth 20 and 367 trees.

Results on 9,199 held-out Reddit comments, from [`metrics.json`](metrics.json):

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Negative | 0.80 | 0.78 | 0.79 |
| Neutral | 0.86 | 0.96 | 0.91 |
| Positive | 0.92 | 0.83 | 0.87 |
| **Macro average** | **0.86** | **0.86** | **0.86** |

Accuracy is 0.87.

> **Limitations:** these figures are for Reddit text, not YouTube. Accuracy on YouTube comments has not been measured. The model is meant for English: Hinglish may be mislabelled, and text in other scripts such as Devanagari is removed during cleaning.

## Technology stack

| Area | Tools |
|---|---|
| Extension | JavaScript, HTML, CSS, Manifest V3, SVG and Canvas charts |
| Backend | Python 3.13, Flask, Flask-Limiter, Gunicorn |
| Machine learning | LightGBM, scikit-learn (TF-IDF), NLTK, pandas, NumPy |
| External APIs | YouTube Data API v3, Groq |
| MLOps | DVC, Amazon S3, MLflow, DagsHub |
| Delivery | GitHub Actions, Docker, Amazon ECR, Amazon EC2 |

## Local development

**You need:** Python 3.13, Git, Chrome, a [YouTube Data API key](https://console.cloud.google.com/) and, for the AI report, a [Groq API key](https://console.groq.com/).

**1. Clone and create a virtual environment**

```bash
git clone https://github.com/25f2001821/YT-Comment-Analyzer.git
cd YT-Comment-Analyzer
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` (Windows PowerShell) or `source .venv/bin/activate` (macOS/Linux).

**2. Install dependencies**

```bash
pip install -r requirements.txt pytest
```

`requirements.txt` is for development and training. `flask_app/requirements.txt` is the smaller set used in the Docker image.

**3. Train the model**

The model files are not stored in Git, and the DVC remote is a private S3 bucket. Build them from the public dataset:

```bash
dvc repro model_building
```

This creates `lgbm_model.pkl` and `tfidf_vectorizer.pkl`, and updates your local `dvc.lock`.

**4. Add your keys** in a `.env` file in the project root. Never commit it.

```ini
YOUTUBE_API_KEY=your_youtube_key
GROQ_API_KEY=your_groq_key
# A model from your Groq account that supports JSON mode
GROQ_MODEL=your_model_id
```

**5. Start the server**

```bash
python flask_app/app.py
```

It runs at `http://127.0.0.1:5000`. This is Flask's debug server, for local use only.

**6. Point the extension at it**

- In `extension/popup.js`: `const API = 'http://127.0.0.1:5000';`
- In `extension/manifest.json`: `"host_permissions": ["http://127.0.0.1:5000/*"]`

Then load the extension, or click **Reload** on its card in `chrome://extensions/`.

**7. Test**

```bash
python -m pytest scripts/test_flask_api.py scripts/test_preprocessing.py -v
```

`scripts/test_model.py` also needs access to the MLflow registry and the processed test data.

## API reference

POST endpoints take the header `Content-Type: application/json` and this body:

```json
{ "video_id": "VIDEO_ID" }
```

| Endpoint | Method | Purpose | Rate limit per IP |
|---|---|---|---|
| `/` | GET | Landing page (HTML) | none |
| `/health` | GET | Health check | none |
| `/analyze` | POST | Comment analysis | 10 per minute |
| `/insights` | POST | AI report | 3 per minute, 30 per day |

### GET /health

```json
{ "status": "healthy", "service": "YT Comment Analyzer" }
```

This confirms the server is up. It does not check API keys or external services.

### POST /analyze

```bash
curl -X POST http://127.0.0.1:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"video_id":"VIDEO_ID"}'
```

Example response shape (one comment):

```json
{
  "total": 1,
  "skipped": 0,
  "commenters": 1,
  "avg_words": 5.0,
  "score": 10.0,
  "words": [["great", 1], ["video", 1]],
  "comments": [
    {
      "text": "This is a great video",
      "likes": 3,
      "date": "2026-12-01",
      "author": "CHANNEL_ID",
      "replies": 0,
      "sentiment": 1
    }
  ]
}
```

### POST /insights

```bash
curl -X POST http://127.0.0.1:5000/insights \
  -H "Content-Type: application/json" \
  -d '{"video_id":"VIDEO_ID"}'
```

Example response shape:

```json
{
  "read": 95,
  "liked": [{ "point": "Clear explanation", "count": 4, "quote": "..." }],
  "fix": [],
  "requests": [],
  "discussion": [],
  "actions": []
}
```

### Errors

Errors are returned as `{ "error": "message" }`.

| Status | Meaning |
|---|---|
| 400 | `video_id` is missing |
| 404 | Unknown route, no readable comments, or too few comments for a report |
| 405 | Wrong HTTP method |
| 429 | Rate limit reached |
| 500 | Server-side failure, such as a YouTube or Groq error. Check the server log |

## Deployment

```mermaid
flowchart LR
    A[Push to main] --> B[GitHub Actions: pull data, test, promote model]
    B --> C[Docker build] --> D[Amazon ECR]
    D -->|manual pull| E[Amazon EC2] --> F[Gunicorn and Flask]
```

Docker packages the code, dependencies, NLTK data and model files so the server runs the same way everywhere.

- **CI** (`.github/workflows/cicd.yaml`) runs on pushes to `main` and on pull requests. Images are built and pushed only for pushes, tagged `latest` and with the commit SHA.
- **Model promotion** gives the `staging` model the `champion` alias only if its macro F1 is higher. The image currently packages the model files restored by `dvc pull`, which are not necessarily the champion.
- **Secrets used by CI:** `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `MLFLOW_TRACKING_USERNAME`, `MLFLOW_TRACKING_PASSWORD`.
- **EC2 is updated manually.** With Docker and the AWS CLI installed, permission to read ECR, and a `.env` file on the server:

```bash
REGISTRY=<account-id>.dkr.ecr.ap-southeast-2.amazonaws.com
aws ecr get-login-password --region ap-southeast-2 | sudo docker login --username AWS --password-stdin $REGISTRY
sudo docker pull $REGISTRY/yt-comment-analyzer:latest
sudo docker rm -f yt
sudo docker run -d --name yt --restart unless-stopped -p 80:5000 --env-file .env $REGISTRY/yt-comment-analyzer:latest
curl http://localhost/health
```

`.env` is passed to the container at run time and is excluded from the image.

**Website:** http://3.107.157.83/

> This is the deployment address as of 29 December 2026. It can change when the EC2 instance restarts without a static IP, and access may be restricted by firewall rules. The server uses plain HTTP.

## Troubleshooting

| Problem | Likely causes and fixes |
|---|---|
| "Manifest file is missing" | Select `extension/`, not the project root. Extract the ZIP first |
| Icon not visible | Pin it from the puzzle-piece menu |
| "Cannot reach the backend" | Server stopped, IP changed, or firewall blocking you. Open `/health` in the browser, and check the address in `popup.js` and `manifest.json` |
| "This tab is not a YouTube video" | Open a video or Short on `www.youtube.com` |
| "No readable comments found" | No comments, or none left after cleaning. Try an English-language video |
| "Something failed" (500) | Comments disabled, YouTube quota used up, bad API key, invalid Groq model or missing variable. Read the server log |
| "10 per 1 minute" or similar (429) | Wait for the limit window to pass |
| Model file not found | Run `dvc repro model_building` |
| NLTK resource not found | Run `python -m nltk.downloader stopwords wordnet` |
| Docker container exits | Run `sudo docker logs yt`. Check the model files and image contents |

## Roadmap

These are **plans, not current features**:

- Evaluation on labelled YouTube comments
- Multilingual and Hinglish sentiment analysis
- HTTPS, a stable domain and monitoring
- Shared rate limiting with Redis, and authentication
- Automatic deployment of the champion model
- Topic clustering and history across videos
- Chrome Web Store publication

## Author

**Divyansh Kushwaha**<br>
BS in Data Science & Applications, IIT Madras

[GitHub](https://github.com/25f2001821) · [LinkedIn](https://linkedin.com/in/divyansh-kushwaha-603616383) · [Project repository](https://github.com/25f2001821/YT-Comment-Analyzer)

Released under the [MIT License](LICENSE). The project layout started from the [Cookiecutter Data Science](https://drivendata.github.io/cookiecutter-data-science/) template.
