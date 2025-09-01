#!/usr/bin/env python3
"""
AI Mobile Automation Framework - Main Entry Point
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.config_manager import ConfigManager
from src.utils.logger import setup_logging
from src.core.test_executor import AITestExecutor
from src.api.routes import create_app


def setup_environment():
    """Setup the framework environment"""
    # Create necessary directories
    directories = [
        "logs",
        "reports", 
        "data",
        "screenshots",
        "temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✓ Environment setup complete")


def run_api_server(config):
    """Run the web API server"""
    app = create_app(config)
    
    host = config.get('api', {}).get('host', '0.0.0.0')
    port = config.get('api', {}).get('port', 5000)
    debug = config.get('api', {}).get('debug', False)
    
    print(f"🚀 Starting API server on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)


def run_test_scenario(scenario_file, config):
    """Run a test scenario from file"""
    executor = AITestExecutor(config)
    
    print(f"📱 Executing test scenario: {scenario_file}")
    
    # Load and execute scenario
    try:
        with open(scenario_file, 'r') as f:
            if scenario_file.endswith('.yaml') or scenario_file.endswith('.yml'):
                import yaml
                scenario_data = yaml.safe_load(f)
            else:
                import json
                scenario_data = json.load(f)
        
        # Execute the scenario
        result = executor.execute_scenario(scenario_data)
        
        print(f"✅ Test completed with result: {result['status']}")
        if result.get('report_path'):
            print(f"📊 Report saved to: {result['report_path']}")
            
    except Exception as e:
        print(f"❌ Test execution failed: {str(e)}")
        return False
    
    return True


def run_interactive_mode(config):
    """Run in interactive mode"""
    executor = AITestExecutor(config)
    
    print("🤖 AI Mobile Automation Framework - Interactive Mode")
    print("Type 'help' for commands, 'quit' to exit")
    
    while True:
        try:
            user_input = input("\n> ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
                
            elif user_input.lower() == 'help':
                print("""
Available commands:
  help                    - Show this help message
  status                  - Show framework status
  devices                 - List connected devices
  test <scenario>         - Run natural language test
  quit/exit/q            - Exit interactive mode
                """)
                
            elif user_input.lower() == 'status':
                status = executor.get_status()
                print(f"Framework Status: {status}")
                
            elif user_input.lower() == 'devices':
                devices = executor.list_devices()
                print("Connected devices:")
                for device in devices:
                    print(f"  - {device}")
                    
            elif user_input.startswith('test '):
                scenario = user_input[5:].strip()
                print(f"🧪 Running test: {scenario}")
                
                result = executor.execute_natural_language_scenario(
                    scenario, 
                    app_config={"platform": "android"}
                )
                
                print(f"Result: {result['status']}")
                
            else:
                print("❓ Unknown command. Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="AI Mobile Automation Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main                                    # Interactive mode
  python -m src.main --server                           # Start API server
  python -m src.main --test tests/sample_scenarios/calculator_tests.yaml
  python -m src.main --config config/custom_config.yaml
        """
    )
    
    parser.add_argument(
        '--config', '-c',
        default='config/default_config.yaml',
        help='Configuration file path'
    )
    
    parser.add_argument(
        '--server', '-s',
        action='store_true',
        help='Start the web API server'
    )
    
    parser.add_argument(
        '--test', '-t',
        help='Run test scenario from file'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Run in interactive mode (default)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Setup environment
    setup_environment()
    
    # Load configuration
    try:
        config_manager = ConfigManager(args.config)
        config = config_manager.get_config()
        print(f"✓ Configuration loaded from: {args.config}")
    except Exception as e:
        print(f"❌ Failed to load configuration: {str(e)}")
        return 1
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(config, log_level)
    
    print("🤖 AI Mobile Automation Framework v1.0.0")
    print("=" * 50)
    
    # Determine mode and run
    try:
        if args.server:
            run_api_server(config)
        elif args.test:
            success = run_test_scenario(args.test, config)
            return 0 if success else 1
        else:
            # Default to interactive mode
            run_interactive_mode(config)
            
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
        return 0
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
