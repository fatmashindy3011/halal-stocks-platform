"""Database layer (MySQL with automatic local SQLite fallback).
This class is the only module that speaks SQL; the rest of the app calls plain methods.
- Reads MySQL configuration from environment variables or a local .env file.
- Automatically creates the database, tables, and seeds the companies directory.
- In 'auto' mode, seamlessly falls back to local SQLite (halal_trading.db) if MySQL is unconfigured or unreachable.
"""
from contextlib import contextmanager
from datetime import datetime
import os
import sqlite3

from companies_data import SEED_COMPANIES
from exceptions import DatabaseError

try:
    import mysql.connector
except ImportError:  # pragma: no cover
    mysql = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_dotenv():
    """Loads key=value pairs from a local .env file if present, without external dependencies."""
    env_path = os.path.join(BASE_DIR, ".env")
    if not os.path.isfile(env_path):
        return
    with open(env_path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val


_load_dotenv()

# ---------- Connection Settings (from env or .env) ----------
DB_BACKEND = os.getenv("DB_BACKEND", "auto").strip().lower()  # auto | mysql | sqlite
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "halal_trading")
SQLITE_PATH = os.getenv("SQLITE_PATH", os.path.join(BASE_DIR, "halal_trading.db"))

DB_CONFIG = {
    "host": DB_HOST,
    "port": DB_PORT,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "database": DB_NAME,
    "charset": "utf8mb4",
}

_MYSQL_TABLES_SQL = [
    """CREATE TABLE IF NOT EXISTS Users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        balance DECIMAL(15, 2) DEFAULT 10000.00,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci""",
    """CREATE TABLE IF NOT EXISTS Portfolio (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        asset_symbol VARCHAR(20) NOT NULL,
        asset_type VARCHAR(20) NOT NULL,
        quantity DECIMAL(15, 6) NOT NULL,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci""",
    """CREATE TABLE IF NOT EXISTS Transactions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        symbol VARCHAR(20) NOT NULL,
        type VARCHAR(10) NOT NULL,
        quantity FLOAT NOT NULL,
        price FLOAT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci""",
    """CREATE TABLE IF NOT EXISTS Companies (
        symbol VARCHAR(20) PRIMARY KEY,
        name VARCHAR(120) NOT NULL,
        name_ar VARCHAR(120) NOT NULL,
        asset_type VARCHAR(20) NOT NULL DEFAULT 'Stock',
        sector VARCHAR(80) DEFAULT '',
        sector_ar VARCHAR(80) DEFAULT '',
        industry VARCHAR(120) DEFAULT '',
        market VARCHAR(40) DEFAULT '',
        country VARCHAR(60) DEFAULT '',
        expected_status VARCHAR(20) DEFAULT 'doubtful',
        description_ar TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci""",
]

_SQLITE_TABLES_SQL = [
    """CREATE TABLE IF NOT EXISTS Users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        balance REAL DEFAULT 10000.00,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS Portfolio (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        asset_symbol TEXT NOT NULL,
        asset_type TEXT NOT NULL,
        quantity REAL NOT NULL,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS Transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        symbol TEXT NOT NULL,
        type TEXT NOT NULL,
        quantity REAL NOT NULL,
        price REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE IF NOT EXISTS Companies (
        symbol TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        name_ar TEXT NOT NULL,
        asset_type TEXT NOT NULL DEFAULT 'Stock',
        sector TEXT DEFAULT '',
        sector_ar TEXT DEFAULT '',
        industry TEXT DEFAULT '',
        market TEXT DEFAULT '',
        country TEXT DEFAULT '',
        expected_status TEXT DEFAULT 'doubtful',
        description_ar TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
]


class Database:
    """Supports MySQL 8+ with seamless automatic fallback to local SQLite."""

    def __init__(self, backend=None, sqlite_path=None, mysql_config=None):
        self.mysql_config = dict(mysql_config or DB_CONFIG)
        self.sqlite_path = sqlite_path or SQLITE_PATH
        requested = (backend or DB_BACKEND or "auto").lower()
        self.connection_note = ""

        if requested == "sqlite":
            self.backend = "sqlite"
            self._init_sqlite()
        elif requested == "mysql":
            self.backend = "mysql"
            self._init_mysql()
        else:
            # auto: try MySQL first, then fall back to SQLite without crashing the app
            try:
                self._init_mysql()
                self.backend = "mysql"
                self.connection_note = f"متصل بـ MySQL ({self.mysql_config['host']}/{self.mysql_config['database']})"
            except Exception as err:
                self.backend = "sqlite"
                self.connection_note = (
                    f"تم التبديل التلقائي إلى SQLite المحلي ({os.path.basename(self.sqlite_path)}) "
                    f"لتعذّر اتصال MySQL: {err}"
                )
                self._init_sqlite()

        self.seed_companies(SEED_COMPANIES)

    # ---------- Schema Initialization ----------
    def _init_mysql(self):
        if mysql is None:
            raise DatabaseError("مكتبة mysql-connector-python غير مثبتة")
        base_cfg = {k: v for k, v in self.mysql_config.items() if k != "database"}
        base_cfg.setdefault("connection_timeout", 3)
        try:
            conn = mysql.connector.connect(**base_cfg)
        except Exception as e:
            raise DatabaseError(f"تعذر الاتصال بـ MySQL: {e}") from e
        try:
            cur = conn.cursor()
            db_name = self.mysql_config["database"]
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cur.execute(f"USE `{db_name}`")
            for stmt in _MYSQL_TABLES_SQL:
                cur.execute(stmt)
            # Ensure symbol column width is sufficient on legacy tables
            try:
                cur.execute("ALTER TABLE Transactions MODIFY COLUMN symbol VARCHAR(20) NOT NULL")
            except Exception:
                pass
            conn.commit()
        finally:
            conn.close()

    def _init_sqlite(self):
        conn = sqlite3.connect(self.sqlite_path)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            for stmt in _SQLITE_TABLES_SQL:
                conn.execute(stmt)
            conn.commit()
        finally:
            conn.close()

    # ---------- Session Management ----------
    @contextmanager
    def _session(self):
        if self.backend == "mysql":
            try:
                conn = mysql.connector.connect(**self.mysql_config)
            except mysql.connector.Error as e:
                raise DatabaseError(f"مش قادر أتصل بقاعدة البيانات (MySQL): {e}") from e
            try:
                yield conn.cursor(dictionary=True)
                conn.commit()
            except mysql.connector.Error as e:
                conn.rollback()
                raise DatabaseError(f"خطأ في قاعدة البيانات: {e}") from e
            finally:
                conn.close()
        else:
            try:
                conn = sqlite3.connect(self.sqlite_path)
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA foreign_keys = ON")
            except sqlite3.Error as e:
                raise DatabaseError(f"مش قادر أفتح قاعدة البيانات المحلية: {e}") from e
            try:
                yield conn.cursor()
                conn.commit()
            except sqlite3.Error as e:
                conn.rollback()
                raise DatabaseError(f"خطأ في قاعدة البيانات: {e}") from e
            finally:
                conn.close()

    def _ph(self):
        return "%s" if self.backend == "mysql" else "?"

    def _q(self, sql):
        """Replaces MySQL %s placeholders with SQLite ? placeholders."""
        return sql if self.backend == "mysql" else sql.replace("%s", "?")

    @staticmethod
    def _to_dict(row):
        return dict(row) if row is not None else None

    @staticmethod
    def _user_row(row):
        if row is None:
            return None
        d = dict(row)
        d["balance"] = float(d["balance"])
        return d

    @staticmethod
    def _parse_dt(value):
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"):
                try:
                    return datetime.strptime(value, fmt)
                except ValueError:
                    continue
        return datetime.now()

    # ---------- Users ----------
    def create_user(self, username, password_hash):
        with self._session() as cur:
            cur.execute(
                self._q("INSERT INTO Users (username, password_hash) VALUES (%s, %s)"),
                (username, password_hash),
            )
            return cur.lastrowid

    def get_user_by_name(self, username):
        with self._session() as cur:
            cur.execute(
                self._q("SELECT id, username, password_hash, balance FROM Users WHERE username = %s"),
                (username,),
            )
            return self._user_row(cur.fetchone())

    def get_user_by_id(self, user_id):
        with self._session() as cur:
            cur.execute(
                self._q("SELECT id, username, password_hash, balance FROM Users WHERE id = %s"),
                (user_id,),
            )
            return self._user_row(cur.fetchone())

    # ---------- Portfolio & Trading ----------
    def get_quantity(self, user_id, symbol):
        with self._session() as cur:
            cur.execute(
                self._q("SELECT quantity FROM Portfolio WHERE user_id = %s AND asset_symbol = %s"),
                (user_id, symbol),
            )
            row = cur.fetchone()
            return float(row["quantity"]) if row else 0.0

    def save_trade(self, user_id, new_balance, symbol, asset_type, side, quantity, price):
        """Updates user balance, portfolio position, and transaction log in a single atomic transaction."""
        with self._session() as cur:
            cur.execute(
                self._q("UPDATE Users SET balance = %s WHERE id = %s"),
                (new_balance, user_id),
            )

            lock_clause = " FOR UPDATE" if self.backend == "mysql" else ""
            cur.execute(
                self._q(
                    "SELECT id, quantity FROM Portfolio "
                    f"WHERE user_id = %s AND asset_symbol = %s{lock_clause}"
                ),
                (user_id, symbol),
            )
            row = cur.fetchone()
            old = float(row["quantity"]) if row else 0.0
            new = old + quantity if side == "BUY" else old - quantity

            if new <= 1e-9:
                if row:
                    cur.execute(self._q("DELETE FROM Portfolio WHERE id = %s"), (row["id"],))
            elif row:
                cur.execute(
                    self._q("UPDATE Portfolio SET quantity = %s WHERE id = %s"),
                    (new, row["id"]),
                )
            else:
                cur.execute(
                    self._q(
                        "INSERT INTO Portfolio (user_id, asset_symbol, asset_type, quantity) "
                        "VALUES (%s, %s, %s, %s)"
                    ),
                    (user_id, symbol, asset_type, new),
                )

            cur.execute(
                self._q(
                    "INSERT INTO Transactions (user_id, symbol, type, quantity, price) "
                    "VALUES (%s, %s, %s, %s, %s)"
                ),
                (user_id, symbol, side, quantity, price),
            )

    def get_portfolio(self, user_id):
        with self._session() as cur:
            cur.execute(
                self._q(
                    "SELECT asset_symbol, asset_type, quantity FROM Portfolio "
                    "WHERE user_id = %s ORDER BY asset_symbol"
                ),
                (user_id,),
            )
            rows = [dict(r) for r in cur.fetchall()]
        for row in rows:
            row["quantity"] = float(row["quantity"])
        return rows

    def get_transactions(self, user_id):
        with self._session() as cur:
            cur.execute(
                self._q(
                    "SELECT symbol, type, quantity, price, created_at FROM Transactions "
                    "WHERE user_id = %s ORDER BY id DESC LIMIT 50"
                ),
                (user_id,),
            )
            rows = [dict(r) for r in cur.fetchall()]
        for row in rows:
            row["quantity"] = float(row["quantity"])
            row["price"] = float(row["price"])
            row["created_at"] = self._parse_dt(row["created_at"])
        return rows

    # ---------- Companies Directory ----------
    def seed_companies(self, companies):
        """Seeds initial companies without duplicating existing rows (idempotent)."""
        if not companies:
            return
        prefix = "INSERT IGNORE INTO" if self.backend == "mysql" else "INSERT OR IGNORE INTO"
        sql = self._q(
            f"{prefix} Companies "
            "(symbol, name, name_ar, asset_type, sector, sector_ar, industry, market, country, expected_status, description_ar) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        )
        rows = [
            (
                c["symbol"].upper(),
                c["name"],
                c["name_ar"],
                c.get("asset_type", "Stock"),
                c.get("sector", ""),
                c.get("sector_ar", ""),
                c.get("industry", ""),
                c.get("market", ""),
                c.get("country", ""),
                c.get("expected_status", "doubtful"),
                c.get("description_ar", ""),
            )
            for c in companies
        ]
        with self._session() as cur:
            cur.executemany(sql, rows)

    def get_companies(self, query="", sector="", status="", market="", limit=100):
        clauses = []
        params = []

        if query:
            q = f"%{query.strip().lower()}%"
            clauses.append(
                "(LOWER(symbol) LIKE %s OR LOWER(name) LIKE %s OR LOWER(name_ar) LIKE %s "
                "OR LOWER(sector_ar) LIKE %s OR LOWER(industry) LIKE %s)"
            )
            params.extend([q, q, q, q, q])
        if sector:
            clauses.append("(sector_ar = %s OR sector = %s)")
            params.extend([sector, sector])
        if status in ("halal", "haram", "doubtful"):
            clauses.append("expected_status = %s")
            params.append(status)
        if market:
            clauses.append("market = %s")
            params.append(market)

        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = (
            "SELECT symbol, name, name_ar, asset_type, sector, sector_ar, industry, "
            "market, country, expected_status, description_ar "
            f"FROM Companies{where} "
            "ORDER BY CASE expected_status WHEN 'halal' THEN 1 WHEN 'doubtful' THEN 2 ELSE 3 END, symbol ASC "
            "LIMIT %s"
        )
        params.append(int(limit))

        with self._session() as cur:
            cur.execute(self._q(sql), tuple(params))
            return [dict(r) for r in cur.fetchall()]

    def get_company_by_symbol(self, symbol):
        with self._session() as cur:
            cur.execute(
                self._q(
                    "SELECT symbol, name, name_ar, asset_type, sector, sector_ar, industry, "
                    "market, country, expected_status, description_ar "
                    "FROM Companies WHERE symbol = %s"
                ),
                (symbol.upper(),),
            )
            return self._to_dict(cur.fetchone())

    def get_company_stats(self):
        with self._session() as cur:
            cur.execute(
                "SELECT expected_status, COUNT(*) AS cnt FROM Companies GROUP BY expected_status"
            )
            counts = {r["expected_status"]: int(r["cnt"]) for r in cur.fetchall()}
            cur.execute("SELECT COUNT(DISTINCT market) AS markets FROM Companies")
            markets = int(cur.fetchone()["markets"])
        halal = counts.get("halal", 0)
        haram = counts.get("haram", 0)
        doubtful = counts.get("doubtful", 0)
        return {
            "total": halal + haram + doubtful,
            "halal": halal,
            "haram": haram,
            "doubtful": doubtful,
            "markets": markets,
        }

    def get_sectors(self):
        with self._session() as cur:
            cur.execute(
                "SELECT DISTINCT sector_ar FROM Companies WHERE sector_ar <> '' ORDER BY sector_ar"
            )
            return [r["sector_ar"] for r in cur.fetchall()]

    def get_markets(self):
        with self._session() as cur:
            cur.execute(
                "SELECT DISTINCT market FROM Companies WHERE market <> '' ORDER BY market"
            )
            return [r["market"] for r in cur.fetchall()]
