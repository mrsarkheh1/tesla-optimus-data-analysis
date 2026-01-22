#!/usr/bin/env python3
"""
STEP 3: Batch Results Parser - Tesla Optimus Reddit Data

Converts Vertex AI batch output JSONL to final metaphor analysis CSV.
This script:
1. Loads the original Reddit CSV
2. Parses the batch prediction results (JSONL)
3. Extracts identified metaphors
4. Merges metaphor data with original Reddit metadata
5. Outputs a structured CSV for analysis

Usage:
    python step3.py

Prerequisites:
- Original CSV file (from step 1)
- Downloaded batch results JSONL (from GCS after step 2 completes)
- Update RESULTS_JSONL below with the actual filename

Author: Mohammad Reza Sarkheh
Date: January 2026
"""

import csv
import json
from pathlib import Path

# ============================================================================
# CONFIGURATION - Edit these values for your files
# ============================================================================

INPUT_CSV = "optimus_reddit_COMPLETE_20260101_003708.csv"
RESULTS_JSONL = "batch-output_prediction-model-2026-01-01T17_33_07.527896Z_predictions.jsonl"  # ← Update with your actual filename
OUTPUT_CSV = "optimus_metaphor_analysis.csv"
START_ROW = 1

# ============================================================================
# PARSER
# ============================================================================

def main():
    print("="*70)
    print("TESLA OPTIMUS - BATCH RESULTS PARSER")
    print("="*70)
    print(f"Original CSV:  {INPUT_CSV}")
    print(f"Results file:  {RESULTS_JSONL}")
    print(f"Output CSV:    {OUTPUT_CSV}")
    print("="*70)
    
    # Check files exist
    if not Path(INPUT_CSV).exists():
        print(f"\n[ERROR] ERROR: {INPUT_CSV} not found")
        print(f"  This should be the original Reddit data CSV")
        return
    
    if not Path(RESULTS_JSONL).exists():
        print(f"\n[ERROR] ERROR: {RESULTS_JSONL} not found")
        print(f"\n  Download batch results from GCS first:")
        print(f"  1. Find the output path in batch_job_complete.txt")
        print(f"  2. Run: gsutil -m cp -r gs://YOUR-BUCKET/batch-output/* .")
        print(f"  3. Update 'results_jsonl' in config.yaml with the actual filename")
        return
    
    # Load original CSV for metadata
    print(f"\n Loading original CSV...")
    original_rows = {}
    with open(INPUT_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=1):
            if i >= START_ROW:
                original_rows[i] = row
    
    print(f"[OK] Loaded {len(original_rows)} original rows")
    
    # Parse results
    print(f"\n Parsing batch results...")
    
    with open(RESULTS_JSONL, 'r', encoding='utf-8') as f:
        results = [json.loads(line) for line in f if line.strip()]
    
    print(f"[OK] Found {len(results)} predictions")
    
    # Process each result
    output_rows = []
    parse_errors = 0
    empty_responses = 0
    
    for result in results:
        # Extract response
        try:
            response_text = result.get('response', {}).get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
        except (KeyError, IndexError):
            empty_responses += 1
            continue
        
        if not response_text:
            empty_responses += 1
            continue
        
        # Clean and parse JSON
        cleaned = response_text.replace('```json', '').replace('```', '').strip()
        
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            parse_errors += 1
            print(f"  [WARNING] Parse error for one result")
            continue
        
        row_num = parsed.get('row_number')
        if not row_num or row_num not in original_rows:
            print(f"  [WARNING] Row {row_num} not found in original CSV")
            continue
        
        original = original_rows[row_num]
        metaphors = parsed.get('metaphors', [])
        
        if metaphors:
            # Multiple output rows for multiple metaphors
            for m in metaphors:
                output_rows.append({
                    'row_number': row_num,
                    'metaphor_category': m.get('metaphor_category', ''),
                    'specific_phrase': m.get('specific_phrase', ''),
                    'context_quote': m.get('context_quote', ''),
                    'implied_role': m.get('implied_role', ''),
                    'sentiment': m.get('sentiment', ''),
                    'type': original.get('type', ''),
                    'subreddit': original.get('subreddit', ''),
                    'title': original.get('title', ''),
                    'text': original.get('text', ''),
                    'combined_text': original.get('combined_text', ''),
                    'author': original.get('author', ''),
                    'score': original.get('score', ''),
                    'num_comments': original.get('num_comments', ''),
                    'url': original.get('url', ''),
                    'search_query': original.get('search_query', ''),
                    'text_length': original.get('text_length', ''),
                    'has_metaphor': original.get('has_metaphor', '')
                })
        else:
            # Single row with empty metaphor fields
            output_rows.append({
                'row_number': row_num,
                'metaphor_category': '',
                'specific_phrase': '',
                'context_quote': '',
                'implied_role': '',
                'sentiment': '',
                'type': original.get('type', ''),
                'subreddit': original.get('subreddit', ''),
                'title': original.get('title', ''),
                'text': original.get('text', ''),
                'combined_text': original.get('combined_text', ''),
                'author': original.get('author', ''),
                'score': original.get('score', ''),
                'num_comments': original.get('num_comments', ''),
                'url': original.get('url', ''),
                'search_query': original.get('search_query', ''),
                'text_length': original.get('text_length', ''),
                'has_metaphor': original.get('has_metaphor', '')
            })
    
    # Write CSV
    print(f"\n Writing output CSV...")
    
    fieldnames = ['row_number', 'metaphor_category', 'specific_phrase', 'context_quote', 
                  'implied_role', 'sentiment', 'type', 'subreddit', 'title', 'text', 
                  'combined_text', 'author', 'score', 'num_comments', 'url', 
                  'search_query', 'text_length', 'has_metaphor']
    
    with open(OUTPUT_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)
    
    # Summary
    metaphor_count = sum(1 for r in output_rows if r['metaphor_category'])
    
    # Category breakdown
    category_counts = {}
    for r in output_rows:
        if r['metaphor_category']:
            cat = r['metaphor_category']
            category_counts[cat] = category_counts.get(cat, 0) + 1
    
    print(f"\n{'='*70}")
    print("[OK] PARSING COMPLETE")
    print(f"{'='*70}")
    print(f"Total output rows:  {len(output_rows)}")
    print(f"Metaphors found:    {metaphor_count}")
    print(f"Empty responses:    {empty_responses}")
    print(f"Parse errors:       {parse_errors}")
    
    if category_counts:
        print(f"\nCategory breakdown:")
        for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
            print(f"  {cat:15s}: {count:4d}")
    
    print(f"\nOutput file: {OUTPUT_CSV}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] ERROR: {e}")
        import traceback
        traceback.print_exc()