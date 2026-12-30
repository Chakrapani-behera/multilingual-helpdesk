from cryptography.fernet import Fernet

from app.config import SETTINGS_ENCRYPTION_KEY


fernet = Fernet(SETTINGS_ENCRYPTION_KEY.encode())


def encrypt_api_key(api_key: str) -> str:
    encrypted = fernet.encrypt(api_key.encode())
    return encrypted.decode()


def decrypt_api_key(encrypted_key: str) -> str:
    decrypted = fernet.decrypt(encrypted_key.encode())
    return decrypted.decode()