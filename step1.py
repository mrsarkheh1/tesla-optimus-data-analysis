#!/usr/bin/env python3
"""
STEP 1: CSV to JSONL Converter for Vertex AI Batch Processing

Converts Tesla Optimus Reddit discussions to JSONL format for batch metaphor analysis.
This script prepares data for submission to Google Vertex AI by embedding each Reddit
post/comment with a detailed analysis prompt.

Usage:
    python step1.py

Author: Mohammad Reza Sarkheh
Date: January 2026
"""

import csv
import json
from pathlib import Path

# ============================================================================
# CONFIGURATION - Edit these values for your project
# ============================================================================

INPUT_CSV = "optimus_reddit_COMPLETE_20260101_003708.csv"
OUTPUT_JSONL = "optimus_metaphor_input.jsonl"
START_ROW = 1  # Process all rows (change to skip rows if needed)
PROGRESS_INTERVAL = 500  # Show progress every N rows

# System prompt for metaphor analysis - MATCHED TO ECHO DOT
SYSTEM_PROMPT = """### ROLE & OBJECTIVE
You are an expert Qualitative Data Analyst specializing in Human-Computer Interaction (HCI) and Metaphor Analysis. You are assisting a research team with a study titled "Applying the Metaphor Hacking Methodology to Home AI."
Your objective is to analyze a dataset of Tesla Optimus Reddit discussions to identify "User-Generated Metaphors." You must determine what social, biological, or functional roles users assign to the robot when the manufacturer's intended framing is merely a "Humanoid Robot" or "General Purpose Worker."

### INPUT DATA CONTEXT
You will be provided with a Reddit post or comment about Tesla Optimus.
- **Marketing Baseline:** Tesla markets Optimus as a "humanoid robot," "general purpose worker," or "bi-pedal robot."
- **Research Goal:** We need to find where users deviate from this baseline and assign agency (e.g., "Our robot overlords"), labor roles (e.g., "It's a slave"), or magical properties (e.g., "It's like a Terminator").

### ANALYSIS INSTRUCTIONS
1. **Scan for Relational Language:** Look for nouns, verbs, or adjectives that imply the robot is more than a mechanical object.
2. **Prioritize These Categories:**
   - **Social/Emotional:** Friend, Companion, Buddy, Family Member, Listener.
   - **Service/Labor:** Assistant, Butler, Maid, Secretary, Slave, Helper.
   - **Control/Power:** Master, Boss, Controller, Manager, In Charge.
   - **Magical/Abstract:** Genie, Wizard, Ghost, Soul, Mind Reader.
   - **Biological/Animate:** "She/He" (when used with deep agency), Pet, Dog, Parrot.
3. **Apply Negative Filtering (CRITICAL):**
   - **IGNORE** purely functional descriptions (e.g., "It has actuators," "It walks on two legs," "It can lift boxes").
   - **IGNORE** generic praise without role assignment (e.g., "It is impressive," "It is a scam," "It is amazing").
   - **IGNORE** tautologies (e.g., "It is a robot," "It is Optimus," "It is a humanoid").

### OUTPUT FORMAT
You must return **ONLY** a raw JSON object. Do not include markdown formatting (like ```json), conversational filler, or introductory text.

Structure:
{
  "row_number": ROW_NUM,
  "metaphors": [
    {
      "metaphor_category": "Social/Emotional",
      "specific_phrase": "robot buddy",
      "context_quote": "I can't wait to have my robot buddy around the house.",
      "implied_role": "Peer-level companionship",
      "sentiment": "Positive"
    }
  ]
}

If no metaphors found, return: {"row_number": ROW_NUM, "metaphors": []}"""

# ============================================================================
# MAIN CONVERSION
# ============================================================================

def main():
    print("="*70)
    print("TESLA OPTIMUS - CSV TO JSONL CONVERTER")
    print("="*70)
    print(f"Input:     {INPUT_CSV}")
    print(f"Output:    {OUTPUT_JSONL}")
    print(f"Start Row: {START_ROW}")
    print("="*70)
    
    # Check input exists
    if not Path(INPUT_CSV).exists():
        print(f"\n[ERROR] {INPUT_CSV} not found")
        return
    
    # Read CSV
    print(f"\nReading CSV from row {START_ROW}...")
    rows_to_process = []
    
    with open(INPUT_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=1):
            if i >= START_ROW:
                row['_row_number'] = i
                rows_to_process.append(row)
    
    total_rows = len(rows_to_process)
    print(f"[OK] Loaded {total_rows} rows")
    
    # Convert to JSONL
    print(f"\nConverting to JSONL format...")
    
    with open(OUTPUT_JSONL, 'w', encoding='utf-8') as f:
        for idx, row in enumerate(rows_to_process, start=1):
            row_num = row['_row_number']
            text = row.get('combined_text', '')
            
            # Build full prompt with row number
            full_prompt = f"{SYSTEM_PROMPT.replace('ROW_NUM', str(row_num))}\n\n[ROW {row_num}]\n{text}"
            
            # Create JSONL entry (Vertex AI batch format)
            jsonl_entry = {
                "request": {
                    "contents": [
                        {
                            "role": "user",
                            "parts": [
                                {"text": full_prompt}
                            ]
                        }
                    ]
                }
            }
            
            # Write as single line JSON
            f.write(json.dumps(jsonl_entry, ensure_ascii=False) + '\n')
            
            # Progress indicator
            if idx % PROGRESS_INTERVAL == 0:
                print(f"  Progress: {idx}/{total_rows} rows ({(idx/total_rows)*100:.1f}%)")
    
    # Summary
    file_size = Path(OUTPUT_JSONL).stat().st_size / (1024*1024)
    print(f"\n[OK] Conversion complete")
    print(f"  Output file: {OUTPUT_JSONL}")
    print(f"  File size:   {file_size:.1f} MB")
    print(f"  Total lines: {total_rows}")
    
    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("="*70)
    print("1. Run step 2 to upload and process:")
    print(f"   python step2.py")
    print("")
    print("2. This will automatically:")
    print("   - Upload to Google Cloud Storage")
    print("   - Submit batch job to Vertex AI")
    print("   - Monitor job completion")
    print("="*70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Stopped by user")
    except Exception as e:
        print(f"\n\n[ERROR] {e}")
        import traceback
        traceback.print_exc()