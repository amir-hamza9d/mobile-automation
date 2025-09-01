"""
AI Test Executor - Main controller for AI Mobile Automation Framework
"""

import uuid
import time
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

from src.core.device_manager import DeviceManager
from src.core.action_engine import ActionEngine
from src.core.element_finder import SmartElementFinder
from src.utils.config_manager import ConfigManager
from src.utils.logger import get_logger, TestLogger
from src.utils.helpers import generate_test_id, generate_timestamp, create_screenshot_filename


class AITestExecutor:
    """Main test execution controller with AI capabilities"""
    
    def __init__(self, config_path: str = None):
        """
        Initialize AI Test Executor
        
        Args:
            config_path: Path to configuration file
        """
        # Initialize configuration
        config_path = config_path or "config/default_config.yaml"
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.get_config()
        
        # Initialize logger
        self.logger = get_logger("test_executor")
        
        # Initialize core components
        self.device_manager = DeviceManager(self.config_manager)
        self.action_engine = ActionEngine(self.device_manager, self.config_manager)
        self.element_finder = SmartElementFinder(self.device_manager, self.config_manager)
        
        # Test execution state
        self.active_tests = {}
        self.test_results = {}
        
        # Configuration
        self.screenshot_on_step = self.config.get('test_execution', {}).get('screenshot_on_step', True)
        self.screenshot_on_error = self.config.get('test_execution', {}).get('screenshot_on_error', True)
        
        self.logger.info("AI Test Executor initialized")
    
    def execute_natural_language_scenario(self, scenario_text: str, 
                                        app_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a natural language test scenario
        
        Args:
            scenario_text: Natural language description of test scenario
            app_config: Application configuration
            
        Returns:
            Test execution result
        """
        test_id = generate_test_id()
        test_name = f"Natural Language Test - {datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.logger.info(f"Starting natural language test: {test_id}")
        
        # Initialize test logger
        test_logger = TestLogger(test_id, test_name)
        
        try:
            # Parse natural language scenario (placeholder for AI integration)
            parsed_scenario = self._parse_natural_language(scenario_text)
            
            # Execute parsed scenario
            result = self._execute_scenario_steps(test_id, parsed_scenario, app_config, test_logger)
            
            # Generate report
            report_path = self._generate_test_report(test_id, result)
            
            final_result = {
                'test_id': test_id,
                'test_name': test_name,
                'status': result['status'],
                'duration': result['duration'],
                'steps_executed': result['steps_executed'],
                'steps_passed': result['steps_passed'],
                'steps_failed': result['steps_failed'],
                'report_path': report_path,
                'screenshots': result.get('screenshots', []),
                'error_message': result.get('error_message')
            }
            
            self.test_results[test_id] = final_result
            return final_result
            
        except Exception as e:
            self.logger.error(f"Test execution failed: {str(e)}")
            
            error_result = {
                'test_id': test_id,
                'test_name': test_name,
                'status': 'failed',
                'error_message': str(e),
                'duration': 0,
                'steps_executed': 0,
                'steps_passed': 0,
                'steps_failed': 1
            }
            
            self.test_results[test_id] = error_result
            return error_result
            
        finally:
            test_logger.close()
    
    def execute_structured_scenario(self, scenario_data: Dict[str, Any], 
                                  app_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a structured test scenario
        
        Args:
            scenario_data: Structured scenario data
            app_config: Application configuration
            
        Returns:
            Test execution result
        """
        test_id = generate_test_id()
        test_name = scenario_data.get('name', f"Structured Test - {datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        self.logger.info(f"Starting structured test: {test_id}")
        
        # Initialize test logger
        test_logger = TestLogger(test_id, test_name)
        
        try:
            # Execute scenario steps
            result = self._execute_scenario_steps(test_id, scenario_data, app_config, test_logger)
            
            # Generate report
            report_path = self._generate_test_report(test_id, result)
            
            final_result = {
                'test_id': test_id,
                'test_name': test_name,
                'status': result['status'],
                'duration': result['duration'],
                'steps_executed': result['steps_executed'],
                'steps_passed': result['steps_passed'],
                'steps_failed': result['steps_failed'],
                'report_path': report_path,
                'screenshots': result.get('screenshots', []),
                'error_message': result.get('error_message')
            }
            
            self.test_results[test_id] = final_result
            return final_result
            
        except Exception as e:
            self.logger.error(f"Test execution failed: {str(e)}")
            
            error_result = {
                'test_id': test_id,
                'test_name': test_name,
                'status': 'failed',
                'error_message': str(e),
                'duration': 0,
                'steps_executed': 0,
                'steps_passed': 0,
                'steps_failed': 1
            }
            
            self.test_results[test_id] = error_result
            return error_result
            
        finally:
            test_logger.close()
    
    def get_execution_report(self, test_id: str) -> Optional[Dict[str, Any]]:
        """
        Get test execution report
        
        Args:
            test_id: Test identifier
            
        Returns:
            Test report or None if not found
        """
        return self.test_results.get(test_id)
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get framework status
        
        Returns:
            Status information
        """
        active_sessions = self.device_manager.list_active_sessions()
        
        return {
            'framework_version': '1.0.0',
            'status': 'running',
            'active_sessions': len(active_sessions),
            'active_tests': len(self.active_tests),
            'total_tests_executed': len(self.test_results),
            'configuration_loaded': True,
            'timestamp': generate_timestamp()
        }
    
    def list_devices(self) -> List[Dict[str, Any]]:
        """
        List connected devices
        
        Returns:
            List of device information
        """
        return self.device_manager.list_active_sessions()
    
    def _parse_natural_language(self, scenario_text: str) -> Dict[str, Any]:
        """
        Parse natural language scenario into structured steps
        
        Args:
            scenario_text: Natural language scenario
            
        Returns:
            Parsed scenario structure
        """
        # This is a placeholder for AI integration
        # In the full implementation, this would use the AI module
        
        # Simple parsing for demonstration
        lines = [line.strip() for line in scenario_text.split('\n') if line.strip()]
        steps = []
        
        for i, line in enumerate(lines):
            # Remove step numbers if present
            if line.startswith(f"{i+1}."):
                line = line[len(f"{i+1}."):].strip()
            
            # Basic action detection
            action = "unknown"
            target = ""
            value = ""
            
            line_lower = line.lower()
            
            if "tap" in line_lower or "click" in line_lower:
                action = "tap"
                # Extract target (simplified)
                if "button" in line_lower:
                    target = "button"
                elif "login" in line_lower:
                    target = "login_button"
                
            elif "enter" in line_lower or "input" in line_lower or "type" in line_lower:
                action = "input_text"
                # Extract value (simplified)
                if "'" in line or '"' in line:
                    import re
                    match = re.search(r"['\"]([^'\"]*)['\"]", line)
                    if match:
                        value = match.group(1)
                
            elif "verify" in line_lower or "check" in line_lower:
                action = "verify_text"
                
            elif "open" in line_lower:
                action = "launch_app"
                
            steps.append({
                'action': action,
                'target': target,
                'value': value,
                'description': line,
                'step_number': i + 1
            })
        
        return {
            'name': 'Natural Language Scenario',
            'steps': steps
        }

    def _execute_scenario_steps(self, test_id: str, scenario_data: Dict[str, Any],
                              app_config: Dict[str, Any], test_logger: TestLogger) -> Dict[str, Any]:
        """
        Execute scenario steps

        Args:
            test_id: Test identifier
            scenario_data: Scenario data with steps
            app_config: Application configuration
            test_logger: Test logger instance

        Returns:
            Execution result
        """
        start_time = time.time()
        session_id = None
        steps_executed = 0
        steps_passed = 0
        steps_failed = 0
        screenshots = []
        error_message = None

        try:
            # Connect to device
            device_config = app_config.get('device_config', 'android_emulator')
            session_id = self.device_manager.connect_device(device_config, app_config)

            self.logger.info(f"Connected to device: {session_id}")

            # Execute steps
            steps = scenario_data.get('steps', [])

            for step_num, step in enumerate(steps, 1):
                try:
                    steps_executed += 1

                    # Take screenshot before step if configured
                    screenshot_path = None
                    if self.screenshot_on_step:
                        screenshot_path = self._take_step_screenshot(test_id, session_id, step_num, step.get('action', ''))
                        screenshots.append(screenshot_path)

                    # Execute step
                    step_result = self._execute_single_step(session_id, step, test_logger)

                    if step_result:
                        steps_passed += 1
                        test_logger.log_step(
                            action=step.get('action', 'unknown'),
                            target=step.get('target', ''),
                            description=step.get('description', ''),
                            screenshot_path=screenshot_path,
                            step_result=step_result
                        )
                    else:
                        steps_failed += 1
                        error_message = f"Step {step_num} failed: {step.get('description', '')}"

                        # Take error screenshot
                        if self.screenshot_on_error:
                            error_screenshot = self._take_step_screenshot(test_id, session_id, step_num, "error")
                            screenshots.append(error_screenshot)

                        test_logger.log_error(
                            Exception(error_message),
                            context={'step': step, 'step_number': step_num}
                        )

                        # Stop execution on failure (configurable)
                        break

                except Exception as e:
                    steps_failed += 1
                    error_message = f"Step {step_num} error: {str(e)}"

                    # Take error screenshot
                    if self.screenshot_on_error:
                        error_screenshot = self._take_step_screenshot(test_id, session_id, step_num, "error")
                        screenshots.append(error_screenshot)

                    test_logger.log_error(e, context={'step': step, 'step_number': step_num})
                    break

            # Determine overall status
            if steps_failed == 0:
                status = 'passed'
            else:
                status = 'failed'

            duration = time.time() - start_time

            return {
                'status': status,
                'duration': duration,
                'steps_executed': steps_executed,
                'steps_passed': steps_passed,
                'steps_failed': steps_failed,
                'screenshots': screenshots,
                'error_message': error_message,
                'session_id': session_id
            }

        except Exception as e:
            error_message = f"Test execution error: {str(e)}"
            self.logger.error(error_message)

            return {
                'status': 'failed',
                'duration': time.time() - start_time,
                'steps_executed': steps_executed,
                'steps_passed': steps_passed,
                'steps_failed': steps_failed + 1,
                'screenshots': screenshots,
                'error_message': error_message,
                'session_id': session_id
            }

        finally:
            # Cleanup device session
            if session_id:
                try:
                    self.device_manager.disconnect_device(session_id)
                except Exception as e:
                    self.logger.warning(f"Failed to disconnect device: {str(e)}")

    def _execute_single_step(self, session_id: str, step: Dict[str, Any],
                           test_logger: TestLogger) -> bool:
        """
        Execute a single test step

        Args:
            session_id: Device session ID
            step: Step configuration
            test_logger: Test logger

        Returns:
            True if step succeeded
        """
        action = step.get('action', '').lower()
        target = step.get('target', '')
        value = step.get('value', '')
        description = step.get('description', '')

        self.logger.info(f"Executing step: {action} - {description}")

        try:
            if action == 'tap' or action == 'click':
                return self.action_engine.tap(session_id, target)

            elif action == 'input_text' or action == 'type':
                return self.action_engine.input_text(session_id, target, value)

            elif action == 'swipe':
                # Parse swipe parameters from step
                start_x = step.get('start_x', 0)
                start_y = step.get('start_y', 0)
                end_x = step.get('end_x', 0)
                end_y = step.get('end_y', 0)
                return self.action_engine.swipe(session_id, start_x, start_y, end_x, end_y)

            elif action == 'scroll':
                direction = step.get('direction', 'down')
                distance = step.get('distance', 'medium')
                return self.action_engine.scroll(session_id, direction, distance)

            elif action == 'wait':
                wait_time = step.get('duration', 1)
                time.sleep(wait_time)
                return True

            elif action == 'verify_text' or action == 'assert_text':
                expected_text = step.get('expected', value)
                actual_text = self.action_engine.get_element_text(session_id, target)

                if actual_text and expected_text.lower() in actual_text.lower():
                    test_logger.log_assertion('text_contains', expected_text, actual_text, True, description)
                    return True
                else:
                    test_logger.log_assertion('text_contains', expected_text, actual_text, False, description)
                    return False

            elif action == 'launch_app':
                return self.action_engine.launch_app(session_id, step.get('app_config', {}))

            elif action == 'close_app':
                return self.action_engine.close_app(session_id)

            elif action == 'go_back':
                return self.action_engine.go_back(session_id)

            else:
                self.logger.warning(f"Unknown action: {action}")
                return False

        except Exception as e:
            self.logger.error(f"Step execution failed: {str(e)}")
            return False

    def _take_step_screenshot(self, test_id: str, session_id: str, step_number: int, action: str) -> str:
        """
        Take screenshot for a test step

        Args:
            test_id: Test identifier
            session_id: Device session ID
            step_number: Step number
            action: Action being performed

        Returns:
            Screenshot file path
        """
        try:
            # Create screenshot filename
            filename = create_screenshot_filename(test_id, step_number, action)
            screenshot_dir = Path("screenshots") / test_id
            screenshot_dir.mkdir(parents=True, exist_ok=True)
            screenshot_path = screenshot_dir / filename

            # Take screenshot
            screenshot_data = self.device_manager.take_screenshot(session_id)

            # Save screenshot
            with open(screenshot_path, 'wb') as f:
                f.write(screenshot_data)

            return str(screenshot_path)

        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {str(e)}")
            return ""

    def _generate_test_report(self, test_id: str, result: Dict[str, Any]) -> str:
        """
        Generate test execution report

        Args:
            test_id: Test identifier
            result: Test execution result

        Returns:
            Report file path
        """
        try:
            # Create reports directory
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)

            # Generate report data
            report_data = {
                'test_id': test_id,
                'timestamp': generate_timestamp(),
                'result': result,
                'framework_version': '1.0.0'
            }

            # Save JSON report
            json_report_path = reports_dir / f"{test_id}_report.json"
            with open(json_report_path, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, default=str)

            # Generate HTML report (basic)
            html_report_path = reports_dir / f"{test_id}_report.html"
            self._generate_html_report(report_data, html_report_path)

            return str(html_report_path)

        except Exception as e:
            self.logger.error(f"Failed to generate report: {str(e)}")
            return ""

    def _generate_html_report(self, report_data: Dict[str, Any], output_path: Path):
        """
        Generate HTML test report

        Args:
            report_data: Report data
            output_path: Output file path
        """
        result = report_data['result']

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Report - {report_data['test_id']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .status-passed {{ color: green; font-weight: bold; }}
                .status-failed {{ color: red; font-weight: bold; }}
                .screenshot {{ max-width: 300px; margin: 10px; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>AI Mobile Automation Test Report</h1>
                <p><strong>Test ID:</strong> {report_data['test_id']}</p>
                <p><strong>Timestamp:</strong> {report_data['timestamp']}</p>
                <p><strong>Status:</strong> <span class="status-{result['status']}">{result['status'].upper()}</span></p>
                <p><strong>Duration:</strong> {result.get('duration', 0):.2f} seconds</p>
            </div>

            <h2>Test Summary</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Steps Executed</td><td>{result.get('steps_executed', 0)}</td></tr>
                <tr><td>Steps Passed</td><td>{result.get('steps_passed', 0)}</td></tr>
                <tr><td>Steps Failed</td><td>{result.get('steps_failed', 0)}</td></tr>
            </table>

            {f'<h2>Error Message</h2><p style="color: red;">{result.get("error_message", "")}</p>' if result.get('error_message') else ''}

            <h2>Screenshots</h2>
            <div>
        """

        # Add screenshots
        for screenshot_path in result.get('screenshots', []):
            if screenshot_path:
                html_content += f'<img src="{screenshot_path}" class="screenshot" alt="Test Screenshot">'

        html_content += """
            </div>
        </body>
        </html>
        """

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
