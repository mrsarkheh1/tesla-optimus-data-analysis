# Tesla Optimus Reddit Metaphor Analysis

**Academic Research Project**: Automated data analysis tool for analyzing Reddit discussions about Tesla's Optimus humanoid robot across multiple subreddits.

---

## 📋 Overview

This repository contains the data processing pipeline and analysis for a research study examining how Reddit users conceptualize Tesla's Optimus humanoid robot through metaphorical language. This project identifies user-generated metaphors that deviate from Tesla's official marketing baseline.


---

## 🔬 Methodology

This project uses **Metaphor Analysis** based on the "Metaphor Hacking" methodology, analyzing ~3,500 Reddit posts and comments to identify five categories of metaphorical framing:

1. **Social/Emotional**
2. **Service/Labor**
3. **Control/Power**
4. **Magical/Abstract**
5. **Biological/Animate**

The analysis uses Google's Gemini 2.5 Pro via Vertex AI Batch Processing for scalable, cost-effective qualitative coding.

For detailed methodology, see [METHODOLOGY.md](METHODOLOGY.md).

---

## 📊 Dataset

**Input Data**: `optimus_reddit_COMPLETE_20260101_003708.csv`
- **Source**: Reddit (multiple subreddits)
- **Date Range**: Various (scraped January 1, 2026)
- **Records**: 3,505 posts and comments
- **Search Terms**: "optimus", "tesla robot", etc.

To access the repository for the data collection script, refer to this link: https://github.com/mrsarkheh1/optimus-reddit-scraper

**Output Data**: `optimus_metaphor_analysis.csv`
- Identified metaphors with categories, quotes, and sentiment analysis
- Linked to original Reddit metadata (author, subreddit, score, etc.)

**Sample Outputs**: See `sample_outputs/` directory for examples

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **Google Cloud Platform Account** with:
   - Vertex AI API enabled
   - Cloud Storage bucket created
   - Service account with appropriate permissions

### Installation

```bash
# Clone the repository
git clone https://github.com/mrsarkheh1/reddit_comments_analysis.git
cd reddit_comments_analysis

# Install dependencies
pip install -r requirements.txt
```

### Configuration

**IMPORTANT**: Before running Step 2, you need to configure your GCP credentials.

1. **Authenticate with Google Cloud**:
```bash
gcloud auth application-default login
```

2. **Edit `step2.py`** and update these lines with your GCP project details:
```python
PROJECT_ID = "YOUR_PROJECT_ID"        # ← Replace with your GCP project ID
BUCKET_NAME = "YOUR_BUCKET_NAME"      # ← Replace with your GCS bucket name
```

**How to find these values**:
- **Project ID**: Go to [GCP Console](https://console.cloud.google.com) → Select your project → Copy the Project ID
- **Bucket Name**: Go to [Cloud Storage](https://console.cloud.google.com/storage) → Create a bucket or use existing one

---

## 📝 Usage

### Step 1: Convert CSV to JSONL

Prepares Reddit data for batch processing with embedded analysis prompts.

```bash
python step1.py
```

**Output**: `optimus_metaphor_input.jsonl` (~3,505 records)

### Step 2: Upload & Process via Vertex AI

**Before running**: Make sure you've edited `step2.py` with your GCP credentials (see Configuration section above).

```bash
python step2.py
```

**This script will**:
1. Upload JSONL to Cloud Storage
2. Submit batch prediction job to Vertex AI
3. Monitor progress (checks every 5 minutes)
4. Save job info to `batch_job_info.txt`

**Note**: Once the job is created, you can close the window - the processing happens in the cloud. To check progress:
- Go to [GCP Console](https://console.cloud.google.com) → Vertex AI → Batch Predictions

**Duration**: Varies by model load (typically several hours for 3,500 records)

### Step 3: Parse Results

After the batch job completes, download results and parse them.

**First, download the results from GCS**:
```bash
# The output path will be in batch_job_complete.txt
gsutil -m cp -r gs://your-bucket-name/batch-output/* .
```

**Then, update `step3.py`** with the downloaded filename:
```python
RESULTS_JSONL = "batch-output_prediction-model-2026-01-01T17_33_07.527896Z_predictions.jsonl"  # ← Update this
```

**Finally, run the parser**:
```bash
python step3.py
```

**Output**: `optimus_metaphor_analysis.csv` with metaphor annotations

---

## 🔍 Understanding the Output

The output CSV (`optimus_metaphor_analysis.csv`) contains:

| Column | Description |
|--------|-------------|
| `row_number` | Original CSV row number |
| `metaphor_category` | Category (Social/Emotional, Service/Labor, etc.) |
| `specific_phrase` | The metaphorical phrase identified |
| `context_quote` | Quote from Reddit post showing usage |
| `implied_role` | Interpreted role assignment |
| `sentiment` | Positive/Negative/Neutral |
| `type` | Post or comment |
| `subreddit` | Source subreddit |
| `title` | Post title |
| `text` | Comment/post text |
| `author` | Reddit username |
| `score` | Reddit score/upvotes |
| `url` | Link to original post |

**Note**: Multiple metaphors in one post create multiple rows.

---

## 🔐 Privacy & Ethics

- All Reddit data is **publicly available** user-generated content
- No private messages or restricted content
- Usernames are preserved for academic citation but can be anonymized if needed
- Complies with Reddit's Terms of Service for research purposes

If you use this dataset for publication, please consider Reddit's guidelines and your institution's IRB requirements.

---

## 📚 Citation

If you use this dataset or methodology in your research, please cite:

```bibtex
@misc{optimus_metaphor_analysis_2026,
  title={Tesla Optimus Reddit Metaphor Analysis: Applying Metaphor Hacking Methodology to Home AI},
  author={Mohammad Reza Sarkheh},
  year={2026},
  howpublished={\url{https://github.com/mrsarkheh1/reddit_comments_analysis}},
}
```

---

## 🤝 Contributing

This is an academic research project. If you find issues or have suggestions:
- Open an issue for bugs or questions
- Submit a pull request for improvements
- Contact me@mrsarkheh.com for research collaboration

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

**Dataset License**: Reddit data subject to Reddit's Terms of Service. Use for academic research purposes only.

---

## 📞 Contact

For questions about this research:
- **Researcher**: Mohammad Reza Sarkheh
- **Institution**: University of Ottawa (uOttawa)
- **Email**: me@mrsarkheh.com
- **GitHub**: [@mrsarkheh1](https://github.com/mrsarkheh1)

---

**Last Updated**: January 2026
