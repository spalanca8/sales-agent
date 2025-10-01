#!/usr/bin/env python3
"""
Manual test script for the Forecast Optimizer agent.
Run this to interactively test if the agent properly handles structured data requirements.
"""

import asyncio
import textwrap
from google.adk.runners import InMemoryRunner
from google.genai.types import Part, UserContent
from sales_agent.sub_agents.forecast_optimizer import forecast_optimizer_agent


async def test_forecast_optimizer():
    """Test the forecast optimizer agent with various inputs."""
    
    # Create test runner
    runner = InMemoryRunner(agent=forecast_optimizer_agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="test_user"
    )
    
    print("🧪 Testing Forecast Optimizer Agent - Structured Data Handling\n")
    
    # Test 1: Missing essential information
    print("=" * 80)
    print("TEST 1: Missing Essential Information")
    print("=" * 80)
    print("Input: 'Help me optimize our sales forecast'")
    print("\nExpected: Agent should reject and request missing information")
    print("-" * 80)
    
    response1 = await run_agent_test(runner, session, "Help me optimize our sales forecast")
    print(f"Response:\n{response1}")
    
    # Test 2: Missing forecast focus area
    print("\n" + "=" * 80)
    print("TEST 2: Missing Forecast Focus Area")
    print("=" * 80)
    print("Input: Partial information (missing forecast focus area)")
    print("\nExpected: Agent should specifically request forecast focus area")
    print("-" * 80)
    
    input2 = textwrap.dedent("""
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
        Data Sources Available: Real-time sales data, market intelligence, historical performance data
    """).strip()
    
    response2 = await run_agent_test(runner, session, input2)
    print(f"Response:\n{response2}")
    
    # Test 3: Complete essential information
    print("\n" + "=" * 80)
    print("TEST 3: Complete Essential Information")
    print("=" * 80)
    print("Input: All required information provided")
    print("\nExpected: Agent should provide comprehensive analysis")
    print("-" * 80)
    
    input3 = textwrap.dedent("""
        Forecast Focus Area: Skincare products, North America, Q4 2024
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
        Data Sources Available: Real-time sales data, market intelligence, historical performance data, promotional and campaign data
    """).strip()
    
    response3 = await run_agent_test(runner, session, input3)
    print(f"Response:\n{response3}")
    
    # Test 4: With optional information
    print("\n" + "=" * 80)
    print("TEST 4: With Optional Information")
    print("=" * 80)
    print("Input: Essential + optional information")
    print("\nExpected: Agent should use optional info to enhance analysis")
    print("-" * 80)
    
    input4 = textwrap.dedent("""
        Forecast Focus Area: Haircare products, Europe, Medium-term (3-12 months)
        Performance Objectives: Reduce forecast variance by 25%, identify and mitigate supply chain risks
        Data Sources Available: Real-time sales data, market intelligence, supply chain and inventory data, external factors
        
        Additional Context: Current forecasting methodology shows 80% accuracy, seasonal patterns indicate 15% Q3-Q4 growth, 
        resource constraints limit major system changes, risk tolerance is conservative
    """).strip()
    
    response4 = await run_agent_test(runner, session, input4)
    print(f"Response:\n{response4}")
    
    print("\n" + "=" * 80)
    print("TESTING COMPLETE")
    print("=" * 80)


async def run_agent_test(runner, session, user_input):
    """Helper function to run the agent and get response."""
    content = UserContent(parts=[Part(text=user_input)])
    response = ""
    async for event in runner.run_async(
        user_id=session.user_id,
        session_id=session.id,
        new_message=content,
    ):
        if event.content.parts and event.content.parts[0].text:
            response = event.content.parts[0].text
    return response


def print_test_summary():
    """Print a summary of what the tests are checking."""
    print("""
📋 TEST SUMMARY - Forecast Optimizer Agent Structured Data Handling

The tests verify that the agent:

✅ REJECTS incomplete requests and specifically identifies missing information:
   - Forecast Focus Area (product categories, regions, time horizons, business units)
   - Performance Objectives (targets, risk management, opportunities)
   - Data Sources Available (real-time data, market intelligence, external factors)

✅ PROVIDES comprehensive analysis when all essential information is present:
   - Executive Summary
   - Current Forecast Performance Analysis
   - Real-Time Data Insights
   - Risk Assessment & Mitigation
   - Forecast Optimization Recommendations
   - Target Achievement Strategies
   - Implementation Roadmap
   - Success Metrics & Monitoring

✅ INTEGRATES provided data into recommendations:
   - References specific product categories, regions, and timeframes
   - Incorporates performance targets and objectives
   - Uses available data sources in analysis
   - Considers L'Oreal CPD context and beauty industry insights

✅ ENHANCES analysis with optional information when provided:
   - Current methodology and accuracy metrics
   - Historical performance patterns
   - Resource constraints and risk tolerance
   - Seasonal patterns and market conditions

✅ PRODUCES actionable, data-driven recommendations with clear rationale
""")


if __name__ == "__main__":
    print_test_summary()
    print("\nPress Enter to run the tests...")
    input()
    
    asyncio.run(test_forecast_optimizer()) 