"""
STEP 2: Vertex AI Batch Processing - Upload, Submit, Monitor

This script handles the complete batch processing workflow:
1. Uploads JSONL to Google Cloud Storage
2. Submits batch prediction job to Vertex AI
3. Monitors job progress until completion
4. Saves job information for reference

Usage:
    python step2.py

Prerequisites:
- GCP credentials configured (gcloud auth application-default login)
- Vertex AI API enabled
- Cloud Storage bucket created

Author: Mohammad Reza Sarkheh
Date: January 2026
"""

import time
import sys
from pathlib import Path
from google.cloud import storage
from google.cloud import aiplatform

# ============================================================================
# CONFIGURATION - Edit these values for your GCP project
# ============================================================================

JSONL_FILE = "optimus_metaphor_input.jsonl"
PROJECT_ID = "YOUR_PROJECT_ID"          # ← Change this to your GCP project ID
LOCATION = "us-central1"
BUCKET_NAME = "YOUR_BUCKET_NAME"        # ← Change this to your GCS bucket name
MODEL = "gemini-2.5-pro"
MONITOR_INTERVAL = 300  # Check job status every 5 minutes

GCS_INPUT_PATH = f"gs://{BUCKET_NAME}/batch-input/{JSONL_FILE}"
GCS_OUTPUT_PATH = f"gs://{BUCKET_NAME}/batch-output/"

# ============================================================================
# UPLOAD
# ============================================================================

def upload_to_gcs():
    print(f"\n{'='*70}")
    print("STEP 1: UPLOADING TO GOOGLE CLOUD STORAGE")
    print(f"{'='*70}")
    
    if not Path(JSONL_FILE).exists():
        print(f"[ERROR] ERROR: {JSONL_FILE} not found")
        sys.exit(1)
    
    file_size = Path(JSONL_FILE).stat().st_size / (1024*1024)
    with open(JSONL_FILE, 'r', encoding='utf-8') as f:
        line_count = sum(1 for _ in f)
    
    print(f"Local file:  {JSONL_FILE}")
    print(f"Size:        {file_size:.1f} MB")
    print(f"Rows:        {line_count:,}")
    print(f"Destination: {GCS_INPUT_PATH}")
    print(f"\nUploading...")
    
    client = storage.Client(project=PROJECT_ID)
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(f"batch-input/{JSONL_FILE}")
    blob.upload_from_filename(JSONL_FILE)
    
    print(f"[OK] Upload complete")
    return line_count

# ============================================================================
# SUBMIT JOB
# ============================================================================

def submit_batch_job(row_count):
    print(f"\n{'='*70}")
    print("STEP 2: SUBMITTING BATCH PREDICTION JOB")
    print(f"{'='*70}")
    
    aiplatform.init(project=PROJECT_ID, location=LOCATION)
    
    print(f"Model:  {MODEL}")
    print(f"Input:  {GCS_INPUT_PATH}")
    print(f"Output: {GCS_OUTPUT_PATH}")
    print(f"Rows:   {row_count:,}")
    print(f"\nSubmitting...")
    
    batch_job = aiplatform.BatchPredictionJob.create(
        job_display_name=f"metaphor-analysis-{int(time.time())}",
        model_name=f"publishers/google/models/{MODEL}",
        gcs_source=GCS_INPUT_PATH,
        gcs_destination_prefix=GCS_OUTPUT_PATH,
        instances_format='jsonl',
        predictions_format='jsonl'
    )
    
    job_id = batch_job.resource_name.split('/')[-1]
    
    print(f"\n[OK] Job submitted")
    print(f"  Job ID:  {job_id}")
    print(f"  Console: https://console.cloud.google.com/vertex-ai/batch-predictions/{job_id}?project={PROJECT_ID}")
    
    # Save job info
    with open('batch_job_info.txt', 'w') as f:
        f.write(f"Job ID: {batch_job.resource_name}\n")
        f.write(f"Submitted: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Rows: {row_count}\n")
        f.write(f"Console: https://console.cloud.google.com/vertex-ai/batch-predictions/{job_id}?project={PROJECT_ID}\n")
    
    return batch_job

# ============================================================================
# MONITOR JOB
# ============================================================================

def monitor_job(batch_job, row_count):
    print(f"\n{'='*70}")
    print("STEP 3: MONITORING JOB")
    print(f"{'='*70}")
    
    est_time = row_count / 1000 * 10
    print(f"Estimated: {est_time:.0f} min ({est_time/60:.1f} hours)")
    print(f"Checking every 5 minutes...")
    print(f"Press Ctrl+C to exit (job continues in cloud)")
    print(f"{'='*70}\n")
    
    start_time = time.time()
    check_count = 0
    job_name = batch_job.resource_name
    
    state_names = {1: "PENDING", 2: "RUNNING", 3: "SUCCEEDED", 4: "FAILED", 5: "CANCELLING", 6: "CANCELLED"}
    
    while True:
        check_count += 1
        elapsed = (time.time() - start_time) / 60
        
        try:
            batch_job = aiplatform.BatchPredictionJob(job_name)
            state = batch_job.state
        except Exception as e:
            print(f"[WARNING] Error: {e}")
            time.sleep(60)
            continue
        
        timestamp = time.strftime("%H:%M:%S")
        state_name = state_names.get(state, f"UNKNOWN({state})")
        
        if state == 2:
            dots = "." * (check_count % 4)
            print(f"[{timestamp}] Check #{check_count:3d} | {state_name:10s} | {elapsed:6.1f} min{dots:3s}", end='\r')
        else:
            print(f"[{timestamp}] Check #{check_count:3d} | {state_name:10s} | {elapsed:6.1f} min")
        
        # FIXED: Proper exit conditions
        if state == 3:
            print("DEBUG: State 3 detected, preparing to exit...")
            total_time = (time.time() - start_time) / 60
            output_dir = batch_job.output_info.gcs_output_directory
            
            print(f"\n\n{'='*70}")
            print(f"[OK] JOB COMPLETED")
            print(f"{'='*70}")
            print(f"Duration: {total_time:.1f} min ({total_time/60:.1f} hours)")
            print(f"Output:   {output_dir}")
            print(f"{'='*70}")
            
            with open('batch_job_complete.txt', 'w') as f:
                f.write(f"Completed: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Duration: {total_time:.1f} minutes\n")
                f.write(f"Output: {output_dir}\n")
            
            print(f"\nNEXT STEPS:")
            print(f"1. Download: gsutil -m cp -r {output_dir}* .")
            print(f"2. Parse:    python parse_results.py")
            print(f"{'='*70}\n")
            
            return output_dir  # EXIT HERE
            
        elif state == 4:
            print(f"\n\n{'='*70}")
            print(f"[ERROR] JOB FAILED")
            print(f"{'='*70}")
            print(f"Error: {batch_job.error}")
            print(f"Check: https://console.cloud.google.com/vertex-ai/batch-predictions?project={PROJECT_ID}")
            print(f"{'='*70}\n")
            sys.exit(1)
            
        elif state in [5, 6]:
            print(f"\n[ERROR] Job cancelled")
            sys.exit(1)
        
        # Wait before next check
        time.sleep(MONITOR_INTERVAL)

# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "="*70)
    print("VERTEX AI BATCH PROCESSING")
    print("="*70)
    print(f"Project:  {PROJECT_ID}")
    print(f"Location: {LOCATION}")
    print(f"Bucket:   {BUCKET_NAME}")
    print(f"Model:    {MODEL}")
    print(f"Monitor:  Every {MONITOR_INTERVAL//60} minutes")
    print("="*70)
    
    if PROJECT_ID == "YOUR_PROJECT_ID" or BUCKET_NAME == "YOUR_BUCKET_NAME":
        print("\n[ERROR] ERROR: Please edit step2.py and update PROJECT_ID and BUCKET_NAME")
        sys.exit(1)
    
    try:
        row_count = upload_to_gcs()
        batch_job = submit_batch_job(row_count)
        output_location = monitor_job(batch_job, row_count)
        
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("[WARNING] MONITORING INTERRUPTED")
        print("="*70)
        print("Job continues in cloud. Check batch_job_info.txt for details.")
        print(f"Console: https://console.cloud.google.com/vertex-ai/batch-predictions?project={PROJECT_ID}")
        print("="*70 + "\n")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n[ERROR] ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()