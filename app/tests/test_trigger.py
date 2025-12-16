import json
import os
import boto3
from app.functions.trigger.main import handler

def test_trigger_starts_step_function(sfn):
    # 1. Setup Fake AWS Resources
    # Use a VALID 12-digit Account ID for the mock
    valid_role_arn = "arn:aws:iam::123456789012:role/service-role/TestRole"
    
    response = sfn.create_state_machine(
        name="TestMachine", 
        definition="{}", 
        roleArn=valid_role_arn # <--- FIX IS HERE
    )
    
    sfn_arn = response['stateMachineArn']
    
    # Inject Env Var with the ARN we just created
    os.environ["SFN_ARN"] = sfn_arn

    # 2. Simulate S3 Event
    event = {
        "Records": [{
            "s3": {
                "bucket": {"name": "test-input-bucket"},
                "object": {"key": "test.csv"}
            }
        }]
    }

    # 3. Run Handler
    class FakeContext:
        aws_request_id = "test-job-123"

    result = handler(event, FakeContext())

    # 4. Assertions
    assert result["status"] == "started"
    
    # Check if Step Function was actually triggered in our fake AWS
    executions = sfn.list_executions(stateMachineArn=sfn_arn)
    assert len(executions["executions"]) == 1
    assert "Job-test-job-123" in executions["executions"][0]["name"]