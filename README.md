# Event-Driven AI Pipeline

A scalable, serverless-first AI pipeline on AWS, orchestrated by Step Functions and running on ECS Fargate.

## 🚀 Overview

This project demonstrates a robust "Event-Driven" architecture where the arrival of data automatically triggers processing. It is designed for long-running AI/ML inference jobs that are too heavy for Lambda but need the cost-efficiency of "scale-to-zero".

**Architecture Flow:**
1.  **Upload**: User uploads a CSV file to the **Input S3 Bucket**.
2.  **Trigger**: An S3 Event Notification triggers a **Lambda Function**.
3.  **Orchestrate**: The Lambda starts an AWS **Step Functions** execution.
4.  **Process**: Step Functions runs an **ECS Fargate Task** (Docker container).
5.  **Compute**: The Fargate Worker reads the file, simulates AI inference, and writes results to the **Output S3 Bucket**.
6.  **Notify**: A final S3 Event triggers a second **Lambda Function** to email the user via SES.

## 🛠️ Prerequisites

Before you begin, ensure you have the following installed:

*   **Python 3.12+**
*   **[uv](https://github.com/astral-sh/uv)**: An extremely fast Python package manager.
*   **Docker**: Required to build the Fargate container image.
*   **AWS CLI**: Configured with your credentials (`aws configure`).
*   **AWS CDK CLI**: Global installation (`npm install -g aws-cdk`).

## 📦 Installation & Setup

We use `uv` for dependency management. It replaces `pip` and `virtualenv` with a much faster workflow.

1.  **Install `uv`** (if not already installed):
    ```bash
    # On Windows (PowerShell)
    powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
    
    # On macOS/Linux
    curl -lsSf https://astral.sh/uv/install.sh | sh
    ```

2.  **Initialize the Environment**:
    Inside the project directory, install dependencies defined in `pyproject.toml`.
    ```bash
    uv sync
    ```
    This command creates a virtual environment in `.venv` and installs all locked dependencies.

3.  **Activate the Virtual Environment**:
    ```bash
    # Windows
    .venv\Scripts\activate
    
    # macOS/Linux
    source .venv/bin/activate
    ```

## 🏗️ Deployment

This project uses the AWS Cloud Development Kit (CDK) to define infrastructure as Python code.

1.  **Bootstrap CDK** (First time only per region):
    ```bash
    cdk bootstrap aws://<YOUR-ACCOUNT-ID>/<YOUR-REGION>
    ```

2.  **Deploy the Stack**:
    ```bash
    cdk deploy
    ```
    *   Confirm changes with `y`.
    *   This will provision VPCs, Buckets, Clusters, and Lambdas.
    *   **Note**: Deployment may take 5-10 minutes.

## 🏃 Usage

Once deployed, the pipeline is ready to react to file uploads.

### Manual Trigger
We have provided a helper script to simulate a user upload.

```bash
uv run run_job.py
```

This script:
1.  Creates a dummy `dataset.csv`.
2.  Uploads it to the S3 Input Bucket.
3.  Prints the success message.

### Verify Execution
1.  Go to the **AWS Step Functions Console**.
2.  You should see a new execution running.
3.  Wait ~1 minute.
4.  Check the **AWS S3 Console** in the output bucket to see the result JSON.
5.  Check your email (if you updated `app/config.py` with a verifiable email) for a notification.

## 🧪 Testing

The project includes tests for the application code.

```bash
# Run unit tests
uv run pytest
```

## 📁 Project Structure

```text
├── app.py                 # CDK Entry Point
├── stack.py               # Infrastructure Definition (Buckets, ECS, Lambda, etc.)
├── run_job.py             # Helper script to trigger the pipeline
├── app/
│   ├── config.py          # Central configuration
│   ├── worker/            # The ECS Fargate Worker Code
│   ├── functions/         # Lambda Functions
│   │   ├── trigger/       # Starts Step Functions
│   │   └── notify/        # Sends Email on completion
│   └── tests/             # Pytest tests
├── pyproject.toml         # Dependencies (uv)
└── README.md              # You are here
```

## ⚠️ Important Note on Costs
To avoid unexpected charges:
*   This stack uses **NAT Gateways** (if enabled) or **AWS Fargate**, which have hourly costs.
*   **Always destroy the stack when finished**:
    ```bash
    cdk destroy
    ```
