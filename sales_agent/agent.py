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

"""Sales Agent Orchestrator to coordinate specialized sub-agents for comprehensive sales optimization."""

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from . import prompt
from .sub_agents.forecast_optimizer import forecast_optimizer_agent
from .sub_agents.strategy_copilot import strategy_copilot_agent
from .sub_agents.market_explorer import market_explorer_agent
from .sub_agents.outreach_optimizer import outreach_optimizer_agent
from .sub_agents.account_intelligence import account_intelligence_agent
from .sub_agents.growth_insight_engine import growth_insight_engine_agent
from .sub_agents.innovation_accelerator import innovation_accelerator_agent
from .sub_agents.opportunity_explorer import opportunity_explorer_agent

MODEL = "gemini-2.5-pro" 

sales_agent = LlmAgent(
    name="sales_agent",
    model=MODEL,
    description=(
        "AI-powered Sales Agent Orchestrator that coordinates specialized sub-agents "
        "for comprehensive sales strategy optimization, client engagement, forecast optimization, and market expansion. "
        "Intelligently routes requests to the most appropriate specialized agents and "
        "synthesizes results into strategic, actionable recommendations."
    ),
    instruction=prompt.SALES_AGENT_ORCHESTRATOR_PROMPT,
    tools=[
        AgentTool(agent=forecast_optimizer_agent),
        AgentTool(agent=strategy_copilot_agent),
        AgentTool(agent=market_explorer_agent),
        AgentTool(agent=outreach_optimizer_agent),
        AgentTool(agent=account_intelligence_agent),
        AgentTool(agent=growth_insight_engine_agent),
        AgentTool(agent=innovation_accelerator_agent),
        AgentTool(agent=opportunity_explorer_agent),
    ],
)

root_agent = sales_agent
