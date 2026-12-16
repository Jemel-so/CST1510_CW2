import pandas as pd
import pytest

from app_model.ai import ask_ai
from app_model.db import connect_database
from app_model.records import (
    add_record,
    delete_record,
    get_all_records,
    load_csv,
    search_records,
    update_record,
)
from app_model.schema import create_users_table
from app_model.users import login_user, register_user


class FakeClient:
    """Mock AI client so tests run offline without spending API credits."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs.get("messages")
        return type(
            "Resp",
            (),
            {"choices": [type("Choice", (), {"message": type("Msg", (), {"content": "fake answer"})()})()]},
        )()


@pytest.fixture
def db_conn(tmp_path):
    """Create a fresh temporary SQLite database with sample records for each test."""
    db_path = tmp_path / "test.db"
    csv_path = tmp_path / "sample.csv"
    pd.DataFrame(
        [
            {"country": "UK", "continent": "Europe", "cases": 25000000},
            {"country": "USA", "continent": "North America", "cases": 111000000},
        ]
    ).to_csv(csv_path, index=False)

    conn = connect_database(db_path)
    create_users_table(conn)
    load_csv(conn, csv_path)
    yield conn
    conn.close()


# 1. Registration succeeds with valid credentials
def test_register_valid_user(db_conn):
    ok, msg = register_user(db_conn, "alice", "SecurePass123")
    assert ok is True


# 2. Short passwords (< 8 chars) are rejected
def test_register_short_password_rejected(db_conn):
    ok, msg = register_user(db_conn, "bob", "short")
    assert ok is False


# 3. Duplicate usernames are blocked
def test_register_duplicate_username_rejected(db_conn):
    register_user(db_conn, "alice", "SecurePass123")
    ok, msg = register_user(db_conn, "alice", "AnotherPass123")
    assert ok is False


# 4. Login succeeds with the right password and fails with the wrong password
def test_login_verification(db_conn):
    register_user(db_conn, "alice", "SecurePass123")
    ok_good, _ = login_user(db_conn, "alice", "SecurePass123")
    ok_bad, _ = login_user(db_conn, "alice", "WrongPassword")
    assert ok_good is True
    assert ok_bad is False


# 5. Create and Read records work properly
def test_add_and_read_record(db_conn):
    add_record(db_conn, {"country": "Japan", "continent": "Asia", "cases": 33000000})
    df = get_all_records(db_conn)
    assert len(df) == 3
    assert "Japan" in df["country"].values


# 6. Update modifies only the targeted row_id
def test_update_record_by_rowid(db_conn):
    update_record(db_conn, 1, "cases", 26000000)
    df = get_all_records(db_conn)
    uk_cases = df.loc[df["row_id"] == 1, "cases"].iloc[0]
    usa_cases = df.loc[df["row_id"] == 2, "cases"].iloc[0]
    assert uk_cases == 26000000
    assert usa_cases == 111000000


# 7. Delete removes only the targeted row_id
def test_delete_record_by_rowid(db_conn):
    delete_record(db_conn, 1)
    df = get_all_records(db_conn)
    assert len(df) == 1
    assert df.iloc[0]["country"] == "USA"


# 8. Unknown / SQL-injection column names are blocked
def test_unknown_column_is_blocked(db_conn):
    with pytest.raises(ValueError):
        search_records(db_conn, "country; DROP TABLE records;--", "UK")