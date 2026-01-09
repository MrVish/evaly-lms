"""
Data encryption utilities for protecting sensitive information.
"""
import base64
import hashlib
import secrets
from typing import Optional, Union
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class EncryptionManager:
    """Manages encryption and decryption of sensitive data."""
    
    def __init__(self):
        self.master_key = self._derive_master_key()
        self.fernet = Fernet(self.master_key)
    
    def _derive_master_key(self) -> bytes:
        """Derive master encryption key from settings."""
        # Use the secret key from settings as the password
        password = settings.SECRET_KEY.encode()
        
        # Use a fixed salt for consistency (in production, consider using a configurable salt)
        salt = b"lms_encryption_salt_2024"
        
        # Derive key using PBKDF2
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key
    
    def encrypt_string(self, plaintext: str) -> str:
        """Encrypt a string and return base64 encoded result."""
        if not plaintext:
            return ""
        
        try:
            encrypted_bytes = self.fernet.encrypt(plaintext.encode('utf-8'))
            return base64.urlsafe_b64encode(encrypted_bytes).decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_string(self, encrypted_data: str) -> str:
        """Decrypt a base64 encoded encrypted string."""
        if not encrypted_data:
            return ""
        
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
            decrypted_bytes = self.fernet.decrypt(encrypted_bytes)
            return decrypted_bytes.decode('utf-8')
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_dict(self, data: dict) -> str:
        """Encrypt a dictionary as JSON string."""
        import json
        json_string = json.dumps(data, sort_keys=True)
        return self.encrypt_string(json_string)
    
    def decrypt_dict(self, encrypted_data: str) -> dict:
        """Decrypt and parse JSON dictionary."""
        import json
        json_string = self.decrypt_string(encrypted_data)
        return json.loads(json_string) if json_string else {}
    
    def hash_sensitive_data(self, data: str, salt: Optional[str] = None) -> str:
        """Create a one-way hash of sensitive data for comparison purposes."""
        if salt is None:
            salt = secrets.token_hex(16)
        
        # Combine data with salt
        salted_data = f"{data}{salt}"
        
        # Create hash
        hash_obj = hashlib.sha256(salted_data.encode('utf-8'))
        hash_hex = hash_obj.hexdigest()
        
        # Return salt$hash format
        return f"{salt}${hash_hex}"
    
    def verify_hash(self, data: str, hashed_data: str) -> bool:
        """Verify data against its hash."""
        try:
            salt, stored_hash = hashed_data.split('$', 1)
            computed_hash = self.hash_sensitive_data(data, salt)
            return computed_hash == hashed_data
        except (ValueError, AttributeError):
            return False


class PII_Protector:
    """Protects Personally Identifiable Information (PII)."""
    
    def __init__(self, encryption_manager: EncryptionManager):
        self.encryption_manager = encryption_manager
    
    def mask_email(self, email: str) -> str:
        """Mask email address for display purposes."""
        if not email or '@' not in email:
            return email
        
        local, domain = email.split('@', 1)
        
        if len(local) <= 2:
            masked_local = '*' * len(local)
        else:
            masked_local = local[0] + '*' * (len(local) - 2) + local[-1]
        
        return f"{masked_local}@{domain}"
    
    def mask_name(self, name: str) -> str:
        """Mask name for display purposes."""
        if not name:
            return name
        
        parts = name.split()
        if len(parts) == 1:
            # Single name
            if len(parts[0]) <= 2:
                return '*' * len(parts[0])
            return parts[0][0] + '*' * (len(parts[0]) - 1)
        
        # Multiple parts - show first name initial and last name
        masked_parts = []
        for i, part in enumerate(parts):
            if i == 0:  # First name
                masked_parts.append(part[0] + '.' if part else '')
            elif i == len(parts) - 1:  # Last name
                masked_parts.append(part)
            else:  # Middle names
                masked_parts.append(part[0] + '.' if part else '')
        
        return ' '.join(masked_parts)
    
    def encrypt_pii_fields(self, data: dict, pii_fields: list) -> dict:
        """Encrypt specified PII fields in a dictionary."""
        encrypted_data = data.copy()
        
        for field in pii_fields:
            if field in encrypted_data and encrypted_data[field]:
                encrypted_data[field] = self.encryption_manager.encrypt_string(
                    str(encrypted_data[field])
                )
        
        return encrypted_data
    
    def decrypt_pii_fields(self, data: dict, pii_fields: list) -> dict:
        """Decrypt specified PII fields in a dictionary."""
        decrypted_data = data.copy()
        
        for field in pii_fields:
            if field in decrypted_data and decrypted_data[field]:
                try:
                    decrypted_data[field] = self.encryption_manager.decrypt_string(
                        decrypted_data[field]
                    )
                except Exception as e:
                    logger.error(f"Failed to decrypt field {field}: {e}")
                    # Keep original value if decryption fails
        
        return decrypted_data


class SecureTokenGenerator:
    """Generates secure tokens for various purposes."""
    
    @staticmethod
    def generate_session_id() -> str:
        """Generate a secure session ID."""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate a secure API key."""
        return secrets.token_urlsafe(48)
    
    @staticmethod
    def generate_reset_token() -> str:
        """Generate a password reset token."""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def generate_invitation_token() -> str:
        """Generate an invitation token."""
        return secrets.token_urlsafe(24)
    
    @staticmethod
    def generate_csrf_token() -> str:
        """Generate a CSRF protection token."""
        return secrets.token_urlsafe(32)


# Global instances
encryption_manager = EncryptionManager()
pii_protector = PII_Protector(encryption_manager)
token_generator = SecureTokenGenerator()


def encrypt_sensitive_field(value: Union[str, None]) -> Union[str, None]:
    """Utility function to encrypt a sensitive field."""
    if value is None:
        return None
    return encryption_manager.encrypt_string(str(value))


def decrypt_sensitive_field(encrypted_value: Union[str, None]) -> Union[str, None]:
    """Utility function to decrypt a sensitive field."""
    if encrypted_value is None:
        return None
    return encryption_manager.decrypt_string(encrypted_value)


def hash_for_comparison(value: str) -> str:
    """Utility function to hash data for comparison purposes."""
    return encryption_manager.hash_sensitive_data(value)


def verify_comparison_hash(value: str, hashed_value: str) -> bool:
    """Utility function to verify data against its hash."""
    return encryption_manager.verify_hash(value, hashed_value)