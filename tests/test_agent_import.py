#!/usr/bin/env python3
"""
Test script to verify that all agents can be imported successfully.
"""

import sys
from pathlib import Path

# Add the current directory to the path
sys.path.insert(0, '.')

def test_agent_imports():
    """Test if all agents can be imported successfully."""
    print("🧪 Testing Agent Imports...")
    print("=" * 50)
    
    try:
        # Test main sales agent
        print("1. Testing main sales agent...")
        from marketing_agency.agent import sales_agent
        print(f"   ✅ Sales Agent loaded with {len(sales_agent.tools)} tools")
        
        # Test outreach optimizer agent
        print("2. Testing outreach optimizer agent...")
        from marketing_agency.sub_agents.outreach_optimizer.agent import outreach_optimizer_agent
        print(f"   ✅ Outreach Optimizer loaded with {len(outreach_optimizer_agent.tools)} tools")
        
        # Test forecast optimizer agent
        print("3. Testing forecast optimizer agent...")
        from marketing_agency.sub_agents.forecast_optimizer.agent import forecasting_optimizer_agent
        print(f"   ✅ Forecast Optimizer loaded successfully")
        
        # Test strategy copilot agent
        print("4. Testing strategy copilot agent...")
        from marketing_agency.sub_agents.strategy_copilot.agent import strategy_copilot_agent
        print(f"   ✅ Strategy Copilot loaded successfully")
        
        # Test market explorer agent
        print("5. Testing market explorer agent...")
        from marketing_agency.sub_agents.market_explorer.agent import market_explorer_agent
        print(f"   ✅ Market Explorer loaded successfully")
        
        print("\n🎉 All agents imported successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_outreach_optimizer_tools():
    """Test the outreach optimizer tools specifically."""
    print("\n🔧 Testing Outreach Optimizer Tools...")
    print("=" * 50)
    
    try:
        from marketing_agency.sub_agents.outreach_optimizer.agent import outreach_optimizer_agent
        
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
        
        print(f"Found {len(tool_names)} tools:")
        for tool_name in tool_names:
            print(f"  ✅ {tool_name}")
        
        # Check if all expected tools are present
        missing_tools = set(expected_tools) - set(tool_names)
        if missing_tools:
            print(f"\n❌ Missing tools: {missing_tools}")
            return False
        else:
            print("\n✅ All expected tools are present!")
            return True
            
    except Exception as e:
        print(f"❌ Tool test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Sales Agent - Import Test")
    print("=" * 50)
    
    # Test agent imports
    imports_ok = test_agent_imports()
    
    if imports_ok:
        # Test outreach optimizer tools
        tools_ok = test_outreach_optimizer_tools()
        
        if tools_ok:
            print("\n🎉 SUCCESS: All tests passed!")
            print("\n💡 Your Outreach Optimizer Agent is ready to use!")
            print("   You can now:")
            print("   - Send personalized emails via Gmail")
            print("   - Optimize outreach strategies")
            print("   - Generate next best actions")
            print("   - Analyze client engagement")
            return 0
        else:
            print("\n❌ Tool test failed")
            return 1
    else:
        print("\n❌ Import test failed")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 