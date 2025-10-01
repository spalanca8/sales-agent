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

"""Tools for the Outreach Optimizer Agent."""

import os
import json
import base64
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import pydantic


class GmailService:
    """Gmail API service for sending emails and tracking performance."""
    
    SCOPES = ['https://www.googleapis.com/auth/gmail.send',
               'https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, credentials_path: str = "credentials.json", token_path: str = "token.json"):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = None
        # Don't authenticate immediately - wait until needed
        # self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Gmail API."""
        try:
            creds = None
            if os.path.exists(self.token_path):
                creds = Credentials.from_authorized_user_file(self.token_path, self.SCOPES)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_path):
                        raise FileNotFoundError(f"Gmail credentials file not found at {self.credentials_path}")
                    flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, self.SCOPES)
                    creds = flow.run_local_server(port=0)
                
                with open(self.token_path, 'w') as token:
                    token.write(creds.to_json())
            
            self.service = build('gmail', 'v1', credentials=creds)
            return True
        except Exception as e:
            print(f"Gmail authentication failed: {e}")
            return False
    
    def send_email(self, to: str, subject: str, body: str, from_email: str = None) -> Dict[str, Any]:
        """Send an email via Gmail API."""
        try:
            # Authenticate if not already done
            if not self.service:
                if not self._authenticate():
                    return {
                        'success': False,
                        'error': 'Gmail authentication failed. Please check your credentials.'
                    }
            
            message = self._create_message(to, subject, body, from_email)
            sent_message = self.service.users().messages().send(userId='me', body=message).execute()
            return {
                'success': True,
                'message_id': sent_message['id'],
                'thread_id': sent_message['threadId']
            }
        except HttpError as error:
            return {
                'success': False,
                'error': str(error)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _create_message(self, to: str, subject: str, body: str, from_email: str = None) -> Dict[str, str]:
        """Create a Gmail message."""
        message = f'To: {to}\r\n'
        if from_email:
            message += f'From: {from_email}\r\n'
        message += f'Subject: {subject}\r\n\r\n{body}'
        
        raw = base64.urlsafe_b64encode(message.encode('utf-8'))
        return {'raw': raw.decode('utf-8')}
    
    def get_email_metrics(self, query: str = None, max_results: int = 100) -> List[Dict[str, Any]]:
        """Get email metrics for analysis."""
        try:
            # Authenticate if not already done
            if not self.service:
                if not self._authenticate():
                    return []
            
            results = self.service.users().messages().list(
                userId='me', q=query, maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            metrics = []
            
            for msg in messages:
                msg_detail = self.service.users().messages().get(
                    userId='me', id=msg['id']
                ).execute()
                
                headers = msg_detail['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
                date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
                
                metrics.append({
                    'id': msg['id'],
                    'subject': subject,
                    'date': date,
                    'snippet': msg_detail.get('snippet', ''),
                    'thread_id': msg_detail.get('threadId', '')
                })
            
            return metrics
        except HttpError as error:
            return []
        except Exception as e:
            print(f"Error getting email metrics: {e}")
            return []


class OutreachOptimizer:
    """Tool for optimizing outreach strategies."""
    
    def __init__(self):
        self.model = RandomForestRegressor(random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
    
    def analyze_client_data(self, client_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze client data to identify patterns and opportunities."""
        if not client_data:
            return {"error": "No client data provided"}
        
        df = pd.DataFrame(client_data)
        
        analysis = {
            'total_clients': len(df),
            'engagement_rate': self._calculate_engagement_rate(df),
            'response_patterns': self._analyze_response_patterns(df),
            'optimal_timing': self._find_optimal_timing(df),
            'personalization_opportunities': self._identify_personalization_opportunities(df),
            'recommendations': self._generate_recommendations(df)
        }
        
        return analysis
    
    def _calculate_engagement_rate(self, df: pd.DataFrame) -> float:
        """Calculate overall engagement rate."""
        if 'engagement_score' in df.columns:
            return df['engagement_score'].mean()
        return 0.0
    
    def _analyze_response_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze response patterns across different demographics."""
        patterns = {}
        
        if 'age_group' in df.columns:
            patterns['age_group'] = df.groupby('age_group')['engagement_score'].mean().to_dict()
        
        if 'industry' in df.columns:
            patterns['industry'] = df.groupby('industry')['engagement_score'].mean().to_dict()
        
        if 'company_size' in df.columns:
            patterns['company_size'] = df.groupby('company_size')['engagement_score'].mean().to_dict()
        
        return patterns
    
    def _find_optimal_timing(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Find optimal timing for outreach based on historical data."""
        timing_analysis = {}
        
        if 'response_time' in df.columns and 'send_time' in df.columns:
            # Analyze response times by hour of day
            df['hour'] = pd.to_datetime(df['send_time']).dt.hour
            timing_analysis['hour_of_day'] = df.groupby('hour')['response_time'].mean().to_dict()
        
        return timing_analysis
    
    def _identify_personalization_opportunities(self, df: pd.DataFrame) -> List[str]:
        """Identify opportunities for personalization."""
        opportunities = []
        
        if 'industry' in df.columns and df['industry'].nunique() > 1:
            opportunities.append("Industry-specific messaging")
        
        if 'company_size' in df.columns and df['company_size'].nunique() > 1:
            opportunities.append("Company size-based personalization")
        
        if 'previous_interactions' in df.columns:
            opportunities.append("Interaction history-based personalization")
        
        return opportunities
    
    def _generate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if len(df) < 10:
            recommendations.append("Collect more client data for better insights")
        
        if 'engagement_score' in df.columns and df['engagement_score'].mean() < 0.5:
            recommendations.append("Focus on improving message relevance and timing")
        
        if 'response_time' in df.columns and df['response_time'].mean() > 24:
            recommendations.append("Optimize send timing for faster response rates")
        
        return recommendations
    
    def optimize_messaging(self, client_profile: Dict[str, Any], 
                          message_templates: List[str]) -> Dict[str, Any]:
        """Optimize messaging for a specific client."""
        optimized_message = {
            'subject_line': self._optimize_subject_line(client_profile),
            'body_content': self._optimize_body_content(client_profile, message_templates),
            'send_timing': self._optimize_send_timing(client_profile),
            'personalization_elements': self._identify_personalization_elements(client_profile)
        }
        
        return optimized_message
    
    def _optimize_subject_line(self, client_profile: Dict[str, Any]) -> str:
        """Optimize subject line based on client profile."""
        # This would integrate with a subject line optimization model
        industry = client_profile.get('industry', 'general')
        company_size = client_profile.get('company_size', 'medium')
        
        subject_templates = {
            'tech': f"Transform your {company_size} tech company with L'Oreal solutions",
            'retail': f"Boost {company_size} retail performance with personalized strategies",
            'general': f"Accelerate your {company_size} business growth"
        }
        
        return subject_templates.get(industry, subject_templates['general'])
    
    def _optimize_body_content(self, client_profile: Dict[str, Any], 
                              templates: List[str]) -> str:
        """Optimize email body content for personalization."""
        # Select and personalize the best template
        template = templates[0] if templates else "Default template"
        
        # Personalize based on client profile
        personalized_content = template
        if 'company_name' in client_profile:
            personalized_content = personalized_content.replace(
                '{company_name}', client_profile['company_name']
            )
        if 'industry' in client_profile:
            personalized_content = personalized_content.replace(
                '{industry}', client_profile['industry']
            )
        
        return personalized_content
    
    def _optimize_send_timing(self, client_profile: Dict[str, Any]) -> str:
        """Optimize send timing based on client profile."""
        # This would integrate with timing optimization models
        timezone = client_profile.get('timezone', 'UTC')
        optimal_hour = client_profile.get('optimal_hour', 9)
        
        return f"Send at {optimal_hour}:00 AM {timezone}"
    
    def _identify_personalization_elements(self, client_profile: Dict[str, Any]) -> List[str]:
        """Identify elements that can be personalized."""
        elements = []
        
        if 'company_name' in client_profile:
            elements.append("Company name")
        if 'industry' in client_profile:
            elements.append("Industry-specific benefits")
        if 'company_size' in client_profile:
            elements.append("Company size-appropriate solutions")
        if 'previous_interactions' in client_profile:
            elements.append("Previous interaction references")
        
        return elements


class ClientDataManager:
    """Tool for managing and analyzing client data."""
    
    def __init__(self):
        self.clients = []
    
    def add_client(self, client_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new client to the system."""
        client_id = len(self.clients) + 1
        client_data['id'] = client_id
        client_data['created_at'] = datetime.now().isoformat()
        client_data['engagement_score'] = 0.0
        
        self.clients.append(client_data)
        
        return {
            'success': True,
            'client_id': client_id,
            'message': f"Client {client_data.get('company_name', 'Unknown')} added successfully"
        }
    
    def update_client(self, client_id: int, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update client information."""
        for client in self.clients:
            if client['id'] == client_id:
                client.update(updates)
                client['updated_at'] = datetime.now().isoformat()
                return {
                    'success': True,
                    'message': f"Client {client_id} updated successfully"
                }
        
        return {
            'success': False,
            'message': f"Client {client_id} not found"
        }
    
    def get_client(self, client_id: int) -> Optional[Dict[str, Any]]:
        """Get client information by ID."""
        for client in self.clients:
            if client['id'] == client_id:
                return client
        return None
    
    def get_all_clients(self) -> List[Dict[str, Any]]:
        """Get all clients."""
        return self.clients
    
    def analyze_client_segments(self) -> Dict[str, Any]:
        """Analyze client segments for targeted outreach."""
        if not self.clients:
            return {"error": "No clients in the system"}
        
        df = pd.DataFrame(self.clients)
        
        segments = {
            'total_clients': len(df),
            'by_industry': df['industry'].value_counts().to_dict() if 'industry' in df.columns else {},
            'by_company_size': df['company_size'].value_counts().to_dict() if 'company_size' in df.columns else {},
            'engagement_distribution': self._get_engagement_distribution(df)
        }
        
        return segments
    
    def _get_engagement_distribution(self, df: pd.DataFrame) -> Dict[str, int]:
        """Get distribution of engagement scores."""
        if 'engagement_score' not in df.columns:
            return {}
        
        bins = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
        labels = ['Very Low', 'Low', 'Medium', 'High', 'Very High']
        
        df['engagement_level'] = pd.cut(df['engagement_score'], bins=bins, labels=labels, include_lowest=True)
        return df['engagement_level'].value_counts().to_dict() 