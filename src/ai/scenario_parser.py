"""
AI Scenario Parser for Natural Language Test Scenarios
"""

import re
import json
from typing import Dict, List, Optional, Any, Tuple
import openai
from openai import OpenAI

from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


class ScenarioParser:
    """AI-powered natural language scenario parser"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize scenario parser
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("scenario_parser")
        
        # Load AI configuration
        self.ai_config = config_manager.get('ai', {})
        self.provider = self.ai_config.get('provider', 'openai')
        self.fallback_to_rules = self.ai_config.get('fallback_to_rules', True)
        
        # Initialize AI client
        self._initialize_ai_client()
        
        # Load action mappings
        self.action_mappings = self._load_action_mappings()
        
    def _initialize_ai_client(self):
        """Initialize AI client based on configuration"""
        try:
            if self.provider == 'openai':
                openai_config = self.ai_config.get('openai', {})
                api_key = openai_config.get('api_key')
                
                if not api_key:
                    self.logger.warning("OpenAI API key not found, falling back to rule-based parsing")
                    self.client = None
                    return
                
                self.client = OpenAI(
                    api_key=api_key,
                    organization=openai_config.get('organization')
                )
                
                self.model = self.ai_config.get('model', 'gpt-4')
                self.max_tokens = self.ai_config.get('max_tokens', 2000)
                self.temperature = self.ai_config.get('temperature', 0.1)
                
                self.logger.info("OpenAI client initialized successfully")
                
            else:
                self.logger.warning(f"Unsupported AI provider: {self.provider}")
                self.client = None
                
        except Exception as e:
            self.logger.error(f"Failed to initialize AI client: {str(e)}")
            self.client = None
    
    def parse_natural_language(self, scenario_text: str, 
                             app_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Parse natural language scenario into structured test steps
        
        Args:
            scenario_text: Natural language test scenario
            app_context: Application context information
            
        Returns:
            Parsed scenario with structured steps
        """
        self.logger.info("Parsing natural language scenario")
        
        try:
            # Try AI-powered parsing first
            if self.client:
                result = self._parse_with_ai(scenario_text, app_context)
                if result:
                    self.logger.info("Successfully parsed scenario using AI")
                    return result
            
            # Fallback to rule-based parsing
            if self.fallback_to_rules:
                self.logger.info("Falling back to rule-based parsing")
                return self._parse_with_rules(scenario_text, app_context)
            
            raise Exception("No parsing method available")
            
        except Exception as e:
            self.logger.error(f"Failed to parse scenario: {str(e)}")
            raise
    
    def _parse_with_ai(self, scenario_text: str, 
                      app_context: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Parse scenario using AI/LLM
        
        Args:
            scenario_text: Natural language scenario
            app_context: Application context
            
        Returns:
            Parsed scenario or None if failed
        """
        try:
            # Prepare prompt
            prompt = self._create_parsing_prompt(scenario_text, app_context)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert mobile test automation engineer. Parse natural language test scenarios into structured JSON format."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            response_text = response.choices[0].message.content
            parsed_scenario = json.loads(response_text)
            
            # Validate parsed scenario
            if self._validate_parsed_scenario(parsed_scenario):
                return parsed_scenario
            else:
                self.logger.warning("AI-parsed scenario failed validation")
                return None
                
        except Exception as e:
            self.logger.error(f"AI parsing failed: {str(e)}")
            return None
    
    def _create_parsing_prompt(self, scenario_text: str, 
                             app_context: Dict[str, Any] = None) -> str:
        """
        Create prompt for AI parsing
        
        Args:
            scenario_text: Natural language scenario
            app_context: Application context
            
        Returns:
            Formatted prompt
        """
        context_info = ""
        if app_context:
            context_info = f"""
Application Context:
- Platform: {app_context.get('platform', 'unknown')}
- App Package: {app_context.get('app_package', 'unknown')}
- App Type: {app_context.get('app_type', 'native')}
"""
        
        prompt = f"""
Parse the following mobile test scenario into a structured JSON format.

{context_info}

Test Scenario:
{scenario_text}

Please convert this into a JSON object with the following structure:
{{
    "name": "Test scenario name",
    "description": "Brief description of the test",
    "steps": [
        {{
            "step_number": 1,
            "action": "action_type",
            "target": "element_identifier",
            "value": "input_value_if_applicable",
            "description": "Human readable description",
            "expected_result": "expected_outcome_if_applicable"
        }}
    ]
}}

Supported actions:
- tap: Tap/click on an element
- input_text: Enter text into a field
- swipe: Swipe gesture
- scroll: Scroll in a direction
- wait: Wait for a specified time
- verify_text: Verify text content
- verify_element: Verify element presence
- launch_app: Launch application
- close_app: Close application
- go_back: Navigate back

For element targets, use descriptive identifiers like:
- "login_button", "username_field", "password_field"
- "search_box", "menu_button", "settings_icon"
- Or specific locators like "id:com.app.login" or "xpath://button[@text='Login']"

Ensure the JSON is valid and complete.
"""
        
        return prompt
    
    def _parse_with_rules(self, scenario_text: str, 
                         app_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Parse scenario using rule-based approach
        
        Args:
            scenario_text: Natural language scenario
            app_context: Application context
            
        Returns:
            Parsed scenario
        """
        lines = [line.strip() for line in scenario_text.split('\n') if line.strip()]
        steps = []
        
        for i, line in enumerate(lines):
            # Remove step numbers
            line = re.sub(r'^\d+\.\s*', '', line)
            
            step = self._parse_single_line(line, i + 1)
            if step:
                steps.append(step)
        
        return {
            'name': 'Rule-based Parsed Scenario',
            'description': 'Scenario parsed using rule-based approach',
            'steps': steps
        }
    
    def _parse_single_line(self, line: str, step_number: int) -> Optional[Dict[str, Any]]:
        """
        Parse a single line into a test step
        
        Args:
            line: Line of text
            step_number: Step number
            
        Returns:
            Parsed step or None
        """
        line_lower = line.lower()
        
        # Action detection patterns
        for action_pattern, action_info in self.action_mappings.items():
            if re.search(action_pattern, line_lower):
                step = {
                    'step_number': step_number,
                    'action': action_info['action'],
                    'description': line,
                    'target': '',
                    'value': ''
                }
                
                # Extract target and value using action-specific patterns
                if 'target_pattern' in action_info:
                    target_match = re.search(action_info['target_pattern'], line, re.IGNORECASE)
                    if target_match:
                        step['target'] = target_match.group(1)
                
                if 'value_pattern' in action_info:
                    value_match = re.search(action_info['value_pattern'], line, re.IGNORECASE)
                    if value_match:
                        step['value'] = value_match.group(1)
                
                return step
        
        # Default unknown action
        return {
            'step_number': step_number,
            'action': 'unknown',
            'description': line,
            'target': '',
            'value': ''
        }
    
    def _load_action_mappings(self) -> Dict[str, Dict[str, str]]:
        """
        Load action mapping patterns
        
        Returns:
            Action mapping dictionary
        """
        return {
            r'\b(tap|click|press)\b.*\b(button|btn)\b': {
                'action': 'tap',
                'target_pattern': r'(?:tap|click|press)\s+(?:the\s+)?([^,\.\n]+?)(?:\s+button|\s+btn|$)',
            },
            r'\b(enter|input|type)\b.*\b(text|username|password|email)\b': {
                'action': 'input_text',
                'target_pattern': r'(?:into|in)\s+(?:the\s+)?([^,\.\n]+?)(?:\s+field|\s+box|$)',
                'value_pattern': r'["\']([^"\']+)["\']',
            },
            r'\b(swipe|scroll)\b': {
                'action': 'scroll',
                'target_pattern': r'(?:swipe|scroll)\s+(up|down|left|right)',
            },
            r'\b(verify|check|assert)\b': {
                'action': 'verify_text',
                'target_pattern': r'(?:verify|check|assert)\s+(?:that\s+)?([^,\.\n]+)',
                'value_pattern': r'(?:is|shows|displays|contains)\s+["\']([^"\']+)["\']',
            },
            r'\b(open|launch|start)\b.*\b(app|application)\b': {
                'action': 'launch_app',
            },
            r'\b(close|exit|quit)\b.*\b(app|application)\b': {
                'action': 'close_app',
            },
            r'\b(wait|pause|delay)\b': {
                'action': 'wait',
                'value_pattern': r'(\d+)\s*(?:second|sec|s)',
            },
            r'\b(go\s+back|navigate\s+back|back)\b': {
                'action': 'go_back',
            }
        }
    
    def _validate_parsed_scenario(self, scenario: Dict[str, Any]) -> bool:
        """
        Validate parsed scenario structure
        
        Args:
            scenario: Parsed scenario
            
        Returns:
            True if valid
        """
        required_fields = ['name', 'steps']
        
        for field in required_fields:
            if field not in scenario:
                return False
        
        if not isinstance(scenario['steps'], list):
            return False
        
        for step in scenario['steps']:
            if not isinstance(step, dict):
                return False
            
            required_step_fields = ['action', 'description']
            for field in required_step_fields:
                if field not in step:
                    return False
        
        return True
    
    def extract_test_data(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract test data and parameters from scenario
        
        Args:
            scenario: Parsed scenario
            
        Returns:
            Extracted test data
        """
        test_data = {
            'input_values': [],
            'expected_results': [],
            'element_targets': [],
            'actions': []
        }
        
        for step in scenario.get('steps', []):
            if step.get('value'):
                test_data['input_values'].append(step['value'])
            
            if step.get('expected_result'):
                test_data['expected_results'].append(step['expected_result'])
            
            if step.get('target'):
                test_data['element_targets'].append(step['target'])
            
            test_data['actions'].append(step.get('action', 'unknown'))
        
        return test_data
