#!/usr/bin/env python3
"""
Mock test script for the Forecast Optimizer agent.
This script tests the agent's configuration and prompt without making API calls.
"""

import textwrap
from sales_agent.sub_agents.forecast_optimizer import forecast_optimizer_agent
from sales_agent.sub_agents.forecast_optimizer import prompt


def test_agent_configuration():
    """Test the agent's basic configuration."""
    print("🧪 Testing Forecast Optimizer Agent Configuration\n")
    
    # Test 1: Agent Configuration
    print("=" * 80)
    print("TEST 1: Agent Configuration")
    print("=" * 80)
    
    print(f"Agent Name: {forecast_optimizer_agent.name}")
    print(f"Model: {forecast_optimizer_agent.model}")
    print(f"Output Key: {forecast_optimizer_agent.output_key}")
    
    # Verify basic configuration
    assert forecast_optimizer_agent.name == "forecasting_optimizer_agent", "Agent name should be 'forecasting_optimizer_agent'"
    assert forecast_optimizer_agent.model == "gemini-2.5-pro", "Model should be 'gemini-2.5-pro'"
    assert forecast_optimizer_agent.output_key == "forecasting_optimizer_output", "Output key should be 'forecasting_optimizer_output'"
    
    print("✅ PASS: Agent configuration is correct")
    
    # Test 2: Prompt Content Analysis
    print("\n" + "=" * 80)
    print("TEST 2: Prompt Content Analysis")
    print("=" * 80)
    
    prompt_text = prompt.FORECAST_OPTIMIZER_PROMPT
    
    # Check if prompt contains essential requirements
    essential_requirements = [
        "Forecast Focus Area",
        "Performance Objectives", 
        "Data Sources Available"
    ]
    
    for requirement in essential_requirements:
        if requirement in prompt_text:
            print(f"✅ Found requirement: {requirement}")
        else:
            print(f"❌ Missing requirement: {requirement}")
    
    # Check if prompt contains structured output requirements
    output_sections = [
        "Executive Summary",
        "Current Forecast Performance Analysis",
        "Real-Time Data Insights",
        "Risk Assessment & Mitigation",
        "Forecast Optimization Recommendations",
        "Target Achievement Strategies",
        "Implementation Roadmap",
        "Success Metrics & Monitoring"
    ]
    
    print("\nChecking structured output requirements:")
    for section in output_sections:
        if section in prompt_text:
            print(f"✅ Found section: {section}")
        else:
            print(f"❌ Missing section: {section}")
    
    # Test 3: L'Oreal Context Integration
    print("\n" + "=" * 80)
    print("TEST 3: L'Oreal Context Integration")
    print("=" * 80)
    
    loreal_context = [
        "L'Oreal",
        "CPD",
        "Consumer Products Division",
        "beauty",
        "personal care"
    ]
    
    for context in loreal_context:
        if context.lower() in prompt_text.lower():
            print(f"✅ Found context: {context}")
        else:
            print(f"❌ Missing context: {context}")
    
    # Test 4: Input Validation Logic
    print("\n" + "=" * 80)
    print("TEST 4: Input Validation Logic")
    print("=" * 80)
    
    validation_keywords = [
        "Essential Information",
        "Required for forecast optimization analysis",
        "DO NOT proceed with full forecast optimization analysis",
        "Formulate a response listing specific missing essential information",
        "Request the calling agent to obtain the missing details"
    ]
    
    for keyword in validation_keywords:
        if keyword in prompt_text:
            print(f"✅ Found validation logic: {keyword}")
        else:
            print(f"❌ Missing validation logic: {keyword}")
    
    # Test 5: Prompt Length and Structure
    print("\n" + "=" * 80)
    print("TEST 5: Prompt Length and Structure")
    print("=" * 80)
    
    prompt_lines = prompt_text.split('\n')
    prompt_length = len(prompt_text)
    
    print(f"Prompt length: {prompt_length} characters")
    print(f"Prompt lines: {len(prompt_lines)} lines")
    
    if prompt_length > 1000:
        print("✅ PASS: Prompt is sufficiently detailed")
    else:
        print("⚠️  WARNING: Prompt may be too short")
    
    # Check for proper formatting
    if "Role:" in prompt_text and "Objective:" in prompt_text:
        print("✅ PASS: Prompt has proper structure with Role and Objective sections")
    else:
        print("❌ FAIL: Prompt missing proper structure")
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    total_checks = len(essential_requirements) + len(output_sections) + len(loreal_context) + len(validation_keywords)
    passed_checks = 0
    
    # Count passed checks
    for requirement in essential_requirements:
        if requirement in prompt_text:
            passed_checks += 1
    
    for section in output_sections:
        if section in prompt_text:
            passed_checks += 1
    
    for context in loreal_context:
        if context.lower() in prompt_text.lower():
            passed_checks += 1
    
    for keyword in validation_keywords:
        if keyword in prompt_text:
            passed_checks += 1
    
    print(f"Configuration Checks: 1/1 ✅")
    print(f"Content Checks: {passed_checks}/{total_checks}")
    
    overall_score = (passed_checks / total_checks) * 100
    print(f"Overall Score: {overall_score:.1f}%")
    
    if overall_score >= 90:
        print("🎉 Excellent! The agent prompt is well-configured for structured data handling.")
    elif overall_score >= 75:
        print("✅ Good! The agent prompt has most requirements covered.")
    else:
        print("⚠️  The agent prompt needs improvement for structured data handling.")
    
    print("\n" + "=" * 80)


def test_prompt_specific_requirements():
    """Test specific prompt requirements in detail."""
    print("\n🔍 Detailed Prompt Analysis\n")
    
    prompt_text = prompt.FORECAST_OPTIMIZER_PROMPT
    
    # Check essential information handling
    print("Essential Information Handling:")
    essential_section = prompt_text.split("Essential Information (Required for forecast optimization analysis):")[1].split("Optional Information")[0]
    
    required_fields = [
        "Forecast Focus Area",
        "Performance Objectives", 
        "Data Sources Available"
    ]
    
    for field in required_fields:
        if field in essential_section:
            print(f"  ✅ {field}: Properly defined")
        else:
            print(f"  ❌ {field}: Missing or incomplete")
    
    # Check input validation procedure
    print("\nInput Validation Procedure:")
    validation_section = prompt_text.split("Procedure for Handling Input:")[1].split("Forecast Optimization Analysis Process")[0]
    
    validation_steps = [
        "Check for Essential Information",
        "DO NOT proceed with full forecast optimization analysis",
        "Formulate a response listing specific missing essential information",
        "Request the calling agent to obtain the missing details"
    ]
    
    for step in validation_steps:
        if step in validation_section:
            print(f"  ✅ {step}: Properly implemented")
        else:
            print(f"  ❌ {step}: Missing or incomplete")
    
    # Check output format requirements
    print("\nOutput Format Requirements:")
    output_section = prompt_text.split("Output Requirements:")[1].split("Tone & Style")[0]
    
    format_requirements = [
        "Structured, data-driven forecast optimization report",
        "clear sections",
        "actionable insights"
    ]
    
    for req in format_requirements:
        if req.lower() in output_section.lower():
            print(f"  ✅ {req}: Properly specified")
        else:
            print(f"  ❌ {req}: Missing or incomplete")


if __name__ == "__main__":
    print("🧪 Mock Forecast Optimizer Agent Test")
    print("This script tests the agent's configuration and prompt without API calls.\n")
    
    try:
        test_agent_configuration()
        test_prompt_specific_requirements()
        
        print("\n🎯 Next Steps:")
        print("1. If all tests pass, your agent is properly configured")
        print("2. To test actual responses, set your GOOGLE_API_KEY environment variable")
        print("3. Then run: python test_forecast_optimizer_simple.py")
        
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        print("\nMake sure you have:")
        print("1. The sales_agent module is properly installed")
        print("2. All required dependencies are available") 