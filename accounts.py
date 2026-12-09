"""Contas importadas e ativação por convite de uso único."""
import hashlib
import hmac
import getpass
import os
import secrets
import sqlite3
import smtplib
import time
from email.message import EmailMessage
from pathlib import Path

DATABASE = Path(__file__).with_name("holocron.db")
ADMIN_EMAIL = "tomas@djuricadvocacia.com"


def connect():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS accounts (
            login TEXT PRIMARY KEY, nickname TEXT, original_id TEXT,
            is_admin INTEGER NOT NULL DEFAULT 0,
            active INTEGER NOT NULL DEFAULT 0,
            password_hash TEXT
        );
        CREATE TABLE IF NOT EXISTS invitations (
            token_hash TEXT PRIMARY KEY, login TEXT NOT NULL REFERENCES accounts(login),
            expires_at INTEGER NOT NULL, used_at INTEGER
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY, login TEXT NOT NULL REFERENCES accounts(login),
            expires_at INTEGER NOT NULL
        );
    """)
    return connection


def import_accounts(rows):
    """Repetir a importação conserva senhas e ativações já existentes."""
    with connect() as db:
        for row in rows:
            login = row.get("Login", "").strip().lower()
            if not login:
                continue
            db.execute("""INSERT INTO accounts(login,nickname,original_id,is_admin)
                VALUES(?,?,?,?) ON CONFLICT(login) DO UPDATE SET
                nickname=excluded.nickname,original_id=excluded.original_id""",
                (login, row.get("Apelido"), row.get("Código"), int(login == ADMIN_EMAIL)))
        return db.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def invite(login, requester=None):
    login = login.strip().lower()
    with connect() as db:
        account = db.execute("SELECT * FROM accounts WHERE login=?", (login,)).fetchone()
        if account is None or account["active"]:
            raise ValueError("Conta inexistente ou já ativada")
        if requester is None:
            if login != ADMIN_EMAIL or db.execute("SELECT 1 FROM accounts WHERE active=1 LIMIT 1").fetchone():
                raise PermissionError("Primeiro convite restrito ao administrador inicial")
        elif requester != ADMIN_EMAIL or not db.execute(
            "SELECT 1 FROM accounts WHERE login=? AND active=1 AND is_admin=1", (requester,)
        ).fetchone():
            raise PermissionError("Apenas o administrador ativado pode convidar")
        token = secrets.token_urlsafe(32)
        db.execute("DELETE FROM invitations WHERE login=? AND used_at IS NULL", (login,))
        db.execute("INSERT INTO invitations VALUES(?,?,?,NULL)", (digest(token), login, int(time.time()) + 3600))
    return token


def activate(token, password):
    if len(password) < 15:
        raise ValueError("A senha precisa ter pelo menos 15 caracteres")
    with connect() as db:
        invitation = db.execute("SELECT * FROM invitations WHERE token_hash=?", (digest(token),)).fetchone()
        if invitation is None or invitation["used_at"] is not None or invitation["expires_at"] < time.time():
            raise ValueError("Convite inválido ou expirado")
        salt = os.urandom(16)
        hashed = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
        stored = f"{salt.hex()}:{hashed.hex()}"
        db.execute("UPDATE accounts SET active=1,password_hash=? WHERE login=?", (stored, invitation["login"]))
        db.execute("UPDATE invitations SET used_at=? WHERE token_hash=?", (int(time.time()), digest(token)))
        return invitation["login"]


def authenticate(login, password):
    with connect() as db:
        account = db.execute("SELECT * FROM accounts WHERE login=? AND active=1", (login.lower(),)).fetchone()
        if account is None:
            return None
        salt_hex, hash_hex = account["password_hash"].split(":")
        result = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
        if not hmac.compare_digest(result, bytes.fromhex(hash_hex)):
            return None
        token = secrets.token_urlsafe(32)
        db.execute("INSERT INTO sessions VALUES(?,?,?)", (digest(token), account["login"], int(time.time()) + 28800))
        db.commit()
        return token


def session(token):
    if not token:
        return None
    with connect() as db:
        return db.execute("""SELECT a.* FROM sessions s JOIN accounts a ON a.login=s.login
            WHERE s.token_hash=? AND s.expires_at>? AND a.active=1""", (digest(token), time.time())).fetchone()


def logout(token):
    if token:
        with connect() as db:
            db.execute("DELETE FROM sessions WHERE token_hash=?", (digest(token),))


def send_invitation(login, requester=None):
    host = os.environ.get("HOLOCRON_SMTP_HOST", "smtp.hostinger.com")
    sender = os.environ.get("HOLOCRON_SMTP_FROM", ADMIN_EMAIL)
    username = os.environ.get("HOLOCRON_SMTP_USER", sender)
    password = os.environ.get("HOLOCRON_SMTP_PASSWORD")
    if password is None:
        password = getpass.getpass(f"Senha do e-mail {username}: ")
    port = int(os.environ.get("HOLOCRON_SMTP_PORT", "465"))
    token = invite(login, requester)
    message = EmailMessage()
    message["From"] = sender
    message["To"] = login
    message["Subject"] = "Ative sua conta no Holocron"
    message.set_content(
        "Abra este link no computador que executa o Holocron para criar sua senha:\n"
        f"http://127.0.0.1:8765/?ativar={token}\n"
        "O convite expira em uma hora e pode ser usado uma única vez."
    )
    connection = smtplib.SMTP_SSL(host, port, timeout=15) if port == 465 else smtplib.SMTP(host, port, timeout=15)
    with connection as smtp:
        if port != 465:
            smtp.starttls()
        smtp.login(username, password)
        smtp.send_message(message)


if __name__ == "__main__":
    import sys
    from app import read_table

    if sys.argv[1:] == ["importar-usuarios"]:
        print(f"{import_accounts(read_table('usuarios'))} contas importadas como pendentes")
    elif sys.argv[1:] == ["convidar-admin"]:
        send_invitation(ADMIN_EMAIL)
        print(f"Convite enviado para {ADMIN_EMAIL}")
    else:
        print("Uso: python accounts.py importar-usuarios | convidar-admin")
