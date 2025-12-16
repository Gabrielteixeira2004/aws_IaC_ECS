"""
ECS Fargate Worker Script.
This script runs inside a Docker container managed by AWS Fargate.
It performs the heavy lifting (simulation) of the AI Pipeline.

Key Concepts:
1. Environment Variables: Configuration is passed in via env vars (12-Factor App methodology).
2. Structured Logging: We use 'loguru' to output JSON logs. This is crucial for CloudWatch Logs Insights queries.
3. S3 Integration: Reads input data, processes it, and writes results back to S3.
"""
import os
import json
import boto3
import time
import sys
from loguru import logger

# --- 1. CONFIGURE LOGURU FOR CLOUDWATCH ---
# Standard text logs are hard to programmatically parse in CloudWatch.
# JSON logs allow us to filter by specific fields (e.g. `metrics.confidence > 0.9`).

# Remove the default "Pretty Print" handler (Colors don't work well in CloudWatch)
logger.remove()

# Add a handler that outputs JSON (Structured Logging)
logger.add(sys.stderr, serialize=True)

# Initialize S3 Client
s3 = boto3.client("s3")

def main():
    # Use context binding to add metadata to EVERY log line automatically
    # This helps track which version of the worker generated the logs.
    context_logger = logger.bind(worker_version="1.0.0", environment="production")
    
    context_logger.info("🤖 ECS Worker Starting...")
    
    # 2. READ INPUTS FROM ENVIRONMENT
    # These variables are injected by the ECS Task Definition in stack.py
    input_bucket = os.environ.get("INPUT_BUCKET")
    input_key = os.environ.get("INPUT_KEY")
    output_bucket = os.environ.get("OUTPUT_BUCKET")
    
    # Validation: Fail fast if configuration is missing
    if not input_bucket:
        context_logger.critical("Missing Environment Variables!")
        raise ValueError("CRITICAL: Environment variables missing.")

    # Bind job-specific details to the logger
    # Now all subsequent logs will have "file": "data.csv" attached.
    # This acts as a Correlation ID for debugging specific files.
    job_logger = context_logger.bind(
        input_bucket=input_bucket, 
        input_key=input_key
    )

    job_logger.info("📥 Processing File started")

    # 3. PROCESS THE DATA (SIMULATION)
    start_time = time.time()
    
    try:
        # Simulate heavy AI processing (e.g., loading a large model)
        time.sleep(15)
        
        # Simulated Result
        result_data = {
            "source": input_key,
            "ai_prediction": "Golden Retriever",
            "confidence": 0.98
        }
        
        duration = time.time() - start_time
        
        # 4. LOG METRICS (STRUCTURED)
        # By binding a 'metrics' dictionary, we can build dashboards in CloudWatch
        # to visualize processing time, confidence scores, etc.
        job_logger.bind(
            metrics={
                "duration_seconds": duration,
                "confidence": 0.98,
                "model": "ResNet50"
            }
        ).info("✅ Inference Complete")
        
        # 5. UPLOAD RESULTS
        output_key = f"result-{input_key.replace('.csv', '')}.json"
        
        s3.put_object(
            Bucket=output_bucket,
            Key=output_key,
            Body=json.dumps(result_data),
            ContentType="application/json"
        )
        
        job_logger.success(f"📤 Uploaded result to {output_key}")
        
    except Exception as e:
        # .exception() automatically captures the stack trace in the JSON
        # This keeps the logs clean while preserving debugging info.
        job_logger.exception("❌ Job Failed during processing")
        raise e

if __name__ == "__main__":
    main()