"""
Tests for Dialpad API client functionality.
"""

import pytest
from unittest.mock import Mock, patch
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from api.dialpad_client import DialpadClient, DialpadConfig

class TestDialpadConfig:
    """Test DialpadConfig dataclass."""
    
    def test_config_creation(self):
        """Test creating a DialpadConfig instance."""
        config = DialpadConfig(
            api_key="test_key",
            api_secret="test_secret",
            account_id="test_account",
            base_url="https://test.api.com",
            version="v1",
            timeout=30,
            max_retries=3,
            rate_limit=100,
            rate_limit_window=60
        )
        
        assert config.api_key == "test_key"
        assert config.api_secret == "test_secret"
        assert config.account_id == "test_account"
        assert config.base_url == "https://test.api.com"
        assert config.version == "v1"
        assert config.timeout == 30
        assert config.max_retries == 3
        assert config.rate_limit == 100
        assert config.rate_limit_window == 60

class TestDialpadClient:
    """Test DialpadClient functionality."""
    
    @patch('api.dialpad_client.yaml.safe_load')
    @patch('api.dialpad_client.os.getenv')
    def test_client_initialization(self, mock_getenv, mock_yaml_load):
        """Test client initialization with mocked dependencies."""
        # Mock YAML config
        mock_yaml_load.return_value = {
            'api': {
                'base_url': 'https://api.dialpad.com',
                'version': 'v1',
                'timeout': 30,
                'max_retries': 3
            },
            'auth': {
                'api_key': '${DIALPAD_API_KEY}',
                'api_secret': '${DIALPAD_API_SECRET}',
                'account_id': '${DIALPAD_ACCOUNT_ID}'
            },
            'rate_limiting': {
                'requests_per_minute': 100,
                'retry_after': 60
            }
        }
        
        # Mock environment variables
        mock_getenv.side_effect = lambda key, default=None: {
            'DIALPAD_API_KEY': 'test_key',
            'DIALPAD_API_SECRET': 'test_secret',
            'DIALPAD_ACCOUNT_ID': 'test_account'
        }.get(key, default)
        
        # This should not raise an exception
        try:
            client = DialpadClient("config/config.yaml")
            assert client is not None
        except Exception as e:
            pytest.fail(f"Client initialization failed: {e}")

    def test_rate_limiter(self):
        """Test rate limiter functionality."""
        from api.dialpad_client import DialpadRateLimiter
        
        limiter = DialpadRateLimiter(requests_per_minute=60, burst_limit=10)
        
        # Test initial state
        assert limiter.requests_made == 0
        
        # Test waiting (should not block on first call)
        import time
        start_time = time.time()
        limiter.wait_if_needed()
        end_time = time.time()
        
        # Should not have waited significantly
        assert end_time - start_time < 0.1
        
        # Verify request was counted
        assert limiter.requests_made == 1

if __name__ == "__main__":
    pytest.main([__file__])
