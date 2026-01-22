# Sample Outputs

This directory contains example outputs from the metaphor analysis pipeline.

## Files

### `sample_metaphors.csv`
A small sample of identified metaphors showing the output format. Includes:
- Various metaphor categories
- Context quotes from Reddit posts
- Sentiment analysis
- Original Reddit metadata

### About the Samples

These are **real examples** from the analysis, selected to demonstrate:
1. Different metaphor categories (Social/Emotional, Service/Labor, etc.)
2. Various sentiment types (Positive, Negative, Neutral)
3. Different subreddit sources
4. Range of engagement levels (score/upvotes)

### Privacy Note

All data is from public Reddit posts. Usernames are preserved as posted publicly on Reddit, but can be anonymized for publications if needed.

## Expected Output Format

The main output CSV (`optimus_metaphor_analysis.csv`) will have these columns:

| Column | Description | Example |
|--------|-------------|---------|
| `row_number` | Original CSV row ID | 42 |
| `metaphor_category` | Type of metaphor | "Social/Emotional" |
| `specific_phrase` | Exact phrase used | "robot companion" |
| `context_quote` | Quote showing usage | "I can't wait to have a robot companion..." |
| `implied_role` | Interpreted role | "Peer-level companionship" |
| `sentiment` | Emotional tone | "Positive" |
| `type` | Post or comment | "post" |
| `subreddit` | Source subreddit | "r/teslamotors" |
| `title` | Post title | "Optimus demonstration..." |
| `text` | Full post/comment text | "..." |
| `author` | Reddit username | "user123" |
| `score` | Upvotes/score | 1234 |
| `url` | Reddit URL | "https://reddit.com/..." |


See main analysis CSV for complete results.
