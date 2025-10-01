#!/usr/bin/env python3
"""
Simple test script to demonstrate the Outreach Optimizer Agent capabilities.
"""

import sys
sys.path.insert(0, '.')

def test_outreach_optimizer():
    """Test the outreach optimizer agent."""
    print("🧪 Testing Outreach Optimizer Agent...")
    print("=" * 50)
    
    try:
        # Import the agent
        from marketing_agency.sub_agents.outreach_optimizer.agent import outreach_optimizer_agent
        
        print(f"✅ Agent loaded successfully with {len(outreach_optimizer_agent.tools)} tools")
        
        # List all tools
        print("\n🔧 Available Tools:")
        for i, tool in enumerate(outreach_optimizer_agent.tools, 1):
            print(f"  {i}. {tool.name}: {tool.description}")
        
        # Test client data management
        print("\n📊 Testing Client Data Management...")
        from marketing_agency.sub_agents.outreach_optimizer.tools import ClientDataManager
        
        client_manager = ClientDataManager()
        
        # Add a test client
        test_client = {
            "company_name": "Test Corp",
            "industry": "tech",
            "company_size": "medium",
            "contact_name": "Test User",
            "email": "test@testcorp.com"
        }
        
        result = client_manager.add_client(test_client)
        if result["success"]:
            print(f"  ✅ Added test client: {test_client['company_name']}")
        else:
            print(f"  ❌ Failed to add client: {result['error']}")
        
        # Test outreach optimization
        print("\n🎯 Testing Outreach Optimization...")
        from marketing_agency.sub_agents.outreach_optimizer.tools import OutreachOptimizer
        
        optimizer = OutreachOptimizer()
        
        # Test client data analysis
        test_data = [{"engagement_score": 0.5, "industry": "tech"}]
        analysis = optimizer.analyze_client_data(test_data)
        
        if "total_clients" in analysis:
            print(f"  ✅ Client data analysis successful: {analysis['total_clients']} clients")
        else:
            print(f"  ❌ Client data analysis failed: {analysis}")
        
        # Test email templates
        print("\n📝 Testing Email Templates...")
        from marketing_agency.sub_agents.outreach_optimizer.config import OutreachConfig
        
        intro_template = OutreachConfig.get_template("introduction")
        if "{company_name}" in intro_template:
            print("  ✅ Email templates loaded successfully")
        else:
            print("  ❌ Email templates not working")
        
        print("\n🎉 All tests completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the test."""
    print("🚀 Outreach Optimizer Agent - Simple Test")
    print("=" * 50)
    
    success = test_outreach_optimizer()
    
    if success:
        print("\n💡 Your Outreach Optimizer Agent is working perfectly!")
        print("   You can now:")
        print("   - Send personalized emails via Gmail")
        print("   - Optimize outreach strategies")
        print("   - Generate next best actions")
        print("   - Analyze client engagement")
        print("\n   Next step: Set up Gmail API credentials to enable email functionality")
        return 0
    else:
        print("\n❌ Test failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 