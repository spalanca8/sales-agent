#!/usr/bin/env python3
"""
ADK Server for Sales Agent Cloud Run Deployment
This server provides the proper ADK endpoints for the sales agent orchestrator
"""

import os
import json
from typing import Dict, Any, List
from google.adk import Agent
from google.adk.runners import CloudRunRunner
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import the sales agent orchestrator
try:
    from sales_agent.agent import sales_agent
    print("✅ Sales agent orchestrator imported successfully")
except ImportError as e:
    print(f"❌ Error importing sales agent: {e}")
    sales_agent = None

# Create the ADK runner
if sales_agent:
    runner = CloudRunRunner(agent=sales_agent)
    print("✅ ADK Cloud Run runner created successfully")
else:
    runner = None
    print("❌ Failed to create ADK runner")

def handle_request(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle incoming requests through the ADK runner."""
    if not runner:
        return {"error": "Sales agent not available"}
    
    try:
        # Extract the message from the request
        if 'newMessage' in request_data:
            message = request_data['newMessage']
            if 'parts' in message and len(message['parts']) > 0:
                user_input = message['parts'][0].get('text', '')
            else:
                user_input = str(message)
        else:
            user_input = str(request_data)
        
        print(f"📝 Processing request: {user_input}")
        
        # Run the agent with the user input
        response = runner.run(user_input)
        
        return {
            "status": "success",
            "response": response,
            "agent": "sales_agent_orchestrator"
        }
        
    except Exception as e:
        print(f"❌ Error processing request: {e}")
        return {"error": str(e)}

# For Cloud Run, we need to handle the request format
def process_cloud_run_request(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """Process requests in the Cloud Run format."""
    try:
        # Extract the message content
        if 'newMessage' in request_data:
            message = request_data['newMessage']
            if 'parts' in message and len(message['parts']) > 0:
                user_input = message['parts'][0].get('text', '')
            else:
                user_input = str(message)
        else:
            user_input = str(request_data)
        
        print(f"📝 Cloud Run request: {user_input}")
        
        # Run the agent
        if runner:
            response = runner.run(user_input)
            return {
                "status": "success",
                "response": response,
                "agent": "sales_agent_orchestrator"
            }
        else:
            return {"error": "Sales agent not available"}
            
    except Exception as e:
        print(f"❌ Error in Cloud Run request: {e}")
        return {"error": str(e)}

# Export the handler function for Cloud Run
def handle_cloud_run_request(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """Main handler for Cloud Run requests."""
    return process_cloud_run_request(request_data)

if __name__ == '__main__':
    # Test the server locally
    print("🧪 Testing ADK server locally...")
    test_request = {
        "newMessage": {
            "parts": [{"text": "Hello, can you help me with forecasting?"}]
        }
    }
    
    result = handle_cloud_run_request(test_request)
    print(f"✅ Test result: {result}") 