#!/usr/bin/env python3
"""
Test script to verify the Outreach Optimizer Agent setup.
Run this script to test if all components are properly installed and configured.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    
    try:
        from . import prompt
        print("✓ prompt.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import prompt.py: {e}")
        return False
    
    try:
        from . import tools
        print("✓ tools.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import tools.py: {e}")
        return False
    
    try:
        from . import adk_tools
        print("✓ adk_tools.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import adk_tools.py: {e}")
        return False
    
    try:
        from . import config
        print("✓ config.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import config.py: {e}")
        return False
    
    try:
        from . import agent
        print("✓ agent.py imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import agent.py: {e}")
        return False
    
    return True

def test_agent_creation():
    """Test if the agent can be created successfully."""
    print("\nTesting agent creation...")
    
    try:
        from .agent import outreach_optimizer_agent
        print(f"✓ Agent created successfully with {len(outreach_optimizer_agent.tools)} tools")
        
        # Check tool names
        tool_names = [tool.name for tool in outreach_optimizer_agent.tools]
        expected_tools = [
            'send_optimized_email',
            'analyze_client_data',
            'optimize_messaging',
            'manage_client_data',
            'get_email_metrics',
            'generate_next_best_action'
        ]
        
        for tool_name in expected_tools:
            if tool_name in tool_names:
                print(f"  ✓ Tool '{tool_name}' found")
            else:
                print(f"  ✗ Tool '{tool_name}' missing")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Failed to create agent: {e}")
        return False

def test_configuration():
    """Test if configuration is properly loaded."""
    print("\nTesting configuration...")
    
    try:
        from .config import OutreachConfig
        
        # Test template retrieval
        intro_template = OutreachConfig.get_template("introduction")
        if "{company_name}" in intro_template and "{industry}" in intro_template:
            print("✓ Email templates loaded successfully")
        else:
            print("✗ Email templates missing personalization placeholders")
            return False
        
        # Test industry insights
        tech_insights = OutreachConfig.get_industry_insights("tech")
        if "value_proposition" in tech_insights:
            print("✓ Industry insights loaded successfully")
        else:
            print("✗ Industry insights not properly configured")
            return False
        
        # Test company size approach
        medium_approach = OutreachConfig.get_company_size_approach("medium")
        if "approach" in medium_approach and "timeline" in medium_approach:
            print("✓ Company size rules loaded successfully")
        else:
            print("✗ Company size rules not properly configured")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Failed to load configuration: {e}")
        return False

def test_tools_functionality():
    """Test basic tool functionality."""
    print("\nTesting tool functionality...")
    
    try:
        from .tools import OutreachOptimizer, ClientDataManager
        
        # Test OutreachOptimizer
        optimizer = OutreachOptimizer()
        test_data = [{"engagement_score": 0.5, "industry": "tech"}]
        analysis = optimizer.analyze_client_data(test_data)
        
        if "total_clients" in analysis and "engagement_rate" in analysis:
            print("✓ OutreachOptimizer working correctly")
        else:
            print("✗ OutreachOptimizer not working correctly")
            return False
        
        # Test ClientDataManager
        client_manager = ClientDataManager()
        client_data = {
            "company_name": "Test Corp",
            "industry": "tech",
            "company_size": "medium"
        }
        result = client_manager.add_client(client_data)
        
        if result["success"] and "client_id" in result:
            print("✓ ClientDataManager working correctly")
        else:
            print("✗ ClientDataManager not working correctly")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Failed to test tools: {e}")
        return False

def check_gmail_setup():
    """Check if Gmail API is properly configured."""
    print("\nChecking Gmail API setup...")
    
    credentials_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
    token_path = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    
    if os.path.exists(credentials_path):
        print(f"✓ Gmail credentials found at: {credentials_path}")
    else:
        print(f"⚠ Gmail credentials not found at: {credentials_path}")
        print("  You'll need to set up Gmail API credentials to use email functionality")
    
    if os.path.exists(token_path):
        print(f"✓ Gmail token found at: {token_path}")
    else:
        print(f"⚠ Gmail token not found at: {token_path}")
        print("  This will be created automatically on first use")
    
    return True

def main():
    """Run all tests."""
    print("Outreach Optimizer Agent - Setup Verification")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_agent_creation,
        test_configuration,
        test_tools_functionality,
        check_gmail_setup
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The Outreach Optimizer Agent is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    # Add the parent directory to the path so we can import the module
    current_dir = Path(__file__).parent
    parent_dir = current_dir.parent.parent.parent.parent
    sys.path.insert(0, str(parent_dir))
    
    sys.exit(main()) 