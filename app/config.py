"""
Centralized Configuration File.
This file holds all the constants and configuration variables for the application.
It separates configuration from logic, making it easier to change settings without modifying the core code.
"""
import os

# --- 1. AWS RESOURCES ---
# Names for our S3 Buckets. These must be globally unique across all of AWS.
INPUT_BUCKET_NAME = "ai-pipeline-input-test-001"
OUTPUT_BUCKET_NAME = "ai-pipeline-output-test-001"

# --- 2. EMAIL ---
# Verified SES identities for sending notifications.
# In a sandbox environment, both sender and recipient must be verified.
SENDER_EMAIL = "gabrielteixeira2004@gmail.com"
RECIPIENT_EMAIL = "gabrielteixeira2004@gmail.com"

# --- 3. CODE PATHS ---
# Determine the absolute path of the directory containing this file.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Trigger Lambda Configuration
# Defines where the Trigger Lambda code lives and its entry handler.
TRIGGER_LAMBDA_CONFIG = {
    # Point specifically to the trigger folder
    "code_path": os.path.join(BASE_DIR, "functions", "trigger"),
    # File is main.py, function is handler
    "handler": "main.handler" 
}

# Notify Lambda Configuration
# Defines where the Notify Lambda code lives and its entry handler.
NOTIFY_LAMBDA_CONFIG = {
    # Point specifically to the notify folder
    "code_path": os.path.join(BASE_DIR, "functions", "notify"),
    "handler": "main.handler"
}

# Worker Configuration
# Defines where the Worker (Docker context) code lives.
WORKER_DIR = os.path.join(BASE_DIR, "worker")