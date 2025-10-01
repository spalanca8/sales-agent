# Testing Forecast Optimizer Agent - Structured Data Handling

This document explains how to test if the `forecast_optimizer` agent is properly considering the structured data it needs to take into account when coming up with responses.

## Overview

The `forecast_optimizer` agent is designed to work with specific structured data requirements. It should:
1. **Reject incomplete requests** that lack essential information
2. **Provide comprehensive analysis** when all required data is present
3. **Integrate provided data** into recommendations
4. **Follow structured output format** requirements

## Essential Information Requirements

The agent requires these three pieces of information to proceed with analysis:

### 1. Forecast Focus Area
- **Product categories**: Skincare, Haircare, Makeup, Fragrances
- **Geographic regions**: North America, Europe, Asia-Pacific, Global
- **Time horizons**: Short-term (1-3 months), Medium-term (3-12 months), Long-term (1+ years)
- **Business units/brands**: Lancôme, Garnier, Maybelline, L'Oréal Paris

### 2. Performance Objectives
- **Target achievement**: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
- **Risk management**: Identify and mitigate supply chain risks, optimize inventory levels
- **Market opportunities**: Capture emerging market trends, optimize promotional timing

### 3. Data Sources Available
- **Real-time sales data** availability
- **Market intelligence** and trend data
- **External factors**: economic indicators, weather, social trends
- **Historical performance data**
- **Promotional and campaign data**
- **Supply chain and inventory data**

## Testing Approaches

### 1. Automated Tests (`test_forecast_optimizer.py`)

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/test_forecast_optimizer.py -v

# Run specific test
pytest tests/test_forecast_optimizer.py::test_missing_essential_information -v

# Run with detailed output
pytest tests/test_forecast_optimizer.py -v -s
```

**Test Coverage:**
- ✅ Missing essential information handling
- ✅ Specific missing field identification
- ✅ Complete information processing
- ✅ Structured output format validation
- ✅ L'Oreal context integration
- ✅ Data-driven recommendations
- ✅ Optional information enhancement
- ✅ Consistent rejection of incomplete requests

### 2. Manual Testing (`test_forecast_optimizer_manual.py`)

Run interactive tests to see agent responses:

```bash
python test_forecast_optimizer_manual.py
```

This script tests:
- **Test 1**: Missing essential information (should reject)
- **Test 2**: Missing forecast focus area (should request specifically)
- **Test 3**: Complete essential information (should provide analysis)
- **Test 4**: With optional information (should enhance analysis)

### 3. Direct Agent Testing

Test the agent directly through the orchestrator:

```python
from sales_agent.agent import sales_agent
from google.adk.runners import InMemoryRunner

# Test incomplete request
response = await test_agent("Help me with forecasting")
# Should reject and request missing information

# Test complete request
response = await test_agent("""
    Forecast Focus Area: Skincare products, North America, Q4 2024
    Performance Objectives: Exceed Q4 targets by 15%
    Data Sources Available: Real-time sales data, market intelligence
""")
# Should provide comprehensive analysis
```

## What to Look For

### ✅ Successful Data Integration
When the agent receives complete information, verify it:
- References specific product categories, regions, and timeframes
- Incorporates performance targets and objectives
- Uses available data sources in analysis
- Considers L'Oreal CPD context
- Provides actionable recommendations

### ❌ Proper Rejection of Incomplete Data
When information is missing, verify the agent:
- Does NOT proceed with full analysis
- Specifically identifies what's missing
- Requests the calling agent to obtain missing details
- Maintains professional tone while rejecting

### 📋 Structured Output Compliance
Verify the agent includes all required sections:
1. Executive Summary
2. Current Forecast Performance Analysis
3. Real-Time Data Insights
4. Risk Assessment & Mitigation
5. Forecast Optimization Recommendations
6. Target Achievement Strategies
7. Implementation Roadmap
8. Success Metrics & Monitoring

## Example Test Cases

### Test Case 1: Missing Essential Information
**Input:** "Help me optimize our sales forecast"
**Expected:** Agent rejects and lists missing essential information
**Verification:** Response should contain "missing", "essential", and specific field names

### Test Case 2: Complete Information
**Input:** 
```
Forecast Focus Area: Skincare products, North America, Q4 2024
Performance Objectives: Exceed Q4 targets by 15%, improve forecast accuracy to 90%+
Data Sources Available: Real-time sales data, market intelligence, historical performance data
```
**Expected:** Comprehensive analysis with all required sections
**Verification:** Response should reference provided data and include structured sections

### Test Case 3: Enhanced with Optional Information
**Input:** Complete essential + optional context (methodology, constraints, patterns)
**Expected:** Enhanced analysis using optional information
**Verification:** Response should reference and incorporate additional context

## Troubleshooting

### Common Issues
1. **Agent proceeds with incomplete data**: Check prompt compliance
2. **Missing structured sections**: Verify output format requirements
3. **Generic responses**: Ensure L'Oreal context integration
4. **No data integration**: Verify input parsing and usage

### Debug Steps
1. Run manual tests to see actual responses
2. Check agent prompt for structured data requirements
3. Verify agent is using the correct prompt
4. Test with minimal vs. complete information sets

## Integration Testing

Test the agent through the orchestrator to ensure:
- Proper routing to forecast_optimizer
- Context preservation between agents
- Synthesized results from multiple agents
- Consistent structured data handling

```bash
# Test through main sales agent
pytest tests/test_agents.py -v
```

## Success Criteria

The forecast_optimizer agent is working correctly when it:

1. **Consistently rejects** requests missing essential information
2. **Provides comprehensive analysis** when all required data is present
3. **Integrates provided data** into specific, actionable recommendations
4. **Follows structured output format** with all required sections
5. **Maintains L'Oreal CPD context** throughout responses
6. **Uses optional information** to enhance analysis when available
7. **Provides clear rationale** for all recommendations
8. **Delivers actionable insights** with implementation guidance 