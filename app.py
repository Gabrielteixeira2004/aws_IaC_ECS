"""
This is the Entry Point of the CDK Application.
It initializes the App, defines which Stack to deploy, and synthesizes the CloudFormation template.
"""
import aws_cdk as cdk
from stack import AiPipelineStack

# 1. Initialize the CDK App
# The App is the root construct of the CDK application.
app = cdk.App()

# 2. Define the Stack
# We instantiate our custom Stack (AiPipelineStack) and attach it to the App.
# The 'env' parameter specifies the AWS region and account to deploy to.
# ensuring consistency (e.g., "us-east-2" is Ohio).
# passing `env=cdk.Environment(region="us-east-2")` is best practice for production.
AiPipelineStack(app, "AiPipelineStack", env=cdk.Environment(region="us-east-2"))

# 3. Synthesize the CloudFormation Template
# This converts ("compiles") our Python code into a YAML CloudFormation template
# that AWS can understand and deploy.
app.synth()