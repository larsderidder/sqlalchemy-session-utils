# sqlalchemy-session-utils

Lightweight session scope and transaction helpers for SQLAlchemy.

## Install

Install from source:

```bash
git clone https://github.com/larsderidder/sqlalchemy-session-utils.git
cd sqlalchemy-session-utils
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install .
```

## Usage

```python
from sqlalchemy_session_utils import (
    create_scoped_session,
    initialize_engine,
    session_scope,
    with_session,
)

Session = create_scoped_session()
initialize_engine(Session, "sqlite:///app.db")

with session_scope(Session) as session:
    session.execute(...)

@with_session(Session)
def save_item(*, session, name):
    session.add(Item(name=name))
```

### Engine initialization with PostgreSQL defaults

```python
initialize_engine(
    Session,
    "postgresql+psycopg2://dbuser@example-db.local/appdb",
    application_name="example-service",
    pool_size=20,
    lock_timeout_ms=30_000,
    statement_timeout_ms=300_000,
)
```

## Development

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[dev]"
pytest
```
