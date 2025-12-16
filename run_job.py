"""
Script to Manually Trigger the Pipeline.
This script simulates a real-world event where a user uploads a new file to the S3 Input Bucket.
The upload itself is what triggers the entire event-driven architecture.
"""
import boto3
from app import config

# Initialize the S3 client
s3 = boto3.client("s3")

def trigger_pipeline(filename):
    """
    Uploads a file to the defined Input Bucket.
    This action triggers the 'TriggerLambda' via an S3 Event Notification.
    """
    print(f"🚀 Uploading {filename} to {config.INPUT_BUCKET_NAME}...")
    
    with open(filename, "rb") as f:
        # s3.upload_fileobj is an efficient way to upload files
        s3.upload_fileobj(f, config.INPUT_BUCKET_NAME, filename)
        
    print("✅ Upload complete. The AI Pipeline should be running now.")

if __name__ == "__main__":
    # Create a dummy CSV file to serve as our input data
    # In a real scenario, this would be your actual dataset.
    with open("dataset.csv", "w") as f:
        f.write("id,value\n1,100\n2,200")
        
    # Trigger the pipeline by uploading the file
    trigger_pipeline("dataset.csv")