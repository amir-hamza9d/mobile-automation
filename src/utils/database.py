"""
Database utilities for AI Mobile Automation Framework
"""

import sqlite3
import json
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
import threading

from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize database manager
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("database")
        
        # Load database configuration
        self.db_config = config_manager.get('database', {})
        self.db_type = self.db_config.get('type', 'sqlite')
        
        # Thread-local storage for connections
        self._local = threading.local()
        
        # Initialize database
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database and create tables"""
        try:
            if self.db_type == 'sqlite':
                self._initialize_sqlite()
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")
                
            self.logger.info(f"Database initialized: {self.db_type}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {str(e)}")
            raise
    
    def _initialize_sqlite(self):
        """Initialize SQLite database"""
        sqlite_config = self.db_config.get('sqlite', {})
        db_path = Path(sqlite_config.get('path', './data/automation.db'))
        
        # Create directory if it doesn't exist
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = str(db_path)
        
        # Create tables
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Test executions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id TEXT UNIQUE NOT NULL,
                    test_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    duration REAL,
                    steps_executed INTEGER DEFAULT 0,
                    steps_passed INTEGER DEFAULT 0,
                    steps_failed INTEGER DEFAULT 0,
                    error_message TEXT,
                    report_path TEXT,
                    session_id TEXT,
                    app_config TEXT,
                    device_config TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Test steps table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_steps (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id TEXT NOT NULL,
                    step_number INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    target TEXT,
                    value TEXT,
                    description TEXT,
                    status TEXT,
                    duration REAL,
                    screenshot_path TEXT,
                    error_message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (test_id) REFERENCES test_executions (test_id)
                )
            ''')
            
            # Device sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS device_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    platform TEXT NOT NULL,
                    device_name TEXT,
                    platform_version TEXT,
                    automation_name TEXT,
                    status TEXT DEFAULT 'connected',
                    connected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    disconnected_at TIMESTAMP,
                    app_package TEXT,
                    bundle_id TEXT
                )
            ''')
            
            # System metrics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    metric_unit TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
    
    def get_connection(self):
        """
        Get database connection (thread-safe)
        
        Returns:
            Database connection
        """
        if not hasattr(self._local, 'connection'):
            if self.db_type == 'sqlite':
                self._local.connection = sqlite3.connect(
                    self.db_path,
                    check_same_thread=False,
                    timeout=30.0
                )
                self._local.connection.row_factory = sqlite3.Row
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")
        
        return self._local.connection
    
    def close_connection(self):
        """Close database connection for current thread"""
        if hasattr(self._local, 'connection'):
            self._local.connection.close()
            delattr(self._local, 'connection')
    
    def save_test_execution(self, test_result: Dict[str, Any]) -> bool:
        """
        Save test execution result to database
        
        Args:
            test_result: Test execution result
            
        Returns:
            True if saved successfully
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO test_executions 
                    (test_id, test_name, status, start_time, end_time, duration,
                     steps_executed, steps_passed, steps_failed, error_message,
                     report_path, session_id, app_config, device_config)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    test_result.get('test_id'),
                    test_result.get('test_name'),
                    test_result.get('status'),
                    test_result.get('start_time'),
                    test_result.get('end_time'),
                    test_result.get('duration'),
                    test_result.get('steps_executed', 0),
                    test_result.get('steps_passed', 0),
                    test_result.get('steps_failed', 0),
                    test_result.get('error_message'),
                    test_result.get('report_path'),
                    test_result.get('session_id'),
                    json.dumps(test_result.get('app_config', {})),
                    test_result.get('device_config')
                ))
                
                conn.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to save test execution: {str(e)}")
            return False
    
    def get_test_execution(self, test_id: str) -> Optional[Dict[str, Any]]:
        """
        Get test execution by ID
        
        Args:
            test_id: Test identifier
            
        Returns:
            Test execution data or None
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM test_executions WHERE test_id = ?
                ''', (test_id,))
                
                row = cursor.fetchone()
                if row:
                    result = dict(row)
                    # Parse JSON fields
                    if result.get('app_config'):
                        result['app_config'] = json.loads(result['app_config'])
                    return result
                
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to get test execution: {str(e)}")
            return None
    
    def get_recent_test_executions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get recent test executions
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of test executions
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM test_executions 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (limit,))
                
                results = []
                for row in cursor.fetchall():
                    result = dict(row)
                    # Parse JSON fields
                    if result.get('app_config'):
                        result['app_config'] = json.loads(result['app_config'])
                    results.append(result)
                
                return results
                
        except Exception as e:
            self.logger.error(f"Failed to get recent test executions: {str(e)}")
            return []
    
    def save_device_session(self, session_info: Dict[str, Any]) -> bool:
        """
        Save device session information
        
        Args:
            session_info: Device session information
            
        Returns:
            True if saved successfully
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO device_sessions 
                    (session_id, platform, device_name, platform_version,
                     automation_name, status, app_package, bundle_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    session_info.get('session_id'),
                    session_info.get('platform'),
                    session_info.get('device_name'),
                    session_info.get('platform_version'),
                    session_info.get('automation_name'),
                    session_info.get('status', 'connected'),
                    session_info.get('app_config', {}).get('app_package'),
                    session_info.get('app_config', {}).get('bundle_id')
                ))
                
                conn.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to save device session: {str(e)}")
            return False
    
    def update_device_session_status(self, session_id: str, status: str) -> bool:
        """
        Update device session status
        
        Args:
            session_id: Session identifier
            status: New status
            
        Returns:
            True if updated successfully
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE device_sessions 
                    SET status = ?, disconnected_at = CASE WHEN ? = 'disconnected' THEN CURRENT_TIMESTAMP ELSE NULL END
                    WHERE session_id = ?
                ''', (status, status, session_id))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            self.logger.error(f"Failed to update device session status: {str(e)}")
            return False
    
    def get_test_statistics(self, days: int = 7) -> Dict[str, Any]:
        """
        Get test execution statistics
        
        Args:
            days: Number of days to include
            
        Returns:
            Statistics dictionary
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get statistics for the specified period
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_tests,
                        SUM(CASE WHEN status = 'passed' THEN 1 ELSE 0 END) as passed_tests,
                        SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_tests,
                        AVG(duration) as avg_duration,
                        MIN(duration) as min_duration,
                        MAX(duration) as max_duration
                    FROM test_executions 
                    WHERE created_at >= datetime('now', '-{} days')
                '''.format(days))
                
                row = cursor.fetchone()
                if row:
                    stats = dict(row)
                    
                    # Calculate success rate
                    total = stats.get('total_tests', 0)
                    passed = stats.get('passed_tests', 0)
                    stats['success_rate'] = (passed / total * 100) if total > 0 else 0
                    
                    return stats
                
                return {}
                
        except Exception as e:
            self.logger.error(f"Failed to get test statistics: {str(e)}")
            return {}
    
    def save_system_metric(self, metric_name: str, metric_value: float, 
                          metric_unit: str = None) -> bool:
        """
        Save system metric
        
        Args:
            metric_name: Name of the metric
            metric_value: Metric value
            metric_unit: Unit of measurement
            
        Returns:
            True if saved successfully
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO system_metrics (metric_name, metric_value, metric_unit)
                    VALUES (?, ?, ?)
                ''', (metric_name, metric_value, metric_unit))
                
                conn.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to save system metric: {str(e)}")
            return False
    
    def cleanup_old_data(self, retention_days: int = 30) -> bool:
        """
        Clean up old data from database
        
        Args:
            retention_days: Number of days to retain data
            
        Returns:
            True if cleanup was successful
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Clean up old test executions
                cursor.execute('''
                    DELETE FROM test_executions 
                    WHERE created_at < datetime('now', '-{} days')
                '''.format(retention_days))
                
                # Clean up old test steps
                cursor.execute('''
                    DELETE FROM test_steps 
                    WHERE timestamp < datetime('now', '-{} days')
                '''.format(retention_days))
                
                # Clean up old system metrics
                cursor.execute('''
                    DELETE FROM system_metrics 
                    WHERE timestamp < datetime('now', '-{} days')
                '''.format(retention_days))
                
                conn.commit()
                
                self.logger.info(f"Cleaned up data older than {retention_days} days")
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to cleanup old data: {str(e)}")
            return False
