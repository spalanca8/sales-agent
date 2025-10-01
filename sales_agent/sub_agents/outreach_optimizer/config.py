# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Configuration for the Outreach Optimizer Agent email functionality."""

import os
from typing import Dict, Any

# Email Configuration
EMAIL_CONFIG = {
    # SMTP Server Settings
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "use_tls": os.getenv("USE_TLS", "True").lower() == "true",
    
    # Sender Account
    "sender_email": os.getenv("SENDER_EMAIL", "outreach@loreal.com"),
    "sender_password": os.getenv("SENDER_PASSWORD", ""),
    "sender_name": os.getenv("SENDER_NAME", "L'Oreal Beauty Outreach"),
    
    # Email Templates
    "default_subject_prefix": os.getenv("EMAIL_SUBJECT_PREFIX", "[L'Oreal Beauty]"),
    "reply_to_email": os.getenv("REPLY_TO_EMAIL", "support@loreal.com"),
    
    # Campaign Settings
    "max_emails_per_hour": int(os.getenv("MAX_EMAILS_PER_HOUR", "100")),
    "max_emails_per_day": int(os.getenv("MAX_EMAILS_PER_DAY", "1000")),
    "default_send_delay": int(os.getenv("DEFAULT_SEND_DELAY", "5")),  # seconds between emails
    
    # Tracking and Analytics
    "enable_tracking": os.getenv("ENABLE_EMAIL_TRACKING", "True").lower() == "true",
    "tracking_domain": os.getenv("TRACKING_DOMAIN", "loreal.com"),
    
    # A/B Testing
    "ab_test_percentage": float(os.getenv("AB_TEST_PERCENTAGE", "0.2")),  # 20% for testing
    "ab_test_duration_hours": int(os.getenv("AB_TEST_DURATION_HOURS", "24")),
    
    # Personalization
    "enable_dynamic_content": os.getenv("ENABLE_DYNAMIC_CONTENT", "True").lower() == "true",
    "max_personalization_variables": int(os.getenv("MAX_PERSONALIZATION_VARIABLES", "10")),
    
    # Compliance
    "unsubscribe_link_required": os.getenv("UNSUBSCRIBE_LINK_REQUIRED", "True").lower() == "true",
    "privacy_policy_url": os.getenv("PRIVACY_POLICY_URL", "https://loreal.com/privacy"),
    "terms_of_service_url": os.getenv("TERMS_OF_SERVICE_URL", "https://loreal.com/terms"),
    
    # Error Handling
    "max_retry_attempts": int(os.getenv("MAX_RETRY_ATTEMPTS", "3")),
    "retry_delay_seconds": int(os.getenv("RETRY_DELAY_SECONDS", "60")),
    "bounce_threshold": float(os.getenv("BOUNCE_THRESHOLD", "0.05")),  # 5% bounce rate threshold
}

# Customer Segmentation Configuration
SEGMENTATION_CONFIG = {
    "high_value_threshold": float(os.getenv("HIGH_VALUE_THRESHOLD", "100.0")),  # $100+ orders
    "at_risk_days_threshold": int(os.getenv("AT_RISK_DAYS_THRESHOLD", "90")),  # 90 days since last purchase
    "new_customer_days_threshold": int(os.getenv("NEW_CUSTOMER_DAYS_THRESHOLD", "30")),  # 30 days since first purchase
    "engaged_customer_activity_threshold": int(os.getenv("ENGAGED_CUSTOMER_ACTIVITY_THRESHOLD", "3")),  # 3+ purchases
    }
    
# Campaign Configuration
CAMPAIGN_CONFIG = {
    "default_campaign_duration_days": int(os.getenv("DEFAULT_CAMPAIGN_DURATION_DAYS", "30")),
    "follow_up_delay_days": int(os.getenv("FOLLOW_UP_DELAY_DAYS", "3")),
    "max_follow_ups": int(os.getenv("MAX_FOLLOW_UPS", "3")),
    "seasonal_campaign_months": os.getenv("SEASONAL_CAMPAIGN_MONTHS", "1,2,3,4,5,6,7,8,9,10,11,12").split(","),
    }
    
# RAG Integration Configuration
RAG_CONFIG = {
    "default_rag_index": os.getenv("DEFAULT_RAG_INDEX", "cpd-sales-rag"),
    "default_rag_endpoint": os.getenv("DEFAULT_RAG_ENDPOINT", ""),
    "market_region": os.getenv("MARKET_REGION", "us-central1"),
    "max_rag_results": int(os.getenv("MAX_RAG_RESULTS", "10")),
}

# BigQuery Configuration
BIGQUERY_CONFIG = {
    "project_id": os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy"),
    "dataset_name": os.getenv("BIGQUERY_DATASET", "nielsen_pos_loreal"),
    "location": os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
    "max_query_results": int(os.getenv("MAX_QUERY_RESULTS", "10000")),
}

def get_email_config() -> Dict[str, Any]:
    """Get the complete email configuration."""
    return EMAIL_CONFIG.copy()

def get_segmentation_config() -> Dict[str, Any]:
    """Get the customer segmentation configuration."""
    return SEGMENTATION_CONFIG.copy()

def get_campaign_config() -> Dict[str, Any]:
    """Get the campaign configuration."""
    return CAMPAIGN_CONFIG.copy()

def get_rag_config() -> Dict[str, Any]:
    """Get the RAG integration configuration."""
    return RAG_CONFIG.copy()

def get_bigquery_config() -> Dict[str, Any]:
    """Get the BigQuery configuration."""
    return BIGQUERY_CONFIG.copy()
    
def validate_email_config() -> Dict[str, Any]:
    """Validate the email configuration and return any issues."""
    issues = []
    warnings = []
    
    # Check required fields
    if not EMAIL_CONFIG["sender_email"]:
        issues.append("SENDER_EMAIL is not set")
    
    if not EMAIL_CONFIG["sender_password"]:
        warnings.append("SENDER_PASSWORD is not set - email sending will be limited to test/draft mode")
    
    # Check SMTP settings
    if not EMAIL_CONFIG["smtp_server"]:
        issues.append("SMTP_SERVER is not set")
    
    # Check compliance settings
    if EMAIL_CONFIG["unsubscribe_link_required"] and not EMAIL_CONFIG["privacy_policy_url"]:
        warnings.append("Privacy policy URL not set - compliance may be affected")
    
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "config_status": "Valid" if len(issues) == 0 else "Invalid"
    } 