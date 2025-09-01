"""
AI Decision Engine for Intelligent Test Automation
"""

import json
import time
from typing import Dict, List, Optional, Any, Tuple
from openai import OpenAI

from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


class DecisionEngine:
    """AI-powered decision making for test automation"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize decision engine
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("decision_engine")
        
        # Load AI configuration
        self.ai_config = config_manager.get('ai', {})
        self.provider = self.ai_config.get('provider', 'openai')
        
        # Initialize AI client
        self._initialize_ai_client()
        
        # Decision history for learning
        self.decision_history = []
        self.success_patterns = {}
        
    def _initialize_ai_client(self):
        """Initialize AI client"""
        try:
            if self.provider == 'openai':
                openai_config = self.ai_config.get('openai', {})
                api_key = openai_config.get('api_key')
                
                if api_key:
                    self.client = OpenAI(api_key=api_key)
                    self.model = self.ai_config.get('model', 'gpt-4')
                    self.logger.info("AI client initialized for decision making")
                else:
                    self.client = None
                    self.logger.warning("No AI client available, using rule-based decisions")
            else:
                self.client = None
                
        except Exception as e:
            self.logger.error(f"Failed to initialize AI client: {str(e)}")
            self.client = None
    
    def make_element_selection_decision(self, session_id: str, 
                                      element_candidates: List[Dict[str, Any]], 
                                      context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Choose the best element from multiple candidates
        
        Args:
            session_id: Device session ID
            element_candidates: List of potential elements
            context: Context information including intent, screen state, etc.
            
        Returns:
            Selected element or None
        """
        if not element_candidates:
            return None
        
        if len(element_candidates) == 1:
            return element_candidates[0]
        
        self.logger.info(f"Making element selection decision from {len(element_candidates)} candidates")
        
        try:
            # Try AI-powered decision first
            if self.client:
                decision = self._ai_element_selection(element_candidates, context)
                if decision:
                    self._record_decision('element_selection', decision, context, True)
                    return decision
            
            # Fallback to heuristic-based selection
            decision = self._heuristic_element_selection(element_candidates, context)
            self._record_decision('element_selection', decision, context, True)
            return decision
            
        except Exception as e:
            self.logger.error(f"Element selection decision failed: {str(e)}")
            return element_candidates[0]  # Return first candidate as fallback
    
    def make_action_adaptation_decision(self, session_id: str, 
                                      failed_action: Dict[str, Any], 
                                      screen_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decide how to adapt when an action fails
        
        Args:
            session_id: Device session ID
            failed_action: The action that failed
            screen_state: Current screen state information
            
        Returns:
            Adapted action or recovery strategy
        """
        self.logger.info("Making action adaptation decision")
        
        try:
            # Try AI-powered adaptation
            if self.client:
                adaptation = self._ai_action_adaptation(failed_action, screen_state)
                if adaptation:
                    return adaptation
            
            # Fallback to rule-based adaptation
            return self._rule_based_adaptation(failed_action, screen_state)
            
        except Exception as e:
            self.logger.error(f"Action adaptation decision failed: {str(e)}")
            return {'action': 'retry', 'max_attempts': 1}
    
    def handle_unexpected_popup(self, session_id: str, 
                              popup_info: Dict[str, Any], 
                              test_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decide how to handle unexpected popups or dialogs
        
        Args:
            session_id: Device session ID
            popup_info: Information about the popup
            test_context: Current test context
            
        Returns:
            Action to handle the popup
        """
        self.logger.info("Handling unexpected popup")
        
        try:
            # Try AI-powered popup handling
            if self.client:
                action = self._ai_popup_handling(popup_info, test_context)
                if action:
                    return action
            
            # Fallback to rule-based popup handling
            return self._rule_based_popup_handling(popup_info, test_context)
            
        except Exception as e:
            self.logger.error(f"Popup handling decision failed: {str(e)}")
            return {'action': 'dismiss', 'method': 'back_button'}
    
    def _ai_element_selection(self, candidates: List[Dict[str, Any]], 
                            context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Use AI to select the best element candidate
        
        Args:
            candidates: Element candidates
            context: Selection context
            
        Returns:
            Selected element or None
        """
        try:
            # Prepare candidate information for AI
            candidate_info = []
            for i, candidate in enumerate(candidates):
                info = {
                    'index': i,
                    'text': candidate.get('text', ''),
                    'attributes': candidate.get('attributes', {}),
                    'location': candidate.get('location', {}),
                    'size': candidate.get('size', {}),
                    'confidence': candidate.get('confidence', 0.0)
                }
                candidate_info.append(info)
            
            prompt = f"""
You are helping with mobile test automation. Given the following context and element candidates, 
select the most appropriate element for the intended action.

Context:
- Intent: {context.get('intent', 'unknown')}
- Action: {context.get('action', 'unknown')}
- Target Description: {context.get('target_description', 'unknown')}
- Screen Context: {context.get('screen_context', 'unknown')}

Element Candidates:
{json.dumps(candidate_info, indent=2)}

Please respond with a JSON object containing:
{{
    "selected_index": <index_of_best_candidate>,
    "reasoning": "<explanation_of_choice>",
    "confidence": <confidence_score_0_to_1>
}}

Consider factors like:
- Text content relevance to the intent
- Element attributes (accessibility labels, IDs)
- Element position and size
- Context appropriateness
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert mobile automation engineer."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            selected_index = result.get('selected_index')
            
            if selected_index is not None and 0 <= selected_index < len(candidates):
                selected_element = candidates[selected_index].copy()
                selected_element['ai_reasoning'] = result.get('reasoning', '')
                selected_element['ai_confidence'] = result.get('confidence', 0.0)
                return selected_element
            
            return None
            
        except Exception as e:
            self.logger.error(f"AI element selection failed: {str(e)}")
            return None
    
    def _heuristic_element_selection(self, candidates: List[Dict[str, Any]], 
                                   context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use heuristics to select the best element candidate
        
        Args:
            candidates: Element candidates
            context: Selection context
            
        Returns:
            Selected element
        """
        intent = context.get('intent', '').lower()
        target_description = context.get('target_description', '').lower()
        
        # Score each candidate
        scored_candidates = []
        
        for candidate in candidates:
            score = 0.0
            
            # Text relevance score
            element_text = candidate.get('text', '').lower()
            if target_description in element_text:
                score += 3.0
            elif any(word in element_text for word in target_description.split()):
                score += 1.5
            
            # Attribute relevance score
            attributes = candidate.get('attributes', {})
            content_desc = attributes.get('content-desc', '').lower()
            resource_id = attributes.get('resource-id', '').lower()
            
            if target_description in content_desc:
                score += 2.5
            if target_description in resource_id:
                score += 2.0
            
            # Size and position heuristics
            size = candidate.get('size', {})
            location = candidate.get('location', {})
            
            # Prefer elements with reasonable size
            width = size.get('width', 0)
            height = size.get('height', 0)
            if 50 <= width <= 500 and 20 <= height <= 200:
                score += 1.0
            
            # Prefer elements in the upper part of screen for buttons
            if 'button' in intent and location.get('y', 1000) < 500:
                score += 0.5
            
            # Confidence from detection method
            score += candidate.get('confidence', 0.0)
            
            scored_candidates.append((score, candidate))
        
        # Return highest scoring candidate
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        return scored_candidates[0][1]
    
    def _ai_action_adaptation(self, failed_action: Dict[str, Any], 
                            screen_state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Use AI to determine action adaptation strategy
        
        Args:
            failed_action: The action that failed
            screen_state: Current screen state
            
        Returns:
            Adaptation strategy or None
        """
        try:
            prompt = f"""
A mobile automation action has failed. Please suggest an adaptation strategy.

Failed Action:
{json.dumps(failed_action, indent=2)}

Current Screen State:
{json.dumps(screen_state, indent=2)}

Please respond with a JSON object containing an adaptation strategy:
{{
    "strategy": "<adaptation_type>",
    "action": "<new_action_or_retry>",
    "parameters": {{}},
    "reasoning": "<explanation>",
    "max_attempts": <number>
}}

Possible strategies:
- retry: Retry the same action
- alternative_locator: Try different element locator
- scroll_and_retry: Scroll to make element visible then retry
- wait_and_retry: Wait for element to appear then retry
- alternative_action: Use different action type
- skip: Skip this step and continue
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert mobile automation engineer."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            self.logger.error(f"AI action adaptation failed: {str(e)}")
            return None
    
    def _rule_based_adaptation(self, failed_action: Dict[str, Any], 
                             screen_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Rule-based action adaptation
        
        Args:
            failed_action: The action that failed
            screen_state: Current screen state
            
        Returns:
            Adaptation strategy
        """
        action_type = failed_action.get('action', '')
        
        # Common adaptation strategies
        if action_type in ['tap', 'click']:
            return {
                'strategy': 'scroll_and_retry',
                'action': 'scroll',
                'parameters': {'direction': 'down', 'distance': 'medium'},
                'max_attempts': 2,
                'reasoning': 'Element might be off-screen, try scrolling'
            }
        
        elif action_type == 'input_text':
            return {
                'strategy': 'wait_and_retry',
                'action': 'wait',
                'parameters': {'duration': 2},
                'max_attempts': 3,
                'reasoning': 'Text field might not be ready, wait and retry'
            }
        
        else:
            return {
                'strategy': 'retry',
                'action': failed_action.get('action', 'unknown'),
                'max_attempts': 1,
                'reasoning': 'Simple retry strategy'
            }
    
    def _ai_popup_handling(self, popup_info: Dict[str, Any], 
                         test_context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Use AI to determine popup handling strategy
        
        Args:
            popup_info: Popup information
            test_context: Test context
            
        Returns:
            Popup handling action or None
        """
        # Implementation would be similar to other AI methods
        # For brevity, returning None to fall back to rule-based
        return None
    
    def _rule_based_popup_handling(self, popup_info: Dict[str, Any], 
                                 test_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Rule-based popup handling
        
        Args:
            popup_info: Popup information
            test_context: Test context
            
        Returns:
            Popup handling action
        """
        popup_text = popup_info.get('text', '').lower()
        
        # Permission dialogs
        if any(word in popup_text for word in ['permission', 'allow', 'deny']):
            if 'allow' in popup_text:
                return {'action': 'tap', 'target': 'allow_button'}
            else:
                return {'action': 'tap', 'target': 'deny_button'}
        
        # Error dialogs
        elif any(word in popup_text for word in ['error', 'failed', 'problem']):
            return {'action': 'tap', 'target': 'ok_button'}
        
        # Default: dismiss popup
        else:
            return {'action': 'dismiss', 'method': 'back_button'}
    
    def _record_decision(self, decision_type: str, decision: Dict[str, Any], 
                        context: Dict[str, Any], success: bool):
        """
        Record decision for learning purposes
        
        Args:
            decision_type: Type of decision made
            decision: The decision that was made
            context: Context in which decision was made
            success: Whether the decision was successful
        """
        record = {
            'timestamp': time.time(),
            'type': decision_type,
            'decision': decision,
            'context': context,
            'success': success
        }
        
        self.decision_history.append(record)
        
        # Keep only recent decisions (last 1000)
        if len(self.decision_history) > 1000:
            self.decision_history = self.decision_history[-1000:]
