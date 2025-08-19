#!/usr/bin/env python3
"""
Dialpad API Testing Script

This script tests the Dialpad API connectivity and analyzes the response structures
to understand the data format before proceeding with migration planning.
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from api.dialpad_client import DialpadClient
from migration.analyzer import DialpadDataAnalyzer
from utils.logger import setup_logger, get_logger

def main():
    """Main function to test Dialpad API and analyze responses."""
    
    # Setup logging
    logger = setup_logger(
        name="api_test",
        level="INFO",
        log_file="data/logs/api_test.log",
        console=True
    )
    
    logger.info("Starting Dialpad API testing and analysis")
    
    try:
        # Initialize client
        logger.info("Initializing Dialpad API client...")
        client = DialpadClient()
        
        # Test connection
        logger.info("Testing API connection...")
        if not client.test_connection():
            logger.error("Failed to establish API connection. Please check credentials.")
            return False
            
        logger.info("API connection successful!")
        
        # Initialize analyzer
        analyzer = DialpadDataAnalyzer()
        
        # Test endpoints and analyze responses
        endpoints_to_test = [
            ('users', client.get_users, {'limit': 5}),
            ('calls', client.get_calls, {'limit': 5}),
            ('conferences', client.get_conferences, {'limit': 5}),
            ('recordings', client.get_recordings, {'limit': 5})
        ]
        
        logger.info("Testing API endpoints and analyzing responses...")
        
        for endpoint_name, method, params in endpoints_to_test:
            try:
                logger.info(f"Testing {endpoint_name} endpoint...")
                
                # Make API call
                response = method(**params)
                
                # Analyze response
                analysis = analyzer.analyze_api_response(response, endpoint_name)
                
                logger.info(f"Successfully analyzed {endpoint_name} endpoint")
                
                # Add delay to respect rate limits
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Failed to test {endpoint_name} endpoint: {e}")
                
        # Generate comprehensive analysis report
        logger.info("Generating analysis report...")
        report_path = analyzer.generate_analysis_report()
        logger.info(f"Analysis report generated: {report_path}")
        
        # Display console summary
        analyzer.display_console_summary()
        
        # Save metadata summary
        metadata = client.get_api_metadata()
        metadata_path = Path("data/exports") / f"api_metadata_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)
            
        logger.info(f"API metadata saved to: {metadata_path}")
        
        # Generate migration recommendations
        recommendations = generate_migration_recommendations(analyzer.analysis_results)
        recommendations_path = Path("data/exports") / f"migration_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        with open(recommendations_path, 'w') as f:
            f.write(recommendations)
            
        logger.info(f"Migration recommendations saved to: {recommendations_path}")
        
        logger.info("API testing and analysis completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"API testing failed: {e}", exc_info=True)
        return False

def generate_migration_recommendations(analysis_results: dict) -> str:
    """Generate migration recommendations based on analysis results.
    
    Args:
        analysis_results: Results from data analysis
        
    Returns:
        Markdown formatted recommendations
    """
    recommendations = f"""# Dialpad Migration Recommendations

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

Based on the analysis of Dialpad API responses, here are the key recommendations for planning the migration:

## Endpoint Analysis

"""
    
    for endpoint_name, analysis in analysis_results.items():
        recommendations += f"""
### {endpoint_name.upper()}

**Data Structure:** {analysis['data_type']}
**Total Items:** {analysis['statistics'].get('total_items', 0)}
**Data Quality:** {analysis['data_quality']['completeness']:.1%} completeness, {analysis['data_quality']['consistency']:.1%} consistency

**Key Fields:**
"""
        
        if 'structure' in analysis and 'keys' in analysis['structure']:
            for key in analysis['structure']['keys'][:10]:  # Show first 10 keys
                recommendations += f"- {key}\n"
                
        recommendations += f"""
**Migration Notes:**
"""
        
        for note in analysis['migration_notes']:
            recommendations += f"- {note}\n"
            
        recommendations += "\n---\n"
        
    # Add general recommendations
    recommendations += """
## General Migration Strategy

### Phase 1: Data Validation
- Validate all API responses for consistency
- Identify and resolve data quality issues
- Establish data mapping between source and target systems

### Phase 2: Incremental Migration
- Start with small data sets to validate the process
- Use timestamp fields for incremental updates
- Implement rollback mechanisms

### Phase 3: Full Migration
- Execute full migration with monitoring
- Validate data integrity post-migration
- Document any data transformations or losses

## Risk Assessment

### High Risk
- Data type mismatches between systems
- Missing required fields in target system
- API rate limiting during bulk operations

### Medium Risk
- Data consistency issues
- Relationship mapping complexity
- Performance impact during migration

### Low Risk
- Simple field mappings
- Well-structured data responses
- Clear API documentation

## Next Steps

1. **Review Analysis Report**: Examine the detailed HTML report for specific data structures
2. **Validate Credentials**: Ensure API access is properly configured
3. **Test with Larger Datasets**: Increase limits to understand full data scope
4. **Design Target Schema**: Based on analysis, design the target system schema
5. **Create Migration Scripts**: Develop automated migration processes
6. **Plan Testing Strategy**: Design comprehensive testing for migration validation

## Technical Considerations

- **Rate Limiting**: Implement proper delays between API calls
- **Error Handling**: Robust error handling for API failures
- **Data Backup**: Ensure source data is backed up before migration
- **Monitoring**: Implement comprehensive logging and monitoring
- **Rollback Plan**: Design rollback procedures for failed migrations

---
*This report was generated automatically by the Dialpad Migration Analysis Tool*
"""
    
    return recommendations

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
