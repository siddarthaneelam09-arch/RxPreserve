
import os
from cryptography.fernet import Fernet, InvalidToken

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEY_FILE = os.path.join(BASE_DIR, "secret.key")


def load_or_create_key():
    """Load an existing encryption key or create one."""

    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as key_file:
            return key_file.read()

    key = Fernet.generate_key()

    with open(KEY_FILE, "wb") as key_file:
        key_file.write(key)

    return key


def encrypt_file(file_data):
    """Encrypt file bytes and return encrypted bytes."""

    key = load_or_create_key()
    cipher = Fernet(key)

    encrypted_data = cipher.encrypt(file_data)

    return encrypted_data


def decrypt_file(encrypted_data):
    """Decrypt encrypted file bytes."""

    key = load_or_create_key()
    cipher = Fernet(key)

    try:
        return cipher.decrypt(encrypted_data)
    except InvalidToken:
        raise ValueError("Decryption failed: invalid key or corrupted file.")


def save_encrypted_file(file_data, filename):
    """Encrypt and save an uploaded file."""

    folder = os.path.join(BASE_DIR, "encrypted_files")
    os.makedirs(folder, exist_ok=True)

    safe_filename = os.path.basename(filename)
    encrypted_filename = safe_filename + ".encrypted"

    file_path = os.path.join(folder, encrypted_filename)

    encrypted_data = encrypt_file(file_data)

    with open(file_path, "wb") as output_file:
        output_file.write(encrypted_data)

    return file_path


def read_encrypted_file(file_path):
    """Read and decrypt a saved file."""

    with open(file_path, "rb") as encrypted_file:
        encrypted_data = encrypted_file.read()

    return decrypt_file(encrypted_data)
