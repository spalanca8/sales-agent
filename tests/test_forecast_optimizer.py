# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Test cases for the Forecast Optimizer agent to verify structured data handling."""

import textwrap
import pytest
from google.adk.runners import InMemoryRunner
from google.genai.types import Part, UserContent
from sales_agent.sub_agents.forecast_optimizer import forecast_optimizer_agent

# pytest_plugins = ("pytest_asyncio",)  # Uncomment if pytest-asyncio is installed


@pytest.fixture
def runner():
    """Create a test runner for the forecast optimizer agent."""
    return InMemoryRunner(agent=forecast_optimizer_agent)


@pytest.fixture
def session(runner):
    """Create a test session."""
    import asyncio
    
    async def _create_session():
        return await runner.session_service.create_session(
            app_name=runner.app_name, user_id="test_user"
        )
    
    return asyncio.run(_create_session())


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


def run_agent_test_sync(runner, session, user_input):
    """Synchronous helper function to run the agent and get response."""
    import asyncio
    
    async def _run():
        return await run_agent_test(runner, session, user_input)
    
    return asyncio.run(_run())


def test_missing_essential_information(runner, session):
    """Test that agent rejects requests with missing essential information."""
    user_input = "Help me optimize our sales forecast"
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should identify missing essential information
    assert "missing" in response.lower() or "essential" in response.lower()
    assert "forecast focus area" in response.lower() or "performance objectives" in response.lower()
    
    # Should not proceed with full analysis
    assert "executive summary" not in response.lower()
    assert "forecast optimization recommendations" not in response.lower()


def test_missing_forecast_focus_area(runner, session):
    """Test that agent identifies missing forecast focus area."""
    user_input = textwrap.dedent("""
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
        Data Sources Available: Real-time sales data, market intelligence, historical performance data
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should specifically mention missing forecast focus area
    assert "forecast focus area" in response.lower()
    assert "product categories" in response.lower() or "geographic regions" in response.lower()


def test_missing_performance_objectives(runner, session):
    """Test that agent identifies missing performance objectives."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Skincare products, North America, Q4 2024
        Data Sources Available: Real-time sales data, market intelligence, historical performance data
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should specifically mention missing performance objectives
    assert "performance objectives" in response.lower()
    assert "target achievement" in response.lower() or "risk management" in response.lower()


def test_missing_data_sources(runner, session):
    """Test that agent identifies missing data sources information."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Skincare products, North America, Q4 2024
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should specifically mention missing data sources
    assert "data sources" in response.lower()
    assert "real-time sales data" in response.lower() or "market intelligence" in response.lower()


def test_complete_essential_information(runner, session):
    """Test that agent provides comprehensive analysis when all essential information is present."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Skincare products, North America, Q4 2024
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
        Data Sources Available: Real-time sales data, market intelligence, historical performance data, promotional and campaign data
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should proceed with full analysis
    assert "executive summary" in response.lower()
    assert "forecast optimization recommendations" in response.lower()
    assert "target achievement strategies" in response.lower()
    
    # Should reference the provided information
    assert "skincare" in response.lower()
    assert "north america" in response.lower()
    assert "q4 2024" in response.lower()
    assert "15%" in response
    assert "90%" in response


def test_structured_output_format(runner, session):
    """Test that agent follows the required structured output format."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Haircare products, Europe, Medium-term (3-12 months)
        Performance Objectives: Reduce forecast variance by 25%, identify and mitigate supply chain risks
        Data Sources Available: Real-time sales data, market intelligence, supply chain and inventory data, external factors
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Check for required sections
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
    
    for section in required_sections:
        assert section in response.lower(), f"Missing required section: {section}"


def test_loreal_context_integration(runner, session):
    """Test that agent incorporates L'Oreal CPD specific context."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Makeup products, Asia-Pacific, Short-term (1-3 months)
        Performance Objectives: Optimize promotional timing, capture emerging market trends
        Data Sources Available: Real-time sales data, market intelligence, promotional and campaign data, external factors
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should reference L'Oreal specific context
    assert "l'oreal" in response.lower() or "loreal" in response.lower()
    assert "cpd" in response.lower() or "consumer products division" in response.lower()
    
    # Should reference beauty industry context
    beauty_terms = ["beauty", "personal care", "cosmetics", "makeup", "skincare", "haircare"]
    assert any(term in response.lower() for term in beauty_terms)


def test_data_driven_recommendations(runner, session):
    """Test that agent provides data-driven and evidence-based recommendations."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Fragrances, Global, Long-term (1+ years)
        Performance Objectives: Improve forecast accuracy to 95%+, expand into new segments
    Data Sources Available: Real-time sales data, market intelligence, historical performance data, external factors, competitive landscape
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should provide rationale for recommendations
    assert "because" in response.lower() or "rationale" in response.lower() or "evidence" in response.lower()
    
    # Should mention data analysis
    assert "data" in response.lower() or "analysis" in response.lower() or "insights" in response.lower()
    
    # Should be actionable
    assert "recommendations" in response.lower() or "strategies" in response.lower() or "actions" in response.lower()


def test_optional_information_enhancement(runner, session):
    """Test that agent uses optional information to enhance analysis when provided."""
    user_input = textwrap.dedent("""
        Forecast Focus Area: Skincare products, North America, Q4 2024
        Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
        Data Sources Available: Real-time sales data, market intelligence, historical performance data
        
        Additional Context: Current forecasting methodology shows 85% accuracy, seasonal patterns indicate 20% Q4 growth, 
        resource constraints limit major system changes, risk tolerance is moderate
    """).strip()
    
    response = run_agent_test_sync(runner, session, user_input)
    
    # Should reference the additional context
    assert "85%" in response
    assert "seasonal" in response.lower() or "q4 growth" in response.lower()
    assert "resource constraints" in response.lower() or "system changes" in response.lower()
    assert "risk tolerance" in response.lower() or "moderate" in response.lower()


def test_agent_rejects_incomplete_requests(runner, session):
    """Test that agent consistently rejects requests with incomplete essential information."""
    incomplete_requests = [
        "Help me with forecasting",
        "I need to optimize sales",
        "What should I do about Q4?",
        "How can I improve accuracy?",
        "Give me forecast recommendations"
    ]
    
    for request in incomplete_requests:
        response = run_agent_test_sync(runner, session, request)
        
        # Should not provide full analysis
        assert "executive summary" not in response.lower()
        assert "forecast optimization recommendations" not in response.lower()
        
        # Should request missing information
        assert "missing" in response.lower() or "essential" in response.lower() or "required" in response.lower()


if __name__ == "__main__":
    pytest.main([__file__]) 