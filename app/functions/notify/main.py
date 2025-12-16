"""
Notify Lambda Function.
This function is triggered by an S3 Event when the Worker finishes and uploads the result.
Its job is to send an email notification to the user.
"""
import boto3
import json
import os

# Initialize the SES (Simple Email Service) client
ses = boto3.client("ses")

# RETRIEVE ENVIRONMENT VARIABLES
# The email addresses are injected into the Lambda environment by the CDK Stack.
# This keeps the code generic and the configuration external.
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
RECIPIENT_EMAIL = os.environ.get("RECIPIENT_EMAIL")

def handler(event, context):
    """
    Lambda Handler.
    :param event: The S3 Event object identifying the new file (the analysis result).
    :param context: Lambda runtime context (unused here).
    """
    print(f"✅ Output Detected: {json.dumps(event)}")
    
    # 1. Parse the S3 Event
    # We extract the bucket name and file key to know what was created.
    record = event['Records'][0]
    key = record['s3']['object']['key']
    bucket = record['s3']['bucket']['name']
    
    # 2. Construct the Email Content
    subject = f"AI Job Complete: {key}"
    body = f"Job finished.\n\nFile: s3://{bucket}/{key}"
    
    # 3. Send the Email via SES
    try:
        ses.send_email(
            Source=SENDER_EMAIL,
            Destination={"ToAddresses": [RECIPIENT_EMAIL]},
            Message={
                "Subject": {"Data": subject},
                "Body": {"Text": {"Data": body}}
            }
        )
        print(f"📧 Email sent to {RECIPIENT_EMAIL}")
    except Exception as e:
        print(f"❌ Email Failed: {str(e)}")