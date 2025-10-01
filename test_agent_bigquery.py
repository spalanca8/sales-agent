#!/usr/bin/env python3
"""
Test to simulate agent BigQuery access and identify the exact issue.
"""

import os
from dotenv import load_dotenv
from google.cloud import bigquery

def test_agent_bigquery_access():
    """Test BigQuery access in the same way agents do."""
    
    print("🧪 Testing agent-style BigQuery access...")
    
    # Load environment variables (same as agents do)
    load_dotenv()
    
    print(f"Environment variables loaded:")
    print(f"  GOOGLE_CLOUD_PROJECT: {os.getenv('GOOGLE_CLOUD_PROJECT')}")
    print(f"  GOOGLE_CLOUD_LOCATION: {os.getenv('GOOGLE_CLOUD_LOCATION')}")
    
    try:
        # Create BigQuery client (same as agents do)
        bq_client = bigquery.Client(
            project=os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        )
        print("✅ BigQuery client created successfully")
        
        # Test the exact query that agents use
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
        dataset_name = "nielsen_pos_loreal"
        full_table_path = f"{project_id}.{dataset_name}.nielsen_pos"
        
        print(f"Querying table: {full_table_path}")
        
        query = f"""
        SELECT Retailer_Name, COUNT(*) as count 
        FROM `{full_table_path}` 
        WHERE Retailer_Name = 'Meijer'
        GROUP BY Retailer_Name
        """
        
        print(f"Executing query: {query}")
        
        job_config = bigquery.QueryJobConfig()
        query_job = bq_client.query(query, job_config=job_config)
        results = query_job.result()
        
        print("✅ Query executed successfully!")
        
        # Process results
        for row in results:
            print(f"  - {row.Retailer_Name}: {row.count} records")
            
        return True
        
    except Exception as e:
        print(f"❌ BigQuery access failed: {e}")
        print(f"Error type: {type(e).__name__}")
        
        # Check if it's an authentication issue
        if "authentication" in str(e).lower() or "credentials" in str(e).lower():
            print("\n🔐 This appears to be an authentication issue.")
            print("The agent may not have access to your gcloud credentials.")
        elif "not found" in str(e).lower():
            print("\n🔍 This appears to be a table/dataset not found issue.")
        elif "permission" in str(e).lower():
            print("\n🚫 This appears to be a permissions issue.")
        
        return False

def test_gcloud_auth():
    """Test if gcloud authentication is available."""
    
    print("\n🧪 Testing gcloud authentication...")
    
    try:
        import subprocess
        result = subprocess.run(['gcloud', 'auth', 'list', '--filter=status:ACTIVE', '--format=value(account)'], 
                              capture_output=True, text=True, check=True)
        
        if result.stdout.strip():
            print(f"✅ Active gcloud account: {result.stdout.strip()}")
            return True
        else:
            print("❌ No active gcloud account found")
            return False
            
    except Exception as e:
        print(f"❌ gcloud auth test failed: {e}")
        return False

def test_application_default_credentials():
    """Test if application default credentials are available."""
    
    print("\n🧪 Testing application default credentials...")
    
    try:
        from google.auth import default
        credentials, project = default()
        print(f"✅ Application default credentials available")
        print(f"  Project: {project}")
        print(f"  Credentials type: {type(credentials).__name__}")
        return True
        
    except Exception as e:
        print(f"❌ Application default credentials failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Testing agent BigQuery access and authentication...")
    
    # Test gcloud auth
    gcloud_ok = test_gcloud_auth()
    
    # Test application default credentials
    adc_ok = test_application_default_credentials()
    
    # Test BigQuery access
    bigquery_ok = test_agent_bigquery_access()
    
    print(f"\n📊 Test Results:")
    print(f"  gcloud auth: {'✅' if gcloud_ok else '❌'}")
    print(f"  Application default credentials: {'✅' if adc_ok else '❌'}")
    print(f"  BigQuery access: {'✅' if bigquery_ok else '❌'}")
    
    if not bigquery_ok:
        print(f"\n🚨 BigQuery access failed! This is why the agents can't get data.")
        if not gcloud_ok or not adc_ok:
            print(f"🔐 The issue appears to be authentication-related.")
            print(f"   The agents need access to your Google Cloud credentials.") 