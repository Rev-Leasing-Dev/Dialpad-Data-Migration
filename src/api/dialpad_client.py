"""
Dialpad API Client for migration project.

This module provides a comprehensive client for interacting with the Dialpad API,
including authentication, rate limiting, and error handling.
"""

import os
import time
import json
import logging
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from datetime import datetime, timedelta

import requests
import yaml
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class DialpadConfig:
    """Configuration for Dialpad API client."""
    api_key: str
    api_secret: str
    account_id: str
    base_url: str
    version: str
    timeout: int
    max_retries: int
    rate_limit: int
    rate_limit_window: int

class DialpadRateLimiter:
    """Rate limiter for Dialpad API calls."""
    
    def __init__(self, requests_per_minute: int, burst_limit: int):
        self.requests_per_minute = requests_per_minute
        self.burst_limit = burst_limit
        self.requests_made = 0
        self.window_start = time.time()
        self.last_request_time = 0
        
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded."""
        current_time = time.time()
        
        # Reset window if needed
        if current_time - self.window_start >= 60:
            self.requests_made = 0
            self.window_start = current_time
            
        # Check if we're at the limit
        if self.requests_made >= self.requests_per_minute:
            sleep_time = 60 - (current_time - self.window_start)
            if sleep_time > 0:
                logging.info(f"Rate limit reached. Waiting {sleep_time:.2f} seconds.")
                time.sleep(sleep_time)
                self.requests_made = 0
                self.window_start = time.time()
                
        # Enforce minimum delay between requests
        if current_time - self.last_request_time < (60 / self.requests_per_minute):
            time.sleep((60 / self.requests_per_minute) - (current_time - self.last_request_time))
            
        self.last_request_time = time.time()
        self.requests_made += 1

class DialpadClient:
    """Main client for interacting with Dialpad API."""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """Initialize the Dialpad client.
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.session = requests.Session()
        self.rate_limiter = DialpadRateLimiter(
            self.config.rate_limit,
            self.config.burst_limit
        )
        self._setup_session()
        
    def _load_config(self, config_path: str) -> DialpadConfig:
        """Load configuration from file and environment variables."""
        with open(config_path, 'r') as f:
            config_data = yaml.safe_load(f)
            
        return DialpadConfig(
            api_key=os.getenv('DIALPAD_API_KEY', config_data['auth']['api_key']),
            api_secret=os.getenv('DIALPAD_API_SECRET', config_data['auth']['api_secret']),
            account_id=os.getenv('DIALPAD_ACCOUNT_ID', config_data['auth']['account_id']),
            base_url=config_data['api']['base_url'],
            version=config_data['api']['version'],
            timeout=config_data['api']['timeout'],
            max_retries=config_data['api']['max_retries'],
            rate_limit=config_data['rate_limiting']['requests_per_minute'],
            rate_limit_window=config_data['rate_limiting']['retry_after']
        )
        
    def _setup_session(self):
        """Setup the requests session with authentication."""
        self.session.headers.update({
            'Authorization': f'Bearer {self.config.api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'Dialpad-Migration-Client/1.0.0'
        })
        
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make a rate-limited request to the Dialpad API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            **kwargs: Additional arguments for requests
            
        Returns:
            API response as dictionary
            
        Raises:
            requests.RequestException: If the request fails
        """
        self.rate_limiter.wait_if_needed()
        
        url = f"{self.config.base_url}/{self.config.version}{endpoint}"
        
        for attempt in range(self.config.max_retries):
            try:
                response = self.session.request(
                    method,
                    url,
                    timeout=self.config.timeout,
                    **kwargs
                )
                response.raise_for_status()
                
                # Log successful request
                logging.info(f"API {method} {endpoint} - Status: {response.status_code}")
                
                return response.json()
                
            except requests.RequestException as e:
                logging.error(f"API request failed (attempt {attempt + 1}): {e}")
                
                if attempt == self.config.max_retries - 1:
                    raise
                    
                # Wait before retry
                time.sleep(2 ** attempt)
                
    def get_users(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get users from Dialpad.
        
        Args:
            limit: Maximum number of users to return
            offset: Number of users to skip
            
        Returns:
            Users data from API
        """
        params = {'limit': limit, 'offset': offset}
        return self._make_request('GET', '/users', params=params)
        
    def get_calls(self, limit: int = 100, offset: int = 0, 
                  start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
        """Get call history from Dialpad.
        
        Args:
            limit: Maximum number of calls to return
            offset: Number of calls to skip
            start_date: Start date for call history (ISO format)
            end_date: End date for call history (ISO format)
            
        Returns:
            Calls data from API
        """
        params = {'limit': limit, 'offset': offset}
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
            
        return self._make_request('GET', '/calls', params=params)
        
    def get_conferences(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get conference data from Dialpad.
        
        Args:
            limit: Maximum number of conferences to return
            offset: Number of conferences to skip
            
        Returns:
            Conferences data from API
        """
        params = {'limit': limit, 'offset': offset}
        return self._make_request('GET', '/conferences', params=params)
        
    def get_recordings(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get call recordings from Dialpad.
        
        Args:
            limit: Maximum number of recordings to return
            offset: Number of recordings to skip
            
        Returns:
            Recordings data from API
        """
        params = {'limit': limit, 'offset': offset}
        return self._make_request('GET', '/recordings', params=params)
        
    def get_analytics(self, start_date: str, end_date: str, 
                     metrics: Optional[List[str]] = None) -> Dict[str, Any]:
        """Get analytics data from Dialpad.
        
        Args:
            start_date: Start date for analytics (ISO format)
            end_date: End date for analytics (ISO format)
            metrics: List of metrics to retrieve
            
        Returns:
            Analytics data from API
        """
        params = {'start_date': start_date, 'end_date': end_date}
        if metrics:
            params['metrics'] = ','.join(metrics)
            
        return self._make_request('GET', '/analytics', params=params)
        
    def test_connection(self) -> bool:
        """Test the API connection.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try to get a small amount of user data
            response = self.get_users(limit=1)
            logging.info("API connection test successful")
            return True
        except Exception as e:
            logging.error(f"API connection test failed: {e}")
            return False
            
    def get_api_metadata(self) -> Dict[str, Any]:
        """Get metadata about available API endpoints and data structures.
        
        Returns:
            Dictionary containing API metadata
        """
        metadata = {
            'timestamp': datetime.now().isoformat(),
            'endpoints_tested': [],
            'data_structures': {},
            'rate_limits': {
                'requests_per_minute': self.config.rate_limit,
                'window_seconds': self.config.rate_limit_window
            }
        }
        
        # Test each endpoint to understand data structure
        endpoints = [
            ('users', self.get_users, {'limit': 1}),
            ('calls', self.get_calls, {'limit': 1}),
            ('conferences', self.get_conferences, {'limit': 1}),
            ('recordings', self.get_recordings, {'limit': 1})
        ]
        
        for name, method, params in endpoints:
            try:
                response = method(**params)
                metadata['endpoints_tested'].append({
                    'name': name,
                    'status': 'success',
                    'response_keys': list(response.keys()) if isinstance(response, dict) else [],
                    'sample_data': response
                })
                
                # Analyze data structure
                metadata['data_structures'][name] = self._analyze_data_structure(response)
                
            except Exception as e:
                metadata['endpoints_tested'].append({
                    'name': name,
                    'status': 'failed',
                    'error': str(e)
                })
                
        return metadata
        
    def _analyze_data_structure(self, data: Any) -> Dict[str, Any]:
        """Analyze the structure of API response data.
        
        Args:
            data: API response data
            
        Returns:
            Analysis of data structure
        """
        if isinstance(data, dict):
            return {
                'type': 'object',
                'keys': list(data.keys()),
                'nested_structures': {
                    k: self._analyze_data_structure(v) 
                    for k, v in data.items() 
                    if isinstance(v, (dict, list))
                }
            }
        elif isinstance(data, list):
            return {
                'type': 'array',
                'length': len(data),
                'sample_item': self._analyze_data_structure(data[0]) if data else None
            }
        else:
            return {
                'type': type(data).__name__,
                'value': str(data)[:100]  # Truncate long values
            }
