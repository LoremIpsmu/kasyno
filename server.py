"""Prosty serwer edukacyjnego kasyna z wirtualnymi tokenami."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DATA = ROOT / "data"
DB_PATH = Path(os.environ.get("KASINO_DB_PATH", str(DATA / "kasyno.db")))
PORT = int(os.environ.get("PORT", "8765"))
HOST = os.environ.get("KASINO_HOST", "127.0.0.1")
PBKDF2_ITERATIONS = 310_000
SESSION_MAX_AGE = 60 * 60 * 24
LOGIN_LIMIT = 5
LOGIN_WINDOW = 15 * 60
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,24}$")
MAX_BODY = 4_096


def connect_db() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                balance INTEGER NOT NULL DEFAULT 100 CHECK (balance >= 0),
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                csrf_token TEXT NOT NULL,
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                bet INTEGER NOT NULL,
                roll INTEGER NOT NULL CHECK (roll BETWEEN 1 AND 6),
                delta INTEGER NOT NULL,
                balance_after INTEGER NOT NULL,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS daily_bonuses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                amount INTEGER NOT NULL CHECK (amount = 20),
                claimed_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS login_attempts (
                attempt_key TEXT PRIMARY KEY,
                failed_count INTEGER NOT NULL,
                window_started_at INTEGER NOT NULL,
                locked_until INTEGER NOT NULL DEFAULT 0
            );
            """
        )


def get_bonus_data(db: sqlite3.Connection, user_id: int) -> dict[str, object]:
    now = int(time.time())
    last_claim = db.execute(
        "SELECT claimed_at FROM daily_bonuses WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    next_claim_at = last_claim["claimed_at"] + 86_400 if last_claim else now
    history = db.execute(
        "SELECT amount, claimed_at FROM daily_bonuses WHERE user_id = ? ORDER BY id DESC LIMIT 10",
        (user_id,),
    ).fetchall()
    return {
        "amount": 20,
        "canClaim": now >= next_claim_at,
        "nextClaimAt": next_claim_at,
        "history": [dict(row) for row in history],
    }


def hash_password(password: str, salt: bytes) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return digest.hex()


class AppHandler(BaseHTTPRequestHandler):
    server_version = "TokenoweKasyno/1.0"

    def handle_one_request(self) -> None:
        self.response_started = False
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except Exception:
            self.close_connection = True
            self.log_error("Nieoczekiwany błąd podczas obsługi żądania.")
            if not self.response_started:
                try:
                    self.send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Wystąpił błąd serwera."})
                except OSError:
                    pass

    def send_response(self, code: int, message: str | None = None) -> None:
        self.response_started = True
        super().send_response(code, message)

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        text = "Nie znaleziono strony." if code == HTTPStatus.NOT_FOUND else "Nie można obsłużyć żądania."
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[{self.log_date_time_string()}] {fmt % args}")

    def end_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.send_header("X-Frame-Options", "DENY")
        super().end_headers()

    def send_json(self, status: int, value: dict[str, object], extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for name, val in extra_headers.items():
                self.send_header(name, val)
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict[str, object] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length < 1 or length > MAX_BODY:
            return None
        if "application/json" not in self.headers.get("Content-Type", "").lower():
            return None
        try:
            value = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None
        return value if isinstance(value, dict) else None

    def cookie_token(self) -> str | None:
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
        except Exception:
            return None
        morsel = cookie.get("kasyno_session")
        return morsel.value if morsel else None

    def current_session(self) -> sqlite3.Row | None:
        token = self.cookie_token()
        if not token:
            return None
        token_hash = hashlib.sha256(token.encode("ascii", errors="ignore")).hexdigest()
        now = int(time.time())
        with connect_db() as db:
            db.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
            return db.execute(
                "SELECT sessions.csrf_token, users.id, users.username, users.balance "
                "FROM sessions JOIN users ON users.id = sessions.user_id "
                "WHERE sessions.token_hash = ? AND sessions.expires_at >= ?",
                (token_hash, now),
            ).fetchone()

    def require_csrf(self, session: sqlite3.Row) -> bool:
        supplied = self.headers.get("X-CSRF-Token", "")
        return bool(supplied) and hmac.compare_digest(supplied, session["csrf_token"])

    def create_session(self, user_id: int) -> tuple[str, str]:
        token = secrets.token_urlsafe(32)
        csrf = secrets.token_urlsafe(24)
        token_hash = hashlib.sha256(token.encode("ascii")).hexdigest()
        with connect_db() as db:
            db.execute(
                "INSERT INTO sessions(token_hash, user_id, csrf_token, expires_at) VALUES (?, ?, ?, ?)",
                (token_hash, user_id, csrf, int(time.time()) + SESSION_MAX_AGE),
            )
        return token, csrf

    def login_attempt_key(self, username: str) -> str:
        client_ip = self.client_address[0]
        value = f"{client_ip}:{username.casefold()}".encode("utf-8")
        return hashlib.sha256(value).hexdigest()

    def login_lock_remaining(self, attempt_key: str) -> int:
        now = int(time.time())
        with connect_db() as db:
            db.execute(
                "DELETE FROM login_attempts WHERE "
                "(locked_until > 0 AND locked_until <= ?) OR "
                "(locked_until = 0 AND window_started_at <= ?)",
                (now, now - LOGIN_WINDOW),
            )
            attempt = db.execute(
                "SELECT locked_until FROM login_attempts WHERE attempt_key = ?",
                (attempt_key,),
            ).fetchone()
        return max(0, attempt["locked_until"] - now) if attempt else 0

    def record_failed_login(self, attempt_key: str) -> int:
        now = int(time.time())
        with connect_db() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "DELETE FROM login_attempts WHERE "
                "(locked_until > 0 AND locked_until <= ?) OR "
                "(locked_until = 0 AND window_started_at <= ?)",
                (now, now - LOGIN_WINDOW),
            )
            attempt = db.execute(
                "SELECT failed_count, window_started_at, locked_until FROM login_attempts WHERE attempt_key = ?",
                (attempt_key,),
            ).fetchone()
            if attempt and attempt["locked_until"] > now:
                db.rollback()
                return attempt["locked_until"] - now
            failed_count = attempt["failed_count"] + 1 if attempt else 1
            window_started_at = attempt["window_started_at"] if attempt else now
            locked_until = now + LOGIN_WINDOW if failed_count >= LOGIN_LIMIT else 0
            db.execute(
                "INSERT INTO login_attempts(attempt_key, failed_count, window_started_at, locked_until) "
                "VALUES (?, ?, ?, ?) ON CONFLICT(attempt_key) DO UPDATE SET "
                "failed_count = excluded.failed_count, "
                "window_started_at = excluded.window_started_at, "
                "locked_until = excluded.locked_until",
                (attempt_key, failed_count, window_started_at, locked_until),
            )
            db.commit()
        return max(0, locked_until - now)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            if path != "/api/me":
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Nie znaleziono tej funkcji."})
                return
            session = self.current_session()
            if not session:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Zaloguj się, aby kontynuować."})
                return
            with connect_db() as db:
                history = db.execute(
                    "SELECT bet, roll, delta, balance_after, created_at FROM games "
                    "WHERE user_id = ? ORDER BY id DESC LIMIT 10",
                    (session["id"],),
                ).fetchall()
                bonus = get_bonus_data(db, session["id"])
            self.send_json(HTTPStatus.OK, {
                "username": session["username"],
                "balance": session["balance"],
                "csrfToken": session["csrf_token"],
                "history": [dict(row) for row in history],
                "bonus": bonus,
            })
            return

        relative = "index.html" if path == "/" else path.lstrip("/")
        requested = (STATIC / relative).resolve()
        if STATIC.resolve() not in requested.parents or not requested.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        content_type = "text/html; charset=utf-8" if requested.suffix == ".html" else "text/css; charset=utf-8" if requested.suffix == ".css" else "text/javascript; charset=utf-8"
        body = requested.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        data = self.read_json()
        if data is None:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Niepoprawne dane żądania."})
            return

        if path == "/api/register":
            self.register(data)
        elif path == "/api/login":
            self.login(data)
        elif path in ("/api/logout", "/api/play", "/api/bonus"):
            session = self.current_session()
            if not session:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Zaloguj się, aby kontynuować."})
            elif not self.require_csrf(session):
                self.send_json(HTTPStatus.FORBIDDEN, {"error": "Nieprawidłowy token bezpieczeństwa."})
            elif path == "/api/logout":
                token = self.cookie_token()
                if token:
                    digest = hashlib.sha256(token.encode("ascii", errors="ignore")).hexdigest()
                    with connect_db() as db:
                        db.execute("DELETE FROM sessions WHERE token_hash = ?", (digest,))
                self.send_json(HTTPStatus.OK, {"message": "Wylogowano."}, {
                    "Set-Cookie": "kasyno_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"
                })
            else:
                if path == "/api/play":
                    self.play(session, data)
                else:
                    self.claim_bonus(session)
        else:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Nie znaleziono tej funkcji."})

    def register(self, data: dict[str, object]) -> None:
        username = data.get("username")
        password = data.get("password")
        if not isinstance(username, str) or not USERNAME_RE.fullmatch(username):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Login musi mieć 3–24 znaki: litery, cyfry lub _."})
            return
        if not isinstance(password, str) or not 10 <= len(password) <= 128:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Hasło musi mieć od 10 do 128 znaków."})
            return
        salt = secrets.token_bytes(16)
        password_hash = hash_password(password, salt)
        try:
            with connect_db() as db:
                cursor = db.execute(
                    "INSERT INTO users(username, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
                    (username, password_hash, salt.hex(), int(time.time())),
                )
                user_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            self.send_json(HTTPStatus.CONFLICT, {"error": "Ten login jest już zajęty."})
            return
        token, csrf = self.create_session(user_id)
        with connect_db() as db:
            bonus = get_bonus_data(db, user_id)
        self.send_json(HTTPStatus.CREATED, {
            "username": username,
            "balance": 100,
            "csrfToken": csrf,
            "history": [],
            "bonus": bonus,
        }, {
            "Set-Cookie": f"kasyno_session={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={SESSION_MAX_AGE}"
        })

    def login(self, data: dict[str, object]) -> None:
        username = data.get("username")
        password = data.get("password")
        if not isinstance(username, str) or not USERNAME_RE.fullmatch(username) or not isinstance(password, str) or not 10 <= len(password) <= 128:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Wpisz poprawny login i hasło."})
            return
        attempt_key = self.login_attempt_key(username)
        remaining = self.login_lock_remaining(attempt_key)
        if remaining:
            minutes = max(1, (remaining + 59) // 60)
            self.send_json(HTTPStatus.TOO_MANY_REQUESTS, {
                "error": f"Za dużo nieudanych prób. Spróbuj ponownie za {minutes} min."
            })
            return
        with connect_db() as db:
            user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
            history = db.execute(
                "SELECT bet, roll, delta, balance_after, created_at FROM games "
                "WHERE user_id = ? ORDER BY id DESC LIMIT 10",
                (user["id"],),
            ).fetchall() if user else []
            bonus = get_bonus_data(db, user["id"]) if user else None
        salt = bytes.fromhex(user["salt"]) if user else bytes(16)
        password_hash = hash_password(password, salt)
        if not user or not hmac.compare_digest(password_hash, user["password_hash"]):
            remaining = self.record_failed_login(attempt_key)
            if remaining:
                minutes = max(1, (remaining + 59) // 60)
                self.send_json(HTTPStatus.TOO_MANY_REQUESTS, {
                    "error": f"Za dużo nieudanych prób. Spróbuj ponownie za {minutes} min."
                })
                return
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Niepoprawny login lub hasło."})
            return
        with connect_db() as db:
            db.execute("DELETE FROM login_attempts WHERE attempt_key = ?", (attempt_key,))
        token, csrf = self.create_session(user["id"])
        self.send_json(HTTPStatus.OK, {
            "username": user["username"],
            "balance": user["balance"],
            "csrfToken": csrf,
            "history": [dict(row) for row in history],
            "bonus": bonus,
        }, {
            "Set-Cookie": f"kasyno_session={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={SESSION_MAX_AGE}"
        })

    def play(self, session: sqlite3.Row, data: dict[str, object]) -> None:
        bet = data.get("bet")
        if isinstance(bet, bool) or not isinstance(bet, int) or not 1 <= bet <= 25:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Stawka musi być liczbą całkowitą od 1 do 25 tokenów."})
            return
        with connect_db() as db:
            db.execute("BEGIN IMMEDIATE")
            account = db.execute("SELECT balance FROM users WHERE id = ?", (session["id"],)).fetchone()
            if not account or bet > account["balance"]:
                db.rollback()
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Masz za mało tokenów na tę stawkę."})
                return
            roll = secrets.randbelow(6) + 1
            delta = bet * 4 if roll == 6 else -bet
            new_balance = account["balance"] + delta
            db.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, session["id"]))
            db.execute(
                "INSERT INTO games(user_id, bet, roll, delta, balance_after, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (session["id"], bet, roll, delta, new_balance, int(time.time())),
            )
            db.commit()
        self.send_json(HTTPStatus.OK, {
            "roll": roll,
            "won": roll == 6,
            "delta": delta,
            "balance": new_balance,
        })

    def claim_bonus(self, session: sqlite3.Row) -> None:
        now = int(time.time())
        with connect_db() as db:
            db.execute("BEGIN IMMEDIATE")
            account = db.execute("SELECT balance FROM users WHERE id = ?", (session["id"],)).fetchone()
            last_claim = db.execute(
                "SELECT claimed_at FROM daily_bonuses WHERE user_id = ? ORDER BY id DESC LIMIT 1",
                (session["id"],),
            ).fetchone()
            next_claim_at = last_claim["claimed_at"] + 86_400 if last_claim else now
            if not account:
                db.rollback()
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Nie znaleziono konta."})
                return
            if now < next_claim_at:
                db.rollback()
                remaining = next_claim_at - now
                hours, remainder = divmod(remaining, 3_600)
                minutes = remainder // 60
                self.send_json(HTTPStatus.CONFLICT, {
                    "error": f"Bonus można odebrać ponownie za {hours} godz. {minutes} min."
                })
                return
            new_balance = account["balance"] + 20
            db.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, session["id"]))
            db.execute(
                "INSERT INTO daily_bonuses(user_id, amount, claimed_at) VALUES (?, 20, ?)",
                (session["id"], now),
            )
            db.commit()
        self.send_json(HTTPStatus.OK, {"balance": new_balance})


if __name__ == "__main__":
    initialize_db()
    print(f"Kasyno tokenowe działa: http://{HOST}:{PORT}")
    print("Tokeny są wirtualne i nie mają wartości pieniężnej. Zatrzymaj serwer: Ctrl+C")
    ThreadingHTTPServer((HOST, PORT), AppHandler).serve_forever()
