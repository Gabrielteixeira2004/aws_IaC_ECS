"""
The Core Stack Definition.
This file defines the entire AWS infrastructure using AWS CDK (Cloud Development Kit).
It acts as "Infrastructure as Code" (IaC), meaning your infrastructure is versioned and reviewable just like software.

Resources created:
1. S3 Buckets (Input/Output).
2. VPC (Virtual Private Cloud) for networking.
3. ECS Cluster for running containers.
4. Fargate Task Definition (The worker configuration).
5. Step Functions State Machine (The orchestrator).
6. Lambda Functions (Trigger and Notification).
"""
from aws_cdk import (
    Stack,
    RemovalPolicy,
    Duration,
    aws_s3 as s3,
    aws_s3_notifications as s3n,
    aws_lambda as _lambda,
    aws_iam as iam,
    aws_stepfunctions as sfn,
    aws_stepfunctions_tasks as tasks,
    aws_ec2 as ec2,
    aws_ecs as ecs,
    CfnOutput
)
from constructs import Construct
from app import config

class AiPipelineStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- 1. Storage (S3) ---
        # We need two buckets: one for raw data and one for results.
        # RemovalPolicy.RETAIN ensures buckets aren't deleted even if we destroy the stack (safety).
        input_bucket = s3.Bucket(
            self, "InputBucket",
            bucket_name=config.INPUT_BUCKET_NAME,
            removal_policy=RemovalPolicy.RETAIN,
        )
        
        output_bucket = s3.Bucket(
            self, "OutputBucket",
            bucket_name=config.OUTPUT_BUCKET_NAME,
            removal_policy=RemovalPolicy.RETAIN,
        )

        # --- 2. Compute Network (VPC + Cluster) ---
        # The VPC (Virtual Private Cloud) is the isolated network where our worker runs.
        # We limit max_azs=2 to save costs while still having high availability.
        vpc = ec2.Vpc(
            self, "AiVpc",
            max_azs=2,
            nat_gateways=0, # Saving costs: 0 NAT Gateways = cheaper, but requires Public Subnets for internet access.
            subnet_configuration=[
                ec2.SubnetConfiguration(name="Public", subnet_type=ec2.SubnetType.PUBLIC)
            ]
        )
        
        # The ECS Cluster manages the physical infrastructure (or lack thereof with Fargate) for our containers.
        cluster = ecs.Cluster(
            self, "AiCluster", 
            vpc=vpc, 
            container_insights_v2=ecs.ContainerInsights.ENHANCED # Better metrics in CloudWatch
        )

        # --- 3. The Worker (Fargate Task) ---
        # Fargate is "Serverless Containers". We define CPU and RAM.
        task_def = ecs.FargateTaskDefinition(
            self, "AiTaskDef",
            memory_limit_mib=2048, # 2 GB RAM
            cpu=1024,              # 1 vCPU
        )
        
        # The Container Image is built from the Dockerfile in the current directory.
        container = task_def.add_container(
            "AiContainer",
            image=ecs.ContainerImage.from_asset(
                ".", # Context is Root (to see pyproject.toml and source code)
                file="app/worker/Dockerfile",
                # CDK will read .dockerignore automatically to keep the build light.
            ),
            # CloudWatch Logs setup
            logging=ecs.LogDriver.aws_logs(stream_prefix="AiWorker"),
            environment={
                "OUTPUT_BUCKET": output_bucket.bucket_name
            }
        )
        
        # Permissions: The Worker needs to Read from Input and Write to Output.
        # This is "Least Privilege" security principle.
        input_bucket.grant_read(task_def.task_role)
        output_bucket.grant_write(task_def.task_role)

        # --- 4. Orchestrator (Step Functions) ---
        # We use Step Functions to orchestrate the workflow.
        # This task specifically runs the ECS Fargate Task we defined above.
        run_task = tasks.EcsRunTask(
            self, "RunFargateTask",
            integration_pattern=sfn.IntegrationPattern.RUN_JOB, 
            cluster=cluster,
            task_definition=task_def,
            launch_target=tasks.EcsFargateLaunchTarget(
                platform_version=ecs.FargatePlatformVersion.LATEST
            ),
            container_overrides=[
                tasks.ContainerOverride(
                    container_definition=container,
                    environment=[
                        # We pass the Step Function connection inputs as environment variables to the container.
                        tasks.TaskEnvironmentVariable(name="INPUT_BUCKET", value=sfn.JsonPath.string_at("$.input_bucket")),
                        tasks.TaskEnvironmentVariable(name="INPUT_KEY", value=sfn.JsonPath.string_at("$.input_key"))
                    ]
                )
            ],
            assign_public_ip=True, # Needed because we have no NAT Gateway
            subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PUBLIC)
        )

        state_machine = sfn.StateMachine(
            self, "AiStateMachine",
            definition_body=sfn.DefinitionBody.from_chainable(run_task)
        )

        # --- 5. Triggers (Lambdas) ---
        
        # A. Trigger Lambda
        # Starts the Step Function when a file is uploaded to S3.
        trigger_lambda = _lambda.Function(
            self, "TriggerLambda",
            runtime=_lambda.Runtime.PYTHON_3_12,
            code=_lambda.Code.from_asset(config.TRIGGER_LAMBDA_CONFIG["code_path"]),
            handler=config.TRIGGER_LAMBDA_CONFIG["handler"],
            environment={"SFN_ARN": state_machine.state_machine_arn}
        )
        
        # Permission: Allow Trigger Lambda to start the State Machine
        state_machine.grant_start_execution(trigger_lambda)
        
        # Event Notification: Connect S3 Event -> Trigger Lambda
        input_bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED,
            s3n.LambdaDestination(trigger_lambda)
        )

        # B. Notify Lambda
        # Sends an email when the result file is created in the Output Bucket.
        notify_lambda = _lambda.Function(
            self, "NotifyLambda",
            runtime=_lambda.Runtime.PYTHON_3_12,
            code=_lambda.Code.from_asset(config.NOTIFY_LAMBDA_CONFIG["code_path"]),
            handler=config.NOTIFY_LAMBDA_CONFIG["handler"],
            # Injecting emails as env vars to separate config from code
            environment={
                "SENDER_EMAIL": config.SENDER_EMAIL,
                "RECIPIENT_EMAIL": config.RECIPIENT_EMAIL
            }
        )
        
        # Permission: Allow Lambda to send emails via SES
        notify_lambda.add_to_role_policy(iam.PolicyStatement(
            actions=["ses:SendEmail", "ses:SendRawEmail"],
            resources=["*"]
        ))
        
        # Event Notification: Connect S3 Event -> Notify Lambda
        output_bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED,
            s3n.LambdaDestination(notify_lambda)
        )

        # --- 6. Outputs ---
        # Useful values printed to the CLI after deployment.
        CfnOutput(self, "InputBucketName", value=input_bucket.bucket_name)
        CfnOutput(self, "StateMachineArn", value=state_machine.state_machine_arn)