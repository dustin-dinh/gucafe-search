from __future__ import annotations

import argparse
import getpass
import os
import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import hash_password  # noqa: E402


def database_url() -> str:
    value = os.getenv("DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("DATABASE_URL is not set.")
    return value.replace("postgresql+psycopg://", "postgresql://", 1)


def read_password() -> str:
    password = getpass.getpass("Password: ")
    confirmation = getpass.getpass("Confirm password: ")
    if password != confirmation:
        raise RuntimeError("Passwords do not match.")
    if len(password) < 12:
        raise RuntimeError("Password must contain at least 12 characters.")
    return password


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or update a GuCafe admin.")
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--update-password", action="store_true")
    args = parser.parse_args()
    try:
        password_hash = hash_password(read_password())
        with psycopg.connect(database_url()) as connection:
            existing = connection.execute(
                "SELECT user_id FROM users WHERE lower(email)=lower(%s)",
                (args.email,),
            ).fetchone()
            if existing and not args.update_password:
                raise RuntimeError(
                    "Email already exists; use --update-password to update it."
                )
            if existing:
                connection.execute(
                    """
                    UPDATE users
                    SET full_name=%s, password_hash=%s, role='admin', is_active=true
                    WHERE user_id=%s
                    """,
                    (args.name, password_hash, existing[0]),
                )
                action = "updated"
            else:
                connection.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash, role)
                    VALUES (%s, lower(%s), %s, 'admin')
                    """,
                    (args.name, args.email, password_hash),
                )
                action = "created"
        print(f"PASS admin {action}: {args.email.casefold()}")
        return 0
    except (RuntimeError, psycopg.Error) as error:
        print(f"ERROR: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
