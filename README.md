# Sales Agent

## Overview

This AI-powered Sales Agent is an intelligent orchestration system designed to enhance sales strategy, client engagement, and revenue forecasting for businesses. The system employs a multi-agent architecture where a central orchestrator coordinates eight specialized sub-agents, each focusing on specific aspects of the sales lifecycle. The agents leverage BigQuery for centralized data access, providing data-driven insights and strategic recommendations across forecasting, market analysis, account intelligence, and client outreach optimization.

## Agent Details

The key features of the Sales Agent include:

| Feature | Description |
| --- | --- |
| **Interaction Type** | Conversational & Data-Driven |
| **Complexity**  | Advanced |
| **Agent Type**  | Multi-Agent Orchestrator |
| **Components**  | 8 Specialized Sub-Agents, BigQuery Integration, SARIMA Forecasting |
| **Vertical**  | Sales & Revenue Optimization |

### Agent Architecture

The Sales Agent orchestrator intelligently coordinates eight specialized sub-agents:

1. **Forecast Optimizer** - Advanced revenue forecasting using SARIMA models and BigQuery data
   - Creates revenue forecast models with statistical confidence intervals
   - Analyzes shelf space impact on sales
   - Provides forecast performance analytics
   - Generates strategic forecast recommendations

2. **Strategy Copilot** - Strategic planning and execution guidance
   - Develops comprehensive sales strategies
   - Provides tactical recommendations
   - Aligns strategies with business objectives

3. **Market Explorer** - Market analysis and competitive intelligence
   - Identifies market opportunities
   - Analyzes market trends and dynamics
   - Provides competitive landscape insights

4. **Outreach Optimizer** - Client communication and engagement optimization
   - Personalizes email outreach
   - Optimizes communication strategies
   - Enhances client engagement effectiveness

5. **Account Intelligence** - Deep account analysis and insights
   - Provides account-level intelligence
   - Identifies growth opportunities within accounts
   - Analyzes account health and risk factors

6. **Growth Insight Engine** - Revenue growth analysis and recommendations
   - Identifies growth drivers and barriers
   - Provides actionable growth strategies
   - Analyzes historical growth patterns

7. **Innovation Accelerator** - Product innovation and market opportunities
   - Identifies innovation opportunities
   - Analyzes product-market fit
   - Recommends new product strategies

8. **Opportunity Explorer** - Sales opportunity identification and qualification
   - Discovers new sales opportunities
   - Qualifies and prioritizes opportunities
   - Provides opportunity intelligence

### Data Integration

The system integrates with **Google BigQuery** for centralized data access, including:
- Nielsen POS (Point of Sale) data
- Campaign performance data
- Performance KPIs
- Customer segmentation data
- Market trend data

## Setup and Installation

1. **Prerequisites**

   * Python 3.9+
   * Poetry
      * For dependency management and packaging. Please follow the
         instructions on the official
         [Poetry website](https://python-poetry.org/docs/) for installation.

      ```bash
      pip install poetry
      ```

   * A project on Google Cloud Platform
   * Google Cloud CLI
      * For installation, please follow the instruction on the official
         [Google Cloud website](https://cloud.google.com/sdk/docs/install).

2. **Installation**

   ```bash
   # Clone this repository
   git clone <repository-url>
   cd sales_agent
   
   # Install the package and dependencies
   poetry install
   ```

3. **Configuration**

   * Set up Google Cloud credentials.

      * You may set the following environment variables in your shell, or in
         a `.env` file instead.

      ```bash
      export GOOGLE_GENAI_USE_VERTEXAI=true
      export GOOGLE_CLOUD_PROJECT=<your-project-id>
      export GOOGLE_CLOUD_LOCATION=<your-project-location>
      export GOOGLE_CLOUD_STORAGE_BUCKET=<your-storage-bucket>  # Only required for deployment
      
      # BigQuery Configuration
      export BIGQUERY_DATASET_ID=<your-dataset-id>
      export BIGQUERY_TABLE_NIELSEN=<nielsen-table-name>
      export BIGQUERY_TABLE_CAMPAIGNS=<campaigns-table-name>
      export BIGQUERY_TABLE_KPIS=<kpis-table-name>
      ```

   * Authenticate your GCloud account.

      ```bash
      gcloud auth application-default login
      gcloud auth application-default set-quota-project $GOOGLE_CLOUD_PROJECT
      ```

## Running the Agent

**Using `adk`**

ADK provides convenient ways to bring up agents locally and interact with them.
You may talk to the agent using the CLI:

```bash
adk run sales_agent
```

Or on a web interface:

```bash
adk web
```

The command `adk web` will start a web server on your machine and print the URL.
You may open the URL, select "sales_agent" in the top-left drop-down menu, and
a chatbot interface will appear on the right. The conversation is initially
blank. Here are some example requests you may ask the Sales Agent:

**Example Queries:**

```
# Forecasting
"Create a revenue forecast for Meijer for the next 12 months for L'Oréal Paris products"

# Market Analysis
"Analyze market opportunities for Garnier products at Target"

# Account Intelligence
"Provide account intelligence for our Walmart partnership"

# Strategy Development
"Develop a growth strategy for expanding NYX products at Ulta"

# Outreach Optimization
"Optimize email outreach for our Q4 promotional campaign"
```

### Example Interaction

Below is an example interaction with the Sales Agent:

```
user: Create a revenue forecast for Meijer for L'Oréal Paris for the next 6 months

The agent will:
1. Retrieve historical sales data from BigQuery
2. Apply SARIMA forecasting models
3. Generate confidence intervals
4. Create visual forecasts with trends
5. Provide strategic recommendations based on the forecast

Sample response:
"I've created a comprehensive 6-month revenue forecast for L'Oréal Paris at Meijer. 
The SARIMA model shows:
- Expected revenue growth of 12% over the forecast period
- Strong seasonal patterns in Q4
- 95% confidence interval: $2.3M - $2.8M
- Recommendation: Increase inventory by 15% for Q4 to capture seasonal demand"
```

## Running Tests

For running tests and evaluation, install the extra dependencies:

```bash
poetry install --with dev
```

Then the tests can be run from the `sales_agent` directory using the `pytest` module:

```bash
# Run unit tests
python3 -m pytest tests/

# Run specific test files
python3 -m pytest tests/test_forecast_optimizer.py
python3 -m pytest tests/test_agents.py

# Run evaluation
python3 -m pytest eval/
```

Available test suites:
- `test_forecast_optimizer.py` - Tests forecasting models and predictions
- `test_agents.py` - Tests agent orchestration and sub-agent coordination
- `test_orchestrator.py` - Tests the main orchestrator logic
- `test_outreach_optimizer.py` - Tests email and communication optimization

## Deployment

The Sales Agent can be deployed to Vertex AI Agent Engine using the following commands:

```bash
poetry install --with deployment
python3 deployment/deploy.py --create
```

When the deployment finishes, it will print a line like this:

```
Created remote agent: projects/<PROJECT_NUMBER>/locations/<PROJECT_LOCATION>/reasoningEngines/<AGENT_ENGINE_ID>
```

If you forgot the AGENT_ENGINE_ID, you can list existing agents using:

```bash
python3 deployment/deploy.py --list
```

The output will be like:

```
All remote agents:

123456789 ("sales_agent")
- Create time: 2025-05-12 12:45:36.342561+00:00
- Update time: 2025-05-12 12:47:01.453252+00:00
```

You may interact with the deployed agent using the `test_deployment.py` script:

```bash
export USER_ID=<any string>
python3 deployment/test_deployment.py --resource_id=${AGENT_ENGINE_ID} --user_id=${USER_ID}
```

To delete the deployed agent, you may run the following command:

```bash
python3 deployment/deploy.py --delete --resource_id=${AGENT_ENGINE_ID}
```

## Key Features

### Advanced Forecasting
- **SARIMA Models**: Statistical time series forecasting with seasonal components
- **Confidence Intervals**: 95% confidence intervals for revenue predictions
- **Scenario Analysis**: Conservative, moderate, and optimistic forecast scenarios
- **Shelf Space Impact**: Analyze revenue impact of shelf space changes

### Data-Driven Insights
- **BigQuery Integration**: Centralized access to Nielsen POS data, campaigns, and KPIs
- **Real-time Analytics**: Up-to-date market and sales performance data
- **Multi-source Correlation**: Combine campaign, sales, and market data for insights

### Intelligent Orchestration
- **Multi-Agent Coordination**: Seamlessly routes requests to specialized sub-agents
- **Contextual Understanding**: Analyzes queries to engage the most appropriate agents
- **Synthesized Recommendations**: Combines insights from multiple agents into actionable strategies

## Customization

The Sales Agent platform is designed with flexibility for customization:

1. **Add Custom Sub-Agents**: Extend the system with domain-specific agents
   - Create new sub-agents in `sales_agent/sub_agents/`
   - Register them in the main orchestrator

2. **Enhanced Data Sources**: Integrate additional data sources beyond BigQuery
   - Add connectors in `sales_agent/` directory
   - Update agents to leverage new data sources

3. **Advanced Analytics**: Implement additional forecasting models
   - Enhance `forecast_optimizer` with ML models (Prophet, LSTM, etc.)
   - Add custom statistical analysis methods

4. **Workflow Automation**: Create automated sales workflows
   - Implement scheduled forecasting runs
   - Set up automated alert systems for anomaly detection

5. **Custom Tools**: Add specialized tools for your business needs
   - CRM integration for account management
   - Marketing automation platform integration
   - Custom reporting and visualization tools

## Architecture

```
sales_agent (Orchestrator)
├── forecast_optimizer (SARIMA, Revenue Forecasting)
├── strategy_copilot (Strategic Planning)
├── market_explorer (Market Analysis)
├── outreach_optimizer (Email & Communication)
├── account_intelligence (Account Insights)
├── growth_insight_engine (Growth Analysis)
├── innovation_accelerator (Product Innovation)
└── opportunity_explorer (Opportunity Discovery)

BigQuery Data Sources
├── Nielsen POS Data
├── Campaign Data
├── Performance KPIs
└── Segmentation Data
```

## License

This project is licensed under the Apache License 2.0 - see the LICENSE file for details.
