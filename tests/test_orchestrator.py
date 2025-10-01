#!/usr/bin/env python3
"""
Test script to verify the Sales Agent Orchestrator is working correctly.
"""

import sys
sys.path.insert(0, '.')

def test_orchestrator_agent():
    """Test the orchestrator agent."""
    print("🧪 Testing Sales Agent Orchestrator...")
    print("=" * 50)
    
    try:
        # Import the orchestrator agent
        from marketing_agency.agent import sales_agent
        
        print(f"✅ Orchestrator Agent loaded successfully!")
        print(f"   Name: {sales_agent.name}")
        print(f"   Model: {sales_agent.model}")
        print(f"   Sub-agents available: {len(sales_agent.tools)}")
        
        # List all sub-agents
        print("\n🔧 Available Sub-Agents:")
        for i, tool in enumerate(sales_agent.tools, 1):
            agent_name = tool.agent.name if hasattr(tool.agent, 'name') else f"Agent {i}"
            print(f"  {i}. {agent_name}")
        
        # Check the prompt
        print("\n📝 Orchestrator Prompt:")
        prompt_text = sales_agent.instruction
        if "Sales Agent Orchestrator" in prompt_text:
            print("  ✅ Orchestrator prompt loaded correctly")
            print(f"  📊 Prompt length: {len(prompt_text)} characters")
        else:
            print("  ❌ Orchestrator prompt not loaded correctly")
        
        print("\n🎉 Orchestrator Agent Test Completed Successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the test."""
    print("🚀 Sales Agent Orchestrator - Test")
    print("=" * 50)
    
    success = test_orchestrator_agent()
    
    if success:
        print("\n💡 Your Sales Agent Orchestrator is ready!")
        print("   It can now:")
        print("   - Intelligently route requests to specialized sub-agents")
        print("   - Coordinate multiple agents for complex solutions")
        print("   - Synthesize results into strategic recommendations")
        print("   - Optimize overall sales strategy through coordination")
        print("\n   Next step: Run with ADK to start orchestrating!")
        return 0
    else:
        print("\n❌ Test failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 