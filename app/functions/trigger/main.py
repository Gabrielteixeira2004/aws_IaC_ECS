"""
Trigger Lambda Function.
This function acts as the "Event Translator".
It receives an S3 metadata event (file uploaded) and starts the AWS Step Functions pipeline.
"""
import boto3
import json
import os

# Initialize Step Functions client
sfn = boto3.client("stepfunctions")

def handler(event, context):
    """
    Lambda Handler.
    Triggered by S3 Object Created Event.
    """
    # 1. READ ENVIRONMENT VARIABLES
    # We need the ARN (Amazon Resource Name) of the Step Machine to start it.
    # We retrieve this from environment variables to avoid hardcoding.
    sfn_arn = os.environ["SFN_ARN"]

    print(f"📥 Received S3 Event: {json.dumps(event)}")
    
    # 2. PARSE S3 EVENT
    # Extract details about the uploaded file (Bucket and Key).
    record = event['Records'][0]
    bucket = record['s3']['bucket']['name']
    key = record['s3']['object']['key']
    
    print(f"🚀 Triggering Pipeline for: s3://{bucket}/{key}")
    
    # 3. PREPARE INPUT PAYLOAD
    # We create a JSON object to pass to the Step Function.
    # This payload becomes the input for the first step in the state machine.
    payload = {
        "input_bucket": bucket,
        "input_key": key,
        "job_id": context.aws_request_id
    }
    
    # 4. START EXECUTION
    # We call the Step Functions API to start a new execution.
    try:
        response = sfn.start_execution(
            stateMachineArn=sfn_arn,
            name=f"Job-{context.aws_request_id}", # Unique name for this run
            input=json.dumps(payload)
        )
        print(f"✅ Execution Started: {response['executionArn']}")
        return {"status": "started", "executionArn": response['executionArn']}
        
    except Exception as e:
        print(f"❌ Failed to start SFN: {str(e)}")
        raise e