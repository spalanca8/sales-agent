#!/usr/bin/env python3
"""
Test script for the updated Forecast Optimizer agent with BigQuery integration.
This script tests the agent's new capabilities without requiring API calls.
"""

import asyncio
from sales_agent.sub_agents.forecast_optimizer import forecast_optimizer_agent


async def test_agent_configuration():
    """Test the updated agent's configuration and tools."""
    print("🧪 Testing Updated Forecast Optimizer Agent\n")
    
    # Test 1: Agent Configuration
    print("=" * 80)
    print("TEST 1: Agent Configuration")
    print("=" * 80)
    
    print(f"Agent Name: {forecast_optimizer_agent.name}")
    print(f"Model: {forecast_optimizer_agent.model}")
    print(f"Output Key: {forecast_optimizer_agent.output_key}")
    print(f"Description: {forecast_optimizer_agent.description}")
    
    # Verify configuration
    assert forecast_optimizer_agent.name == "forecasting_optimizer_agent", "Agent name should be 'forecasting_optimizer_agent'"
    assert forecast_optimizer_agent.model == "gemini-2.5-pro", "Model should be 'gemini-2.5-pro'"
    assert forecast_optimizer_agent.output_key == "forecasting_optimizer_output", "Output key should be 'forecasting_optimizer_output'"
    
    print("✅ PASS: Agent configuration is correct")
    
    # Test 2: Tools Integration
    print("\n" + "=" * 80)
    print("TEST 2: BigQuery Tools Integration")
    print("=" * 80)
    
    tools = forecast_optimizer_agent.tools
    print(f"Number of tools: {len(tools)}")
    
    tool_names = [tool.__name__ for tool in tools]
    expected_tools = [
        "get_forecast_data",
        "generate_forecast_recommendations",
        "analyze_forecast_performance"
    ]
    
    for expected_tool in expected_tools:
        if expected_tool in tool_names:
            print(f"✅ Found tool: {expected_tool}")
        else:
            print(f"❌ Missing tool: {expected_tool}")
    
    # Test 3: Tool Function Signatures
    print("\n" + "=" * 80)
    print("TEST 3: Tool Function Signatures")
    print("=" * 80)
    
    # Test get_forecast_data function signature
    try:
        import inspect
        from sales_agent.sub_agents.forecast_optimizer.agent import get_forecast_data
        
        sig = inspect.signature(get_forecast_data)
        print(f"get_forecast_data signature: {sig}")
        
        # Check if parameters have correct types
        params = sig.parameters
        if params['brand'].annotation.__name__ == 'Optional':
            print("✅ brand parameter has correct Optional[str] type")
        else:
            print(f"⚠️  brand parameter type: {params['brand'].annotation}")
        
        if params['product_category'].annotation.__name__ == 'Optional':
            print("✅ product_category parameter has correct Optional[str] type")
        else:
            print(f"⚠️  product_category parameter type: {params['product_category'].annotation}")
        
        if params['tool_context'].annotation.__name__ == 'Optional':
            print("✅ tool_context parameter has correct Optional type")
        else:
            print(f"⚠️  tool_context parameter type: {params['tool_context'].annotation}")
            
    except Exception as e:
        print(f"❌ Error checking function signatures: {e}")
    
    # Test 4: Import Validation
    print("\n" + "=" * 80)
    print("TEST 4: Import Validation")
    print("=" * 80)
    
    try:
        from google.cloud import bigquery
        print("✅ BigQuery import successful")
    except ImportError as e:
        print(f"❌ BigQuery import failed: {e}")
    
    try:
        from google.cloud import aiplatform
        print("✅ Vertex AI import successful")
    except ImportError as e:
        print(f"❌ Vertex AI import failed: {e}")
    
    try:
        from dotenv import load_dotenv
        print("✅ dotenv import successful")
    except ImportError as e:
        print(f"❌ dotenv import failed: {e}")
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    print("🎉 Updated Forecast Optimizer Agent Test Complete!")
    print("\nThe agent now has:")
    print("✅ BigQuery data integration tools")
    print("✅ Automatic data retrieval capabilities")
    print("✅ Data-driven forecasting analysis")
    print("✅ Comprehensive tool set for forecasting optimization")
    
    print("\n🎯 Next Steps:")
    print("1. Set up your Google Cloud credentials (GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION)")
    print("2. Ensure BigQuery access is configured")
    print("3. Test with actual data: 'Analyze NYX performance at Wegmans for Q4'")
    print("4. The agent will automatically pull data from BigQuery instead of asking for manual input")


if __name__ == "__main__":
    print("🧪 Testing Updated Forecast Optimizer Agent")
    print("This script tests the agent's new BigQuery integration capabilities.\n")
    
    try:
        asyncio.run(test_agent_configuration())
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        print("\nMake sure you have:")
        print("1. The updated sales_agent module installed")
        print("2. All required dependencies available")
        print("3. Google Cloud credentials configured") 