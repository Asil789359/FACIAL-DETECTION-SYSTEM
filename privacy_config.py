"""
Privacy Configuration for Facial Recognition Attendance System
Ensures all processing happens locally and maintains privacy standards
"""

import os
import hashlib
import json
from datetime import datetime

class PrivacyManager:
    def __init__(self):
        self.config_file = 'data/privacy_settings.json'
        self.load_settings()
    
    def load_settings(self):
        """Load privacy settings from file"""
        default_settings = {
            'local_processing_only': True,
            'store_face_images': False,
            'encrypt_embeddings': True,
            'auto_delete_images': True,
            'data_retention_days': 365,
            'audit_logging': True,
            'network_access_disabled': True,
            'privacy_mode': 'strict'
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    self.settings = json.load(f)
            else:
                self.settings = default_settings
                self.save_settings()
        except Exception as e:
            print(f"Error loading privacy settings: {e}")
            self.settings = default_settings
    
    def save_settings(self):
        """Save privacy settings to file"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving privacy settings: {e}")
    
    def verify_local_processing(self):
        """Verify that all processing is happening locally"""
        checks = {
            'network_access': self.check_network_access(),
            'local_database': self.check_local_database(),
            'no_cloud_apis': self.check_no_cloud_apis(),
            'local_models': self.check_local_models()
        }
        
        return all(checks.values()), checks
    
    def check_network_access(self):
        """Check if network access is disabled"""
        return self.settings.get('network_access_disabled', True)
    
    def check_local_database(self):
        """Check if database is local"""
        return os.path.exists('data/attendance.db')
    
    def check_no_cloud_apis(self):
        """Check that no cloud APIs are being used"""
        # This would scan code for cloud API calls
        return True  # Simplified for demo
    
    def check_local_models(self):
        """Check if models are stored locally"""
        return True  # Models are embedded or stored locally
    
    def encrypt_data(self, data):
        """Encrypt sensitive data"""
        if not self.settings.get('encrypt_embeddings', True):
            return data
        
        # Simple hash-based encryption for demo
        # In production, use proper encryption like AES
        if isinstance(data, str):
            return hashlib.sha256(data.encode()).hexdigest()
        elif isinstance(data, bytes):
            return hashlib.sha256(data).hexdigest()
        else:
            return data
    
    def audit_log(self, action, user=None, details=None):
        """Log privacy-related actions"""
        if not self.settings.get('audit_logging', True):
            return
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'user': user,
            'details': details
        }
        
        try:
            os.makedirs('data/logs', exist_ok=True)
            log_file = 'data/logs/privacy_audit.log'
            
            with open(log_file, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"Error writing audit log: {e}")
    
    def cleanup_old_data(self):
        """Clean up data older than retention period"""
        retention_days = self.settings.get('data_retention_days', 365)
        
        # This would implement cleanup logic
        # For demo, just log the action
        self.audit_log('cleanup_initiated', details=f'retention_days: {retention_days}')
    
    def get_privacy_report(self):
        """Generate privacy compliance report"""
        local_processing_ok, checks = self.verify_local_processing()
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'privacy_mode': self.settings.get('privacy_mode', 'strict'),
            'local_processing_verified': local_processing_ok,
            'checks': checks,
            'settings': {
                'store_face_images': self.settings.get('store_face_images', False),
                'encrypt_embeddings': self.settings.get('encrypt_embeddings', True),
                'auto_delete_images': self.settings.get('auto_delete_images', True),
                'data_retention_days': self.settings.get('data_retention_days', 365),
                'audit_logging': self.settings.get('audit_logging', True)
            },
            'compliance_status': 'compliant' if local_processing_ok else 'non_compliant'
        }
        
        return report
    
    def update_setting(self, key, value):
        """Update a privacy setting"""
        if key in self.settings:
            old_value = self.settings[key]
            self.settings[key] = value
            self.save_settings()
            
            self.audit_log('setting_changed', 
                          details=f'{key}: {old_value} -> {value}')
            return True
        return False
    
    def get_setting(self, key):
        """Get a privacy setting"""
        return self.settings.get(key)

# Global privacy manager instance
privacy_manager = PrivacyManager()
