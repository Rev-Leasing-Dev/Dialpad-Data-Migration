"""
Data structure analyzer for Dialpad migration project.

This module analyzes the structure and content of Dialpad API responses
to understand data relationships and plan migration strategies.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from collections import defaultdict, Counter

import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from ..utils.logger import get_logger

console = Console()
logger = get_logger(__name__)

class DialpadDataAnalyzer:
    """Analyzes Dialpad API data structures and relationships."""
    
    def __init__(self, data_dir: str = "data"):
        """Initialize the analyzer.
        
        Args:
            data_dir: Directory containing data files
        """
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        self.exports_dir = self.data_dir / "exports"
        
        # Ensure directories exist
        for directory in [self.raw_dir, self.processed_dir, self.exports_dir]:
            directory.mkdir(parents=True, exist_ok=True)
            
        self.analysis_results = {}
        
    def analyze_api_response(self, response_data: Dict[str, Any], 
                           endpoint_name: str) -> Dict[str, Any]:
        """Analyze a single API response.
        
        Args:
            response_data: API response data
            endpoint_name: Name of the API endpoint
            
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing {endpoint_name} API response")
        
        analysis = {
            'endpoint': endpoint_name,
            'timestamp': datetime.now().isoformat(),
            'data_type': type(response_data).__name__,
            'structure': self._analyze_structure(response_data),
            'statistics': self._calculate_statistics(response_data),
            'relationships': self._identify_relationships(response_data),
            'data_quality': self._assess_data_quality(response_data),
            'migration_notes': self._generate_migration_notes(response_data)
        }
        
        # Save analysis
        self.analysis_results[endpoint_name] = analysis
        
        # Save raw response for reference
        self._save_raw_response(response_data, endpoint_name)
        
        return analysis
        
    def _analyze_structure(self, data: Any, max_depth: int = 5, 
                          current_depth: int = 0) -> Dict[str, Any]:
        """Recursively analyze data structure.
        
        Args:
            data: Data to analyze
            max_depth: Maximum recursion depth
            current_depth: Current recursion depth
            
        Returns:
            Structure analysis
        """
        if current_depth >= max_depth:
            return {'type': 'max_depth_reached', 'value': str(data)[:100]}
            
        if isinstance(data, dict):
            structure = {
                'type': 'object',
                'keys': list(data.keys()),
                'key_count': len(data),
                'nested_structures': {},
                'sample_values': {}
            }
            
            for key, value in data.items():
                if isinstance(value, (dict, list)) and current_depth < max_depth - 1:
                    structure['nested_structures'][key] = self._analyze_structure(
                        value, max_depth, current_depth + 1
                    )
                else:
                    structure['sample_values'][key] = self._get_sample_value(value)
                    
            return structure
            
        elif isinstance(data, list):
            structure = {
                'type': 'array',
                'length': len(data),
                'item_types': list(set(type(item).__name__ for item in data)),
                'sample_items': []
            }
            
            # Analyze first few items
            for item in data[:3]:
                if isinstance(item, (dict, list)) and current_depth < max_depth - 1:
                    structure['sample_items'].append(
                        self._analyze_structure(item, max_depth, current_depth + 1)
                    )
                else:
                    structure['sample_items'].append(self._get_sample_value(item))
                    
            return structure
            
        else:
            return {
                'type': type(data).__name__,
                'value': self._get_sample_value(data)
            }
            
    def _get_sample_value(self, value: Any) -> str:
        """Get a sample value representation.
        
        Args:
            value: Value to represent
            
        Returns:
            String representation
        """
        if value is None:
            return "null"
        elif isinstance(value, (str, int, float, bool)):
            return str(value)[:100]  # Truncate long values
        else:
            return f"<{type(value).__name__}>"
            
    def _calculate_statistics(self, data: Any) -> Dict[str, Any]:
        """Calculate statistical information about the data.
        
        Args:
            data: Data to analyze
            
        Returns:
            Statistical information
        """
        stats = {
            'total_items': 0,
            'null_values': 0,
            'empty_values': 0,
            'unique_values': 0,
            'data_types': Counter(),
            'field_usage': defaultdict(int)
        }
        
        if isinstance(data, dict):
            stats['total_items'] = len(data)
            for key, value in data.items():
                stats['data_types'][type(value).__name__] += 1
                stats['field_usage'][key] += 1
                
                if value is None:
                    stats['null_values'] += 1
                elif isinstance(value, (str, list, dict)) and not value:
                    stats['empty_values'] += 1
                    
        elif isinstance(data, list):
            stats['total_items'] = len(data)
            for item in data:
                stats['data_types'][type(item).__name__] += 1
                
                if item is None:
                    stats['null_values'] += 1
                elif isinstance(item, (str, list, dict)) and not item:
                    stats['empty_values'] += 1
                    
        stats['unique_values'] = len(set(str(item) for item in data)) if isinstance(data, list) else 1
        
        return dict(stats)
        
    def _identify_relationships(self, data: Any) -> Dict[str, Any]:
        """Identify potential relationships in the data.
        
        Args:
            data: Data to analyze
            
        Returns:
            Relationship information
        """
        relationships = {
            'foreign_keys': [],
            'references': [],
            'dependencies': [],
            'circular_references': []
        }
        
        if isinstance(data, dict):
            # Look for ID fields
            for key, value in data.items():
                if 'id' in key.lower() and isinstance(value, (str, int)):
                    relationships['foreign_keys'].append({
                        'field': key,
                        'value': value,
                        'type': type(value).__name__
                    })
                    
        elif isinstance(data, list):
            # Look for common ID patterns across items
            id_fields = set()
            for item in data:
                if isinstance(item, dict):
                    for key in item.keys():
                        if 'id' in key.lower():
                            id_fields.add(key)
                            
            relationships['references'] = list(id_fields)
            
        return relationships
        
    def _assess_data_quality(self, data: Any) -> Dict[str, Any]:
        """Assess the quality of the data.
        
        Args:
            data: Data to assess
            
        Returns:
            Data quality assessment
        """
        quality = {
            'completeness': 0.0,
            'consistency': 0.0,
            'validity': 0.0,
            'issues': [],
            'recommendations': []
        }
        
        if isinstance(data, dict):
            total_fields = len(data)
            non_null_fields = sum(1 for v in data.values() if v is not None)
            quality['completeness'] = non_null_fields / total_fields if total_fields > 0 else 0
            
            # Check for consistency in data types
            type_counts = Counter(type(v).__name__ for v in data.values())
            quality['consistency'] = max(type_counts.values()) / total_fields if total_fields > 0 else 0
            
        elif isinstance(data, list):
            if not data:
                quality['issues'].append("Empty data list")
                quality['recommendations'].append("Verify data source")
                return quality
                
            # Check consistency across list items
            if isinstance(data[0], dict):
                expected_keys = set(data[0].keys())
                consistent_items = sum(
                    1 for item in data 
                    if isinstance(item, dict) and set(item.keys()) == expected_keys
                )
                quality['consistency'] = consistent_items / len(data)
                
        # Generate recommendations
        if quality['completeness'] < 0.8:
            quality['recommendations'].append("Consider data validation and cleaning")
            
        if quality['consistency'] < 0.9:
            quality['recommendations'].append("Standardize data structure across items")
            
        return quality
        
    def _generate_migration_notes(self, data: Any) -> List[str]:
        """Generate migration-specific notes.
        
        Args:
            data: Data analyzed
            
        Returns:
            List of migration notes
        """
        notes = []
        
        if isinstance(data, dict):
            if 'id' in data:
                notes.append("Contains primary identifier - suitable for migration")
            if 'created_at' in data or 'updated_at' in data:
                notes.append("Contains timestamp fields - useful for incremental migration")
                
        elif isinstance(data, list):
            notes.append(f"List with {len(data)} items - consider batch processing")
            if data and isinstance(data[0], dict):
                notes.append("Structured data - good candidate for database migration")
                
        # Check for potential issues
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (bytes, bytearray)):
                    notes.append(f"Binary data in field '{key}' - consider encoding strategy")
                    
        return notes
        
    def _save_raw_response(self, data: Any, endpoint_name: str):
        """Save raw API response to file.
        
        Args:
            data: Response data to save
            endpoint_name: Name of the endpoint
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{endpoint_name}_{timestamp}.json"
        filepath = self.raw_dir / filename
        
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info(f"Saved raw response to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save raw response: {e}")
            
    def generate_analysis_report(self) -> str:
        """Generate a comprehensive analysis report.
        
        Returns:
            Path to the generated report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.exports_dir / f"analysis_report_{timestamp}.html"
        
        # Create HTML report
        html_content = self._create_html_report()
        
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"Generated analysis report: {report_path}")
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            
        return str(report_path)
        
    def _create_html_report(self) -> str:
        """Create HTML content for the analysis report.
        
        Returns:
            HTML content string
        """
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Dialpad Data Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .endpoint {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; }}
                .structure {{ background: #f9f9f9; padding: 10px; margin: 10px 0; }}
                .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; }}
                .stat-card {{ background: white; padding: 10px; border: 1px solid #eee; }}
                .quality {{ margin: 10px 0; }}
                .quality-bar {{ background: #eee; height: 20px; border-radius: 10px; overflow: hidden; }}
                .quality-fill {{ height: 100%; background: #4CAF50; transition: width 0.3s; }}
            </style>
        </head>
        <body>
            <h1>Dialpad Data Analysis Report</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        """
        
        for endpoint_name, analysis in self.analysis_results.items():
            html += f"""
            <div class="endpoint">
                <h2>{endpoint_name.upper()}</h2>
                <p><strong>Data Type:</strong> {analysis['data_type']}</p>
                
                <h3>Statistics</h3>
                <div class="stats">
            """
            
            for key, value in analysis['statistics'].items():
                if isinstance(value, (int, float)):
                    html += f'<div class="stat-card"><strong>{key}:</strong> {value}</div>'
                    
            html += """
                </div>
                
                <h3>Data Quality</h3>
                <div class="quality">
            """
            
            for metric, value in analysis['data_quality'].items():
                if isinstance(value, float):
                    percentage = value * 100
                    html += f"""
                    <p><strong>{metric}:</strong> {percentage:.1f}%
                    <div class="quality-bar">
                        <div class="quality-fill" style="width: {percentage}%"></div>
                    </div></p>
                    """
                    
            html += """
                </div>
                
                <h3>Migration Notes</h3>
                <ul>
            """
            
            for note in analysis['migration_notes']:
                html += f'<li>{note}</li>'
                
            html += """
                </ul>
            </div>
            """
            
        html += """
        </body>
        </html>
        """
        
        return html
        
    def display_console_summary(self):
        """Display a summary of analysis results in the console."""
        console.print(Panel.fit("Dialpad Data Analysis Summary", style="bold blue"))
        
        for endpoint_name, analysis in self.analysis_results.items():
            table = Table(title=f"{endpoint_name.upper()} Analysis")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", style="green")
            
            # Add key statistics
            stats = analysis['statistics']
            table.add_row("Total Items", str(stats.get('total_items', 0)))
            table.add_row("Null Values", str(stats.get('null_values', 0)))
            table.add_row("Data Types", str(len(stats.get('data_types', {}))))
            
            # Add quality metrics
            quality = analysis['data_quality']
            table.add_row("Completeness", f"{quality.get('completeness', 0):.1%}")
            table.add_row("Consistency", f"{quality.get('consistency', 0):.1%}")
            
            console.print(table)
            console.print()  # Empty line for spacing
