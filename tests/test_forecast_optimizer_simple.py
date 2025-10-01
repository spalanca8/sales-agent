#!/usr/bin/env python3
"""
Simple test script for the Forecast Optimizer agent.
This script tests if the agent properly handles structured data requirements.
"""

import asyncio
import textwrap
from google.adk.runners import InMemoryRunner
from google.genai.types import Part, UserContent
from sales_agent.sub_agents.forecast_optimizer import forecast_optimizer_agent


async def test_forecast_optimizer():
    """Test the forecast optimizer agent with various inputs."""
    
    print("🧪 Testing Forecast Optimizer Agent - Structured Data Handling\n")
    
    # Create test runner
    runner = InMemoryRunner(agent=forecast_optimizer_agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="test_user"
    )
    
    # Test 1: Missing essential information
    print("=" * 80)
    print("TEST 1: Missing Essential Information")
    print("=" * 80)
    print("Input: 'Help me optimize our sales forecast'")
    print("\nExpected: Agent should reject and request missing information")
    print("-" * 80)
    
    response1 = await run_agent_test(runner, session, "Help me optimize our sales forecast")
    print(f"Response:\n{response1}")
    
    # Check if agent rejected the request
    if "missing" in response1.lower() or "essential" in response1.lower():
        print("\n✅ PASS: Agent correctly rejected incomplete request")
    else:
        print("\n❌ FAIL: Agent should have rejected incomplete request")
    
    # Test 2: Complete essential information
    print("\n" + "=" * 80)
    print("TEST 2: Complete Essential Information")
    print("=" * 80)
    print("Input: All required information provided")
    print("\nExpected: Agent should provide comprehensive analysis")
    print("-" * 80)
    
    input2 = textwrap.dedent("""
        Forecast Focus Area: Skincare products, North America, Q4 2024
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
        Data Sources Available: Real-time sales data, market intelligence, historical performance data, promotional and campaign data
    """).strip()
    
    response2 = await run_agent_test(runner, session, input2)
    print(f"Response:\n{response2}")
    
    # Check if agent provided comprehensive analysis
    if "executive summary" in response2.lower() and "forecast optimization recommendations" in response2.lower():
        print("\n✅ PASS: Agent provided comprehensive analysis")
    else:
        print("\n❌ FAIL: Agent should have provided comprehensive analysis")
    
    # Test 3: Check if agent references provided data
    print("\n" + "=" * 80)
    print("TEST 3: Data Integration Check")
    print("=" * 80)
    print("Checking if agent references the provided information...")
    
    data_references = []
    if "skincare" in response2.lower():
        data_references.append("✅ References product category (skincare)")
    else:
        data_references.append("❌ Missing product category reference")
    
    if "north america" in response2.lower():
        data_references.append("✅ References geographic region (North America)")
    else:
        data_references.append("❌ Missing geographic region reference")
    
    if "q4 2024" in response2.lower():
        data_references.append("✅ References time horizon (Q4 2024)")
    else:
        data_references.append("❌ Missing time horizon reference")
    
    if "15%" in response2:
        data_references.append("✅ References performance target (15%)")
    else:
        data_references.append("❌ Missing performance target reference")
    
    if "90%" in response2:
        data_references.append("✅ References accuracy target (90%)")
    else:
        data_references.append("❌ Missing accuracy target reference")
    
    for ref in data_references:
        print(f"  {ref}")
    
    # Test 4: Check structured output format
    print("\n" + "=" * 80)
    print("TEST 4: Structured Output Format Check")
    print("=" * 80)
    print("Checking if agent follows required output format...")
    
    required_sections = [
        "executive summary",
        "current forecast performance analysis", 
        "real-time data insights",
        "risk assessment & mitigation",
        "forecast optimization recommendations",
        "target achievement strategies",
        "implementation roadmap",
        "success metrics & monitoring"
    ]
    
    format_check = []
    for section in required_sections:
        if section in response2.lower():
            format_check.append(f"✅ {section}")
        else:
            format_check.append(f"❌ Missing: {section}")
    
    for check in format_check:
        print(f"  {check}")
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    total_tests = 4
    passed_tests = 0
    
    # Count passed tests
    if "missing" in response1.lower() or "essential" in response1.lower():
        passed_tests += 1
    if "executive summary" in response2.lower() and "forecast optimization recommendations" in response2.lower():
        passed_tests += 1
    if "skincare" in response2.lower() and "north america" in response2.lower():
        passed_tests += 1
    
    section_count = sum(1 for section in required_sections if section in response2.lower())
    if section_count >= 6:  # At least 6 out of 8 sections
        passed_tests += 1
    
    print(f"Tests Passed: {passed_tests}/{total_tests}")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! The agent is properly handling structured data.")
    else:
        print("⚠️  Some tests failed. Check the agent's prompt and implementation.")
    
    print("\n" + "=" * 80)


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


if __name__ == "__main__":
    print("🧪 Simple Forecast Optimizer Agent Test")
    print("This script tests if the agent properly handles structured data requirements.\n")
    
    try:
        asyncio.run(test_forecast_optimizer())
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        print("\nMake sure you have:")
        print("1. Set up your Google ADK environment")
        print("2. Have the required API keys configured")
        print("3. The sales_agent module is properly installed") 