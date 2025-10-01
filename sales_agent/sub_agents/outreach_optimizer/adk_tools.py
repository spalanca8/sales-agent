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

"""ADK Tool wrappers for the Outreach Optimizer Agent."""

from typing import Dict, List, Any
from google.adk.tools import BaseTool
from .tools import GmailService, OutreachOptimizer, ClientDataManager


class SendOptimizedEmailTool(BaseTool):
    """Tool for sending optimized outreach emails via Gmail."""
    
    def __init__(self):
        super().__init__(name="send_optimized_email", description="Send a personalized and optimized outreach email to a client via Gmail")
        self.gmail_service = GmailService()
        self.outreach_optimizer = OutreachOptimizer()
    
    def run(self, client_email: str, client_profile: Dict[str, Any], 
            message_templates: List[str], **kwargs) -> Dict[str, Any]:
        """Send an optimized outreach email."""
        try:
            # Optimize the message for the client
            optimized_message = self.outreach_optimizer.optimize_messaging(
                client_profile, message_templates
            )
            
            # Send the email
            result = self.gmail_service.send_email(
                to=client_email,
                subject=optimized_message['subject_line'],
                body=optimized_message['body_content']
            )
            
            if result['success']:
                return {
                    'success': True,
                    'message': 'Email sent successfully',
                    'message_id': result['message_id'],
                    'optimized_content': optimized_message
                }
            else:
                return {
                    'success': False,
                    'error': result['error']
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class AnalyzeClientDataTool(BaseTool):
    """Tool for analyzing client data to identify optimization opportunities."""
    
    def __init__(self):
        super().__init__(name="analyze_client_data", description="Analyze client data to identify patterns, opportunities, and recommendations for outreach optimization")
        self.outreach_optimizer = OutreachOptimizer()
    
    def run(self, client_data: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """Analyze client data for outreach optimization."""
        try:
            analysis = self.outreach_optimizer.analyze_client_data(client_data)
            return {
                'success': True,
                'analysis': analysis
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class OptimizeMessagingTool(BaseTool):
    """Tool for optimizing messaging for specific clients."""
    
    def __init__(self):
        super().__init__(name="optimize_messaging", description="Optimize messaging strategy for a specific client based on their profile and preferences")
        self.outreach_optimizer = OutreachOptimizer()
    
    def run(self, client_profile: Dict[str, Any], 
            message_templates: List[str], **kwargs) -> Dict[str, Any]:
        """Optimize messaging for a client."""
        try:
            optimized_message = self.outreach_optimizer.optimize_messaging(
                client_profile, message_templates
            )
            
            return {
                'success': True,
                'optimized_message': optimized_message
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class ManageClientDataTool(BaseTool):
    """Tool for managing client data and information."""
    
    def __init__(self):
        super().__init__(name="manage_client_data", description="Add, update, retrieve, and analyze client data for outreach optimization")
        self.client_manager = ClientDataManager()
    
    def run(self, action: str, **kwargs) -> Dict[str, Any]:
        """Perform client data management actions."""
        try:
            if action == "add_client":
                return self.client_manager.add_client(kwargs.get('client_data', {}))
            
            elif action == "update_client":
                client_id = kwargs.get('client_id')
                updates = kwargs.get('updates', {})
                if client_id is None:
                    return {'success': False, 'error': 'client_id is required'}
                return self.client_manager.update_client(client_id, updates)
            
            elif action == "get_client":
                client_id = kwargs.get('client_id')
                if client_id is None:
                    return {'success': False, 'error': 'client_id is required'}
                client = self.client_manager.get_client(client_id)
                if client:
                    return {'success': True, 'client': client}
                else:
                    return {'success': False, 'error': 'Client not found'}
            
            elif action == "get_all_clients":
                clients = self.client_manager.get_all_clients()
                return {'success': True, 'clients': clients}
            
            elif action == "analyze_segments":
                segments = self.client_manager.analyze_client_segments()
                return {'success': True, 'segments': segments}
            
            else:
                return {
                    'success': False, 
                    'error': f'Unknown action: {action}. Supported actions: add_client, update_client, get_client, get_all_clients, analyze_segments'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class GetEmailMetricsTool(BaseTool):
    """Tool for retrieving and analyzing email performance metrics."""
    
    def __init__(self):
        super().__init__(name="get_email_metrics", description="Retrieve email performance metrics from Gmail for analysis and optimization")
        self.gmail_service = GmailService()
    
    def run(self, query: str = None, max_results: int = 100, **kwargs) -> Dict[str, Any]:
        """Get email metrics from Gmail."""
        try:
            metrics = self.gmail_service.get_email_metrics(query, max_results)
            
            return {
                'success': True,
                'metrics': metrics,
                'total_emails': len(metrics)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class GenerateNextBestActionTool(BaseTool):
    """Tool for generating next best actions for client engagement."""
    
    def __init__(self):
        super().__init__(name="generate_next_best_action", description="Analyze client data and generate the next best action for optimal client engagement")
        self.outreach_optimizer = OutreachOptimizer()
        self.client_manager = ClientDataManager()
    
    def run(self, client_id: int = None, client_profile: Dict[str, Any] = None, **kwargs) -> Dict[str, Any]:
        """Generate next best action for client engagement."""
        try:
            if client_id and not client_profile:
                client_profile = self.client_manager.get_client(client_id)
                if not client_profile:
                    return {'success': False, 'error': 'Client not found'}
            
            if not client_profile:
                return {'success': False, 'error': 'Either client_id or client_profile must be provided'}
            
            # Analyze client profile and generate recommendations
            analysis = self.outreach_optimizer.analyze_client_data([client_profile])
            
            # Generate next best action based on analysis
            next_best_action = self._determine_next_best_action(client_profile, analysis)
            
            return {
                'success': True,
                'next_best_action': next_best_action,
                'analysis': analysis,
                'client_profile': client_profile
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _determine_next_best_action(self, client_profile: Dict[str, Any], 
                                   analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Determine the next best action based on client profile and analysis."""
        engagement_score = client_profile.get('engagement_score', 0.0)
        industry = client_profile.get('industry', 'general')
        company_size = client_profile.get('company_size', 'medium')
        
        if engagement_score < 0.3:
            action = "Send personalized introduction email with industry-specific value proposition"
            priority = "High"
        elif engagement_score < 0.6:
            action = "Send follow-up email with case study or success story"
            priority = "Medium"
        else:
            action = "Schedule personalized demo or consultation call"
            priority = "High"
        
        return {
            'action': action,
            'priority': priority,
            'timing': 'Within 24 hours',
            'channel': 'Email',
            'personalization_elements': [
                'Company name',
                'Industry-specific benefits',
                'Company size-appropriate solutions'
            ]
        } 