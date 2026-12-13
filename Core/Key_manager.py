
import secrets

from cryptography.fernet import Fernet


def generate_secret_key(length=64):

    return secrets.token_urlsafe(length)


def generate_encryption_key():

    return Fernet.generate_key().decode("utf-8")


def generate_credentials():

    return {
        "SECRET_KEY": generate_secret_key(),
        "ENCRYPTION_KEY": generate_encryption_key()
    }


def main():

    credentials = generate_credentials()

    print("\nCOREENGINE SECURITY CREDENTIALS")
    print("--------------------------------")

    for name, value in credentials.items():

        print(f"\n{name}=")
        print(value)

    print("\nStore these privately in your .env file.")
    print("Never upload actual credentials to GitHub.")


if __name__ == "__main__":
    main()
