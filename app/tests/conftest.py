import pytest
import os
import boto3
from moto import mock_aws

@pytest.fixture(scope="function")
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"
    os.environ["AWS_DEFAULT_REGION"] = "us-east-2"

@pytest.fixture(scope="function")
def s3(aws_credentials):
    """Return a mocked S3 client."""
    with mock_aws():
        yield boto3.client("s3", region_name="us-east-2")

@pytest.fixture(scope="function")
def ses(aws_credentials):
    """Return a mocked SES client."""
    with mock_aws():
        yield boto3.client("ses", region_name="us-east-2")

@pytest.fixture(scope="function")
def sfn(aws_credentials):
    """Return a mocked Step Functions client."""
    with mock_aws():
        yield boto3.client("stepfunctions", region_name="us-east-2")