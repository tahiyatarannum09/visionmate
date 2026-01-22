"""
VisionMate Encryption Module
End-to-End Encryption for Privacy-First Camera Streaming

Features:
- ECDH key exchange (Curve25519 equivalent via SECP256R1)
- AES-256-GCM frame encryption
- Session key derivation with HKDF
- Key rotation support
"""

import os
import base64
import hashlib
import secrets
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend


class VisionMateEncryption:
    """End-to-end encryption for VisionMate camera streaming."""
    
    def __init__(self):
        self.private_key = None
        self.public_key = None
        self.shared_secret = None
        self.session_key = None
        self.frame_counter = 0
        self.key_rotation_interval = 1000  # Rotate key every N frames
        
    def generate_keypair(self):
        """Generate ECDH key pair for key exchange."""
        self.private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        self.public_key = self.private_key.public_key()
        return self.get_public_key_bytes()
    
    def get_public_key_bytes(self):
        """Get public key as base64 string for transmission."""
        pub_bytes = self.public_key.public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint
        )
        return base64.b64encode(pub_bytes).decode('utf-8')
    
    def derive_shared_secret(self, peer_public_key_b64):
        """Derive shared secret from peer's public key."""
        peer_pub_bytes = base64.b64decode(peer_public_key_b64)
        peer_public_key = ec.EllipticCurvePublicKey.from_encoded_point(
            ec.SECP256R1(), peer_pub_bytes
        )
        self.shared_secret = self.private_key.exchange(ec.ECDH(), peer_public_key)
        self._derive_session_key()
        return True
    
    def _derive_session_key(self, salt=None):
        """Derive AES session key from shared secret using HKDF."""
        if salt is None:
            salt = b'VisionMate_E2EE_v1'
        
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,  # 256 bits for AES-256
            salt=salt,
            info=b'frame_encryption',
            backend=default_backend()
        )
        self.session_key = hkdf.derive(self.shared_secret)
        self.frame_counter = 0
    
    def encrypt_frame(self, frame_data):
        """
        Encrypt a video frame using AES-256-GCM.
        
        Returns: (encrypted_data_b64, nonce_b64)
        """
        if self.session_key is None:
            raise ValueError("Session key not established. Perform key exchange first.")
        
        # Check for key rotation
        self.frame_counter += 1
        if self.frame_counter >= self.key_rotation_interval:
            self._rotate_key()
        
        # Generate unique nonce (12 bytes for GCM)
        nonce = secrets.token_bytes(12)
        
        # Encrypt with AES-256-GCM
        aesgcm = AESGCM(self.session_key)
        encrypted = aesgcm.encrypt(nonce, frame_data, None)
        
        return (
            base64.b64encode(encrypted).decode('utf-8'),
            base64.b64encode(nonce).decode('utf-8')
        )
    
    def decrypt_frame(self, encrypted_b64, nonce_b64):
        """
        Decrypt a video frame.
        
        Returns: decrypted frame bytes
        """
        if self.session_key is None:
            raise ValueError("Session key not established. Perform key exchange first.")
        
        encrypted = base64.b64decode(encrypted_b64)
        nonce = base64.b64decode(nonce_b64)
        
        aesgcm = AESGCM(self.session_key)
        return aesgcm.decrypt(nonce, encrypted, None)
    
    def _rotate_key(self):
        """Rotate session key for forward secrecy."""
        # Derive new key from current key
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=secrets.token_bytes(16),
            info=b'key_rotation',
            backend=default_backend()
        )
        self.session_key = hkdf.derive(self.session_key)
        self.frame_counter = 0


def generate_pairing_code():
    """Generate a 6-digit pairing code."""
    return str(secrets.randbelow(1000000)).zfill(6)


def generate_session_token():
    """Generate a secure session token."""
    return secrets.token_urlsafe(32)


# Simple test
if __name__ == '__main__':
    print("Testing VisionMate Encryption...")
    
    # Simulate two devices
    device_a = VisionMateEncryption()
    device_b = VisionMateEncryption()
    
    # Generate key pairs
    pub_a = device_a.generate_keypair()
    pub_b = device_b.generate_keypair()
    
    print(f"Device A Public Key: {pub_a[:40]}...")
    print(f"Device B Public Key: {pub_b[:40]}...")
    
    # Exchange keys
    device_a.derive_shared_secret(pub_b)
    device_b.derive_shared_secret(pub_a)
    
    # Test encryption/decryption
    test_data = b"This is a test frame data!" * 100
    encrypted, nonce = device_a.encrypt_frame(test_data)
    decrypted = device_b.decrypt_frame(encrypted, nonce)
    
    assert decrypted == test_data, "Decryption failed!"
    print("[OK] Encryption test passed!")
    print(f"Original size: {len(test_data)} bytes")
    print(f"Encrypted size: {len(base64.b64decode(encrypted))} bytes")
