#!/usr/bin/env python3
"""
Topstep API Client
Pure API client without CLI dependencies
"""

import os
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import requests


# Configuration
API_BASE_URL = "https://api.topstepx.com"
CONFIG_DIR = Path.home() / ".topstep-cli"
TOKEN_FILE = CONFIG_DIR / "token.json"
CONFIG_FILE = CONFIG_DIR / "config.json"


@dataclass
class TokenInfo:
    """Token information storage"""
    token: str
    expires_at: Optional[datetime] = None
    username: Optional[str] = None
    
    def is_expired(self) -> bool:
        if not self.expires_at:
            return False
        return datetime.now() >= self.expires_at
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "token": self.token,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "username": self.username
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TokenInfo":
        expires_at = None
        if data.get("expires_at"):
            expires_at = datetime.fromisoformat(data["expires_at"])
        return cls(
            token=data["token"],
            expires_at=expires_at,
            username=data.get("username")
        )


class TopstepAPI:
    """Topstep API client"""
    
    def __init__(self):
        self.base_url = API_BASE_URL
        self.session = requests.Session()
        self.token_info: Optional[TokenInfo] = None
        self.load_token()
    
    def load_token(self) -> None:
        """Load stored authentication token"""
        if TOKEN_FILE.exists():
            try:
                with open(str(TOKEN_FILE), 'r') as f:
                    data = json.load(f)
                    self.token_info = TokenInfo.from_dict(data)
                    if not self.token_info.is_expired():
                        self.session.headers.update({
                            'Authorization': f'Bearer {self.token_info.token}'
                        })
                    else:
                        print("⚠️  Stored token has expired")
                        self.token_info = None
            except (json.JSONDecodeError, KeyError) as e:
                print(f"⚠️  Error loading token: {e}")
                self.token_info = None
    
    def save_token(self, token_info: TokenInfo) -> None:
        """Save authentication token to file"""
        CONFIG_DIR.mkdir(exist_ok=True)
        with open(str(TOKEN_FILE), 'w') as f:
            json.dump(token_info.to_dict(), f, indent=2)
        self.token_info = token_info
        self.session.headers.update({
            'Authorization': f'Bearer {token_info.token}'
        })
    
    def clear_token(self) -> None:
        """Clear stored authentication token"""
        if TOKEN_FILE.exists():
            TOKEN_FILE.unlink()
        self.token_info = None
        if 'Authorization' in self.session.headers:
            del self.session.headers['Authorization']
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated with valid token"""
        return (self.token_info is not None 
                and not self.token_info.is_expired() 
                and 'Authorization' in self.session.headers)
    
    def make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make a request to the API (may require authentication)"""
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        return response
    
    def make_authenticated_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make an authenticated request to the API"""
        if not self.is_authenticated():
            raise ValueError("Not authenticated. Please log in first.")
        
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        return response
    
    def login_with_password(self, username: str, password: str, device_id: str, 
                          app_id: str, verify_key: str) -> bool:
        """Login using username and password"""
        payload = {
            "userName": username,
            "password": password,
            "deviceId": device_id,
            "appId": app_id,
            "verifyKey": verify_key
        }
        
        try:
            url = f"{self.base_url}/api/Auth/loginApp"
            response = self.session.request('POST', url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            if data.get('success') and data.get('token'):
                # Assume token expires in 24 hours if not specified
                expires_at = datetime.now() + timedelta(hours=24)
                token_info = TokenInfo(
                    token=data['token'],
                    expires_at=expires_at,
                    username=username
                )
                self.save_token(token_info)
                return True
            else:
                print(f"❌ Login failed: {data.get('errorMessage', 'Unknown error')}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Request failed: {e}")
            return False
    
    def login_with_api_key(self, username: str, api_key: str) -> bool:
        """Login using API key"""
        payload = {
            "userName": username,
            "apiKey": api_key
        }
        
        try:
            url = f"{self.base_url}/api/Auth/loginKey"
            response = self.session.request('POST', url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            if data.get('success') and data.get('token'):
                # Assume token expires in 24 hours if not specified
                expires_at = datetime.now() + timedelta(hours=24)
                token_info = TokenInfo(
                    token=data['token'],
                    expires_at=expires_at,
                    username=username
                )
                self.save_token(token_info)
                return True
            else:
                print(f"❌ Login failed: {data.get('errorMessage', 'Unknown error')}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Request failed: {e}")
            return False
    
    def validate_session(self) -> bool:
        """Validate current session and refresh token if needed"""
        try:
            response = self.make_authenticated_request('POST', '/api/Auth/validate')
            response.raise_for_status()
            
            data = response.json()
            if data.get('success'):
                if data.get('newToken'):
                    # Update token if refreshed
                    expires_at = datetime.now() + timedelta(hours=24)
                    token_info = TokenInfo(
                        token=data['newToken'],
                        expires_at=expires_at,
                        username=self.token_info.username if self.token_info else None
                    )
                    self.save_token(token_info)
                return True
            else:
                print(f"❌ Session validation failed: {data.get('errorMessage', 'Unknown error')}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Request failed: {e}")
            return False
    
    def logout(self) -> bool:
        """Logout current session"""
        try:
            response = self.make_authenticated_request('POST', '/api/Auth/logout')
            response.raise_for_status()
            
            data = response.json()
            if data.get('success'):
                self.clear_token()
                return True
            else:
                print(f"❌ Logout failed: {data.get('errorMessage', 'Unknown error')}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Request failed: {e}")
            return False
    
    def ping(self) -> bool:
        """Check API status"""
        try:
            response = requests.get(f"{API_BASE_URL}/api/Status/ping")
            if response.status_code == 200:
                return True
            return False
        except requests.RequestException:
            return False
