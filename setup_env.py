import secrets
from getpass import getpass
from pathlib import Path
from pwdlib import PasswordHash

env_file = Path(".env")

if env_file.exists():
    print(".env already exists. Nothing changed.")
else:
    password = getpass("Choose an admin password (minimum 12 characters): ")

    if len(password) < 12:
        print("Password is too short. Run the script again.")
    else:
        secret_key = secrets.token_urlsafe(32)
        password_hash = PasswordHash.recommended().hash(password)

        env_file.write_text(
            f"SECRET_KEY={secret_key}\n"
            f"ADMIN_USERNAME=admin\n"
            f"ADMIN_PASSWORD_HASH={password_hash}\n"
            f"SESSION_COOKIE_SECURE=false\n"
        )

        print(".env created successfully!")