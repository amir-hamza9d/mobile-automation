"""
Learning Module for AI Mobile Automation Framework
Implements adaptive learning and pattern recognition
"""

import json
import pickle
import time
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict, Counter
import sqlite3

from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


class LearningModule:
    """Adaptive learning system for mobile automation"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize learning module
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("learning_module")
        
        # Learning data storage
        self.knowledge_base_path = Path("data/knowledge_base.db")
        self.patterns_cache = {}
        self.success_patterns = defaultdict(list)
        self.failure_patterns = defaultdict(list)
        
        # Initialize database
        self._initialize_database()
        
        # Load existing patterns
        self._load_patterns()
        
    def _initialize_database(self):
        """Initialize SQLite database for learning data"""
        try:
            self.knowledge_base_path.parent.mkdir(parents=True, exist_ok=True)
            
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            # Create tables
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS interaction_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_package TEXT,
                    screen_context TEXT,
                    action_type TEXT,
                    element_locator TEXT,
                    success BOOLEAN,
                    timestamp REAL,
                    metadata TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS element_mappings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_package TEXT,
                    element_description TEXT,
                    successful_locator TEXT,
                    locator_type TEXT,
                    confidence REAL,
                    usage_count INTEGER DEFAULT 1,
                    last_used REAL
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS adaptation_strategies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    failure_context TEXT,
                    adaptation_strategy TEXT,
                    success_rate REAL,
                    usage_count INTEGER DEFAULT 1,
                    last_used REAL
                )
            ''')
            
            conn.commit()
            conn.close()
            
            self.logger.info("Learning database initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize learning database: {str(e)}")
    
    def record_interaction(self, app_package: str, screen_context: str, 
                         action_type: str, element_locator: str, 
                         success: bool, metadata: Dict[str, Any] = None):
        """
        Record an interaction for learning
        
        Args:
            app_package: Application package name
            screen_context: Context of the screen (activity, page, etc.)
            action_type: Type of action performed
            element_locator: Element locator used
            success: Whether the interaction was successful
            metadata: Additional metadata
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO interaction_patterns 
                (app_package, screen_context, action_type, element_locator, success, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                app_package,
                screen_context,
                action_type,
                element_locator,
                success,
                time.time(),
                json.dumps(metadata or {})
            ))
            
            conn.commit()
            conn.close()
            
            # Update in-memory patterns
            pattern_key = f"{app_package}:{screen_context}:{action_type}"
            if success:
                self.success_patterns[pattern_key].append({
                    'locator': element_locator,
                    'timestamp': time.time(),
                    'metadata': metadata
                })
            else:
                self.failure_patterns[pattern_key].append({
                    'locator': element_locator,
                    'timestamp': time.time(),
                    'metadata': metadata
                })
            
            self.logger.debug(f"Recorded interaction: {pattern_key} - {'success' if success else 'failure'}")
            
        except Exception as e:
            self.logger.error(f"Failed to record interaction: {str(e)}")
    
    def record_element_mapping(self, app_package: str, element_description: str, 
                             successful_locator: str, locator_type: str, 
                             confidence: float = 1.0):
        """
        Record a successful element mapping
        
        Args:
            app_package: Application package name
            element_description: Natural language description of element
            successful_locator: Locator that worked
            locator_type: Type of locator (id, xpath, etc.)
            confidence: Confidence in this mapping
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            # Check if mapping already exists
            cursor.execute('''
                SELECT id, usage_count FROM element_mappings 
                WHERE app_package = ? AND element_description = ? AND successful_locator = ?
            ''', (app_package, element_description, successful_locator))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update existing mapping
                cursor.execute('''
                    UPDATE element_mappings 
                    SET usage_count = usage_count + 1, last_used = ?, confidence = ?
                    WHERE id = ?
                ''', (time.time(), confidence, existing[0]))
            else:
                # Insert new mapping
                cursor.execute('''
                    INSERT INTO element_mappings 
                    (app_package, element_description, successful_locator, locator_type, confidence, last_used)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (app_package, element_description, successful_locator, locator_type, confidence, time.time()))
            
            conn.commit()
            conn.close()
            
            self.logger.debug(f"Recorded element mapping: {element_description} -> {successful_locator}")
            
        except Exception as e:
            self.logger.error(f"Failed to record element mapping: {str(e)}")
    
    def get_best_locator_for_element(self, app_package: str, 
                                   element_description: str) -> Optional[Dict[str, Any]]:
        """
        Get the best known locator for an element description
        
        Args:
            app_package: Application package name
            element_description: Natural language description of element
            
        Returns:
            Best locator information or None
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT successful_locator, locator_type, confidence, usage_count, last_used
                FROM element_mappings 
                WHERE app_package = ? AND element_description LIKE ?
                ORDER BY confidence DESC, usage_count DESC, last_used DESC
                LIMIT 1
            ''', (app_package, f"%{element_description}%"))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'locator': result[0],
                    'locator_type': result[1],
                    'confidence': result[2],
                    'usage_count': result[3],
                    'last_used': result[4]
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get best locator: {str(e)}")
            return None
    
    def get_adaptation_strategy(self, failure_context: str) -> Optional[Dict[str, Any]]:
        """
        Get the best adaptation strategy for a failure context
        
        Args:
            failure_context: Context of the failure
            
        Returns:
            Best adaptation strategy or None
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT adaptation_strategy, success_rate, usage_count
                FROM adaptation_strategies 
                WHERE failure_context = ?
                ORDER BY success_rate DESC, usage_count DESC
                LIMIT 1
            ''', (failure_context,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'strategy': json.loads(result[0]),
                    'success_rate': result[1],
                    'usage_count': result[2]
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get adaptation strategy: {str(e)}")
            return None
    
    def record_adaptation_result(self, failure_context: str, 
                               adaptation_strategy: Dict[str, Any], 
                               success: bool):
        """
        Record the result of an adaptation strategy
        
        Args:
            failure_context: Context of the original failure
            adaptation_strategy: Strategy that was used
            success: Whether the adaptation was successful
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            strategy_json = json.dumps(adaptation_strategy)
            
            # Check if strategy already exists
            cursor.execute('''
                SELECT id, success_rate, usage_count FROM adaptation_strategies 
                WHERE failure_context = ? AND adaptation_strategy = ?
            ''', (failure_context, strategy_json))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update existing strategy
                old_success_rate = existing[1]
                old_usage_count = existing[2]
                
                # Calculate new success rate
                total_successes = old_success_rate * old_usage_count
                if success:
                    total_successes += 1
                
                new_usage_count = old_usage_count + 1
                new_success_rate = total_successes / new_usage_count
                
                cursor.execute('''
                    UPDATE adaptation_strategies 
                    SET success_rate = ?, usage_count = ?, last_used = ?
                    WHERE id = ?
                ''', (new_success_rate, new_usage_count, time.time(), existing[0]))
            else:
                # Insert new strategy
                success_rate = 1.0 if success else 0.0
                cursor.execute('''
                    INSERT INTO adaptation_strategies 
                    (failure_context, adaptation_strategy, success_rate, last_used)
                    VALUES (?, ?, ?, ?)
                ''', (failure_context, strategy_json, success_rate, time.time()))
            
            conn.commit()
            conn.close()
            
            self.logger.debug(f"Recorded adaptation result: {success}")
            
        except Exception as e:
            self.logger.error(f"Failed to record adaptation result: {str(e)}")
    
    def analyze_patterns(self, app_package: str) -> Dict[str, Any]:
        """
        Analyze patterns for a specific app
        
        Args:
            app_package: Application package name
            
        Returns:
            Pattern analysis results
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            # Get interaction statistics
            cursor.execute('''
                SELECT action_type, success, COUNT(*) as count
                FROM interaction_patterns 
                WHERE app_package = ?
                GROUP BY action_type, success
            ''', (app_package,))
            
            interaction_stats = {}
            for row in cursor.fetchall():
                action_type = row[0]
                success = row[1]
                count = row[2]
                
                if action_type not in interaction_stats:
                    interaction_stats[action_type] = {'success': 0, 'failure': 0}
                
                if success:
                    interaction_stats[action_type]['success'] = count
                else:
                    interaction_stats[action_type]['failure'] = count
            
            # Get most successful locators
            cursor.execute('''
                SELECT element_description, successful_locator, confidence, usage_count
                FROM element_mappings 
                WHERE app_package = ?
                ORDER BY confidence DESC, usage_count DESC
                LIMIT 10
            ''', (app_package,))
            
            top_locators = []
            for row in cursor.fetchall():
                top_locators.append({
                    'description': row[0],
                    'locator': row[1],
                    'confidence': row[2],
                    'usage_count': row[3]
                })
            
            conn.close()
            
            return {
                'interaction_stats': interaction_stats,
                'top_locators': top_locators,
                'total_interactions': sum(
                    stats['success'] + stats['failure'] 
                    for stats in interaction_stats.values()
                )
            }
            
        except Exception as e:
            self.logger.error(f"Failed to analyze patterns: {str(e)}")
            return {}
    
    def _load_patterns(self):
        """Load existing patterns from database into memory"""
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            # Load recent successful patterns
            cursor.execute('''
                SELECT app_package, screen_context, action_type, element_locator, metadata
                FROM interaction_patterns 
                WHERE success = 1 AND timestamp > ?
                ORDER BY timestamp DESC
                LIMIT 1000
            ''', (time.time() - 86400 * 30,))  # Last 30 days
            
            for row in cursor.fetchall():
                pattern_key = f"{row[0]}:{row[1]}:{row[2]}"
                self.success_patterns[pattern_key].append({
                    'locator': row[3],
                    'metadata': json.loads(row[4]) if row[4] else {}
                })
            
            conn.close()
            
            self.logger.info(f"Loaded {len(self.success_patterns)} pattern groups")
            
        except Exception as e:
            self.logger.error(f"Failed to load patterns: {str(e)}")
    
    def get_learning_statistics(self) -> Dict[str, Any]:
        """
        Get learning module statistics
        
        Returns:
            Statistics about learned patterns
        """
        try:
            conn = sqlite3.connect(self.knowledge_base_path)
            cursor = conn.cursor()
            
            # Count total interactions
            cursor.execute('SELECT COUNT(*) FROM interaction_patterns')
            total_interactions = cursor.fetchone()[0]
            
            # Count successful interactions
            cursor.execute('SELECT COUNT(*) FROM interaction_patterns WHERE success = 1')
            successful_interactions = cursor.fetchone()[0]
            
            # Count element mappings
            cursor.execute('SELECT COUNT(*) FROM element_mappings')
            element_mappings = cursor.fetchone()[0]
            
            # Count adaptation strategies
            cursor.execute('SELECT COUNT(*) FROM adaptation_strategies')
            adaptation_strategies = cursor.fetchone()[0]
            
            conn.close()
            
            success_rate = (successful_interactions / total_interactions * 100) if total_interactions > 0 else 0
            
            return {
                'total_interactions': total_interactions,
                'successful_interactions': successful_interactions,
                'success_rate': round(success_rate, 2),
                'element_mappings': element_mappings,
                'adaptation_strategies': adaptation_strategies,
                'pattern_groups': len(self.success_patterns)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get learning statistics: {str(e)}")
            return {}
