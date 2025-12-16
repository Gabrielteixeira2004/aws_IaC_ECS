import os
import json
from app.worker.main import main

def test_worker_process_and_upload(s3):
    # 1. Setup Fake Buckets
    input_bucket = "input-bucket"
    output_bucket = "output-bucket"
    s3.create_bucket(Bucket=input_bucket, CreateBucketConfiguration={'LocationConstraint': 'us-east-2'})
    s3.create_bucket(Bucket=output_bucket, CreateBucketConfiguration={'LocationConstraint': 'us-east-2'})
    
    # Upload dummy file
    s3.put_object(Bucket=input_bucket, Key="data.csv", Body="col1,col2")

    # 2. Inject Env Vars
    os.environ["INPUT_BUCKET"] = input_bucket
    os.environ["INPUT_KEY"] = "data.csv"
    os.environ["OUTPUT_BUCKET"] = output_bucket

    # 3. Run Worker (We expect it to succeed)
    main()

    # 4. Verify Output
    expected_key = "result-data.json"
    
    # Check if file exists in the fake output bucket
    response = s3.get_object(Bucket=output_bucket, Key=expected_key)
    data = json.loads(response["Body"].read().decode())

    assert data["source"] == "data.csv"
    assert data["ai_prediction"] == "Golden Retriever"
    assert data["confidence"] == 0.98