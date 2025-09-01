"""
REST API Routes for AI Mobile Automation Framework
"""

import json
import traceback
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from flask_restx import Api, Resource, fields, Namespace
from werkzeug.exceptions import BadRequest, NotFound, InternalServerError

from src.core.test_executor import AITestExecutor
from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


def create_app(config: dict = None):
    """
    Create Flask application with API routes
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Flask application instance
    """
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    template_folder = os.path.join(project_root, 'src', 'web', 'templates')
    static_folder = os.path.join(project_root, 'src', 'web', 'static')
    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
    
    # Load configuration
    if config:
        api_config = config.get('api', {})
        cors_enabled = api_config.get('cors_enabled', True)
        debug = api_config.get('debug', False)
    else:
        cors_enabled = True
        debug = True
    
    # Enable CORS if configured
    if cors_enabled:
        CORS(app)

    # Dashboard route (register before API to avoid conflicts)
    @app.route('/')
    def dashboard():
        """Main dashboard page"""
        try:
            return render_template('dashboard.html')
        except Exception as e:
            return f"Template error: {str(e)}", 500

    # Appium and Emulator Control Routes
    @app.route('/api/appium/start', methods=['POST'])
    def start_appium():
        """Start Appium server"""
        try:
            import subprocess
            import psutil
            import time

            # Check if Appium is already running
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'node' in proc.info['name'].lower():
                        if proc.info['cmdline'] and any('appium' in str(cmd).lower() for cmd in proc.info['cmdline']):
                            return jsonify({
                                'status': 'success',
                                'message': 'Appium is already running',
                                'pid': proc.info['pid']
                            })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Start Appium server
            process = subprocess.Popen(
                ['appium', '--port', '4723', '--allow-cors'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Wait a moment to check if it started successfully
            time.sleep(3)

            if process.poll() is None:  # Process is still running
                return jsonify({
                    'status': 'success',
                    'message': 'Appium server started successfully',
                    'pid': process.pid,
                    'port': 4723
                })
            else:
                stdout, stderr = process.communicate()
                return jsonify({
                    'status': 'error',
                    'message': f'Failed to start Appium: {stderr}',
                    'stdout': stdout
                }), 500

        except FileNotFoundError:
            return jsonify({
                'status': 'error',
                'message': 'Appium not found. Please install Appium first: npm install -g appium'
            }), 500
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error starting Appium: {str(e)}'
            }), 500

    @app.route('/api/appium/stop', methods=['POST'])
    def stop_appium():
        """Stop Appium server"""
        try:
            import psutil

            killed_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'node' in proc.info['name'].lower():
                        if proc.info['cmdline'] and any('appium' in str(cmd).lower() for cmd in proc.info['cmdline']):
                            proc.terminate()
                            killed_processes.append(proc.info['pid'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            if killed_processes:
                return jsonify({
                    'status': 'success',
                    'message': f'Stopped Appium processes: {killed_processes}'
                })
            else:
                return jsonify({
                    'status': 'info',
                    'message': 'No Appium processes found running'
                })

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error stopping Appium: {str(e)}'
            }), 500

    @app.route('/api/appium/status', methods=['GET'])
    def appium_status():
        """Check Appium server status"""
        try:
            import psutil
            import requests

            # Check if Appium process is running
            appium_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'node' in proc.info['name'].lower():
                        if proc.info['cmdline'] and any('appium' in str(cmd).lower() for cmd in proc.info['cmdline']):
                            appium_processes.append({
                                'pid': proc.info['pid'],
                                'cmdline': ' '.join(proc.info['cmdline'])
                            })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Check if Appium server is responding
            server_responding = False
            try:
                response = requests.get('http://localhost:4723/status', timeout=5)
                server_responding = response.status_code == 200
            except:
                pass

            return jsonify({
                'status': 'success',
                'running': len(appium_processes) > 0,
                'responding': server_responding,
                'processes': appium_processes,
                'port': 4723
            })

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error checking Appium status: {str(e)}'
            }), 500

    @app.route('/api/emulator/list', methods=['GET'])
    def list_emulators():
        """List available Android emulators"""
        try:
            import subprocess

            # Get list of available AVDs
            result = subprocess.run(
                ['emulator', '-list-avds'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                avds = [line.strip() for line in result.stdout.strip().split('\n') if line.strip()]
                return jsonify({
                    'status': 'success',
                    'emulators': avds
                })
            else:
                return jsonify({
                    'status': 'error',
                    'message': f'Failed to list emulators: {result.stderr}'
                }), 500

        except FileNotFoundError:
            return jsonify({
                'status': 'error',
                'message': 'Android emulator not found. Please install Android SDK and set up PATH.'
            }), 500
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error listing emulators: {str(e)}'
            }), 500

    @app.route('/api/emulator/start', methods=['POST'])
    def start_emulator():
        """Start Android emulator"""
        try:
            import subprocess
            import psutil

            data = request.get_json() or {}
            emulator_name = data.get('emulator_name', 'Pixel_7_API_34')  # Default emulator

            # Check if emulator is already running
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'emulator' in proc.info['name'].lower():
                        if proc.info['cmdline'] and any(emulator_name in str(cmd) for cmd in proc.info['cmdline']):
                            return jsonify({
                                'status': 'success',
                                'message': f'Emulator {emulator_name} is already running',
                                'pid': proc.info['pid']
                            })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Start emulator
            process = subprocess.Popen(
                ['emulator', '-avd', emulator_name, '-no-snapshot-save', '-no-audio'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            return jsonify({
                'status': 'success',
                'message': f'Starting emulator {emulator_name}...',
                'pid': process.pid,
                'emulator_name': emulator_name
            })

        except FileNotFoundError:
            return jsonify({
                'status': 'error',
                'message': 'Android emulator not found. Please install Android SDK and set up PATH.'
            }), 500
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error starting emulator: {str(e)}'
            }), 500

    @app.route('/api/emulator/stop', methods=['POST'])
    def stop_emulator():
        """Stop Android emulator"""
        try:
            import subprocess
            import psutil

            killed_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'emulator' in proc.info['name'].lower():
                        proc.terminate()
                        killed_processes.append(proc.info['pid'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            if killed_processes:
                return jsonify({
                    'status': 'success',
                    'message': f'Stopped emulator processes: {killed_processes}'
                })
            else:
                return jsonify({
                    'status': 'info',
                    'message': 'No emulator processes found running'
                })

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error stopping emulator: {str(e)}'
            }), 500

    @app.route('/api/emulator/status', methods=['GET'])
    def emulator_status():
        """Check emulator status"""
        try:
            import subprocess
            import psutil

            # Check running emulator processes
            emulator_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'emulator' in proc.info['name'].lower():
                        emulator_processes.append({
                            'pid': proc.info['pid'],
                            'cmdline': ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Check connected devices via ADB
            connected_devices = []
            try:
                result = subprocess.run(
                    ['adb', 'devices'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')[1:]  # Skip header
                    for line in lines:
                        if line.strip() and '\tdevice' in line:
                            device_id = line.split('\t')[0]
                            connected_devices.append(device_id)
            except:
                pass

            return jsonify({
                'status': 'success',
                'running': len(emulator_processes) > 0,
                'processes': emulator_processes,
                'connected_devices': connected_devices
            })

        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Error checking emulator status: {str(e)}'
            }), 500



    # Initialize API documentation
    api = Api(
        app,
        version='1.0',
        title='AI Mobile Automation API',
        description='REST API for AI-powered mobile test automation',
        doc='/docs/'
    )
    
    # Initialize logger
    logger = get_logger("api")
    
    # Initialize test executor (will be created per request to avoid threading issues)
    config_manager = ConfigManager()
    
    # Define API models for documentation
    test_scenario_model = api.model('TestScenario', {
        'scenario_text': fields.String(required=True, description='Natural language test scenario'),
        'app_config': fields.Raw(required=True, description='Application configuration'),
        'device_config': fields.String(description='Device configuration name', default='android_emulator')
    })
    
    structured_scenario_model = api.model('StructuredScenario', {
        'name': fields.String(required=True, description='Test scenario name'),
        'description': fields.String(description='Test description'),
        'steps': fields.List(fields.Raw, required=True, description='Test steps'),
        'app_config': fields.Raw(required=True, description='Application configuration'),
        'device_config': fields.String(description='Device configuration name', default='android_emulator')
    })
    
    test_result_model = api.model('TestResult', {
        'test_id': fields.String(description='Unique test identifier'),
        'test_name': fields.String(description='Test name'),
        'status': fields.String(description='Test status (passed/failed/running)'),
        'duration': fields.Float(description='Test duration in seconds'),
        'steps_executed': fields.Integer(description='Number of steps executed'),
        'steps_passed': fields.Integer(description='Number of steps passed'),
        'steps_failed': fields.Integer(description='Number of steps failed'),
        'error_message': fields.String(description='Error message if failed'),
        'report_path': fields.String(description='Path to detailed report')
    })
    
    # Create namespaces
    test_ns = Namespace('test', description='Test execution operations')
    device_ns = Namespace('device', description='Device management operations')
    scenario_ns = Namespace('scenario', description='Scenario parsing operations')
    system_ns = Namespace('system', description='System operations')
    
    api.add_namespace(test_ns, path='/api/test')
    api.add_namespace(device_ns, path='/api/device')
    api.add_namespace(scenario_ns, path='/api/scenario')
    api.add_namespace(system_ns, path='/api/system')
    
    # Test execution endpoints
    @test_ns.route('/execute')
    class TestExecution(Resource):
        @test_ns.expect(test_scenario_model)
        @test_ns.marshal_with(test_result_model)
        def post(self):
            """Execute a natural language test scenario"""
            try:
                data = request.get_json()
                
                if not data:
                    raise BadRequest("No JSON data provided")
                
                scenario_text = data.get('scenario_text')
                app_config = data.get('app_config', {})
                device_config = data.get('device_config', 'android_emulator')
                
                if not scenario_text:
                    raise BadRequest("scenario_text is required")
                
                if not app_config:
                    raise BadRequest("app_config is required")
                
                # Add device config to app config
                app_config['device_config'] = device_config
                
                # Execute test
                executor = AITestExecutor()
                result = executor.execute_natural_language_scenario(scenario_text, app_config)
                
                logger.info(f"Test executed: {result['test_id']} - {result['status']}")
                return result
                
            except BadRequest:
                raise
            except Exception as e:
                logger.error(f"Test execution failed: {str(e)}")
                logger.error(traceback.format_exc())
                raise InternalServerError(f"Test execution failed: {str(e)}")
    
    @test_ns.route('/execute-structured')
    class StructuredTestExecution(Resource):
        @test_ns.expect(structured_scenario_model)
        @test_ns.marshal_with(test_result_model)
        def post(self):
            """Execute a structured test scenario"""
            try:
                data = request.get_json()
                
                if not data:
                    raise BadRequest("No JSON data provided")
                
                scenario_data = {
                    'name': data.get('name'),
                    'description': data.get('description', ''),
                    'steps': data.get('steps', [])
                }
                
                app_config = data.get('app_config', {})
                device_config = data.get('device_config', 'android_emulator')
                
                if not scenario_data['name']:
                    raise BadRequest("name is required")
                
                if not scenario_data['steps']:
                    raise BadRequest("steps are required")
                
                if not app_config:
                    raise BadRequest("app_config is required")
                
                # Add device config to app config
                app_config['device_config'] = device_config
                
                # Execute test
                executor = AITestExecutor()
                result = executor.execute_structured_scenario(scenario_data, app_config)
                
                logger.info(f"Structured test executed: {result['test_id']} - {result['status']}")
                return result
                
            except BadRequest:
                raise
            except Exception as e:
                logger.error(f"Structured test execution failed: {str(e)}")
                raise InternalServerError(f"Structured test execution failed: {str(e)}")
    
    @test_ns.route('/status/<string:test_id>')
    class TestStatus(Resource):
        def get(self, test_id):
            """Get test execution status"""
            try:
                executor = AITestExecutor()
                result = executor.get_execution_report(test_id)
                
                if not result:
                    raise NotFound(f"Test not found: {test_id}")
                
                return result
                
            except NotFound:
                raise
            except Exception as e:
                logger.error(f"Failed to get test status: {str(e)}")
                raise InternalServerError(f"Failed to get test status: {str(e)}")
    
    @test_ns.route('/report/<string:test_id>')
    class TestReport(Resource):
        def get(self, test_id):
            """Get detailed test report"""
            try:
                executor = AITestExecutor()
                result = executor.get_execution_report(test_id)
                
                if not result:
                    raise NotFound(f"Test not found: {test_id}")
                
                report_path = result.get('report_path')
                if report_path:
                    return send_file(report_path, as_attachment=True)
                else:
                    return result
                
            except NotFound:
                raise
            except Exception as e:
                logger.error(f"Failed to get test report: {str(e)}")
                raise InternalServerError(f"Failed to get test report: {str(e)}")
    
    # Device management endpoints
    @device_ns.route('/list')
    class DeviceList(Resource):
        def get(self):
            """List connected devices"""
            try:
                executor = AITestExecutor()
                devices = executor.list_devices()
                
                return {
                    'devices': devices,
                    'count': len(devices)
                }
                
            except Exception as e:
                logger.error(f"Failed to list devices: {str(e)}")
                raise InternalServerError(f"Failed to list devices: {str(e)}")
    
    @device_ns.route('/connect')
    class DeviceConnect(Resource):
        def post(self):
            """Connect to a device"""
            try:
                data = request.get_json()
                device_config = data.get('device_config', 'android_emulator')
                app_config = data.get('app_config', {})
                
                executor = AITestExecutor()
                session_id = executor.device_manager.connect_device(device_config, app_config)
                
                return {
                    'session_id': session_id,
                    'status': 'connected'
                }
                
            except Exception as e:
                logger.error(f"Failed to connect device: {str(e)}")
                raise InternalServerError(f"Failed to connect device: {str(e)}")
    
    # Scenario parsing endpoints
    @scenario_ns.route('/parse')
    class ScenarioParse(Resource):
        def post(self):
            """Parse natural language scenario"""
            try:
                data = request.get_json()
                scenario_text = data.get('scenario_text')
                app_context = data.get('app_context', {})
                
                if not scenario_text:
                    raise BadRequest("scenario_text is required")
                
                # This would use the AI scenario parser
                # For now, return a simple parsed structure
                parsed = {
                    'name': 'Parsed Scenario',
                    'description': 'Scenario parsed from natural language',
                    'steps': [
                        {
                            'step_number': 1,
                            'action': 'unknown',
                            'description': scenario_text,
                            'target': '',
                            'value': ''
                        }
                    ]
                }
                
                return parsed
                
            except BadRequest:
                raise
            except Exception as e:
                logger.error(f"Failed to parse scenario: {str(e)}")
                raise InternalServerError(f"Failed to parse scenario: {str(e)}")
    
    # System endpoints
    @system_ns.route('/health')
    class HealthCheck(Resource):
        def get(self):
            """Health check endpoint"""
            try:
                executor = AITestExecutor()
                status = executor.get_status()
                
                return {
                    'status': 'healthy',
                    'timestamp': datetime.now().isoformat(),
                    'framework_status': status
                }
                
            except Exception as e:
                logger.error(f"Health check failed: {str(e)}")
                return {
                    'status': 'unhealthy',
                    'timestamp': datetime.now().isoformat(),
                    'error': str(e)
                }, 500
    
    @system_ns.route('/info')
    class SystemInfo(Resource):
        def get(self):
            """Get system information"""
            return {
                'name': 'AI Mobile Automation Framework',
                'version': '1.0.0',
                'api_version': '1.0',
                'timestamp': datetime.now().isoformat()
            }
    

    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Bad request', 'message': str(error)}), 400
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found', 'message': str(error)}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error', 'message': str(error)}), 500
    
    return app
