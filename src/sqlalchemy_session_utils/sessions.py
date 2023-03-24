"""
Session management helpers for SQLAlchemy.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import wraps
from typing import Any, Optional

from sqlalchemy import create_engine, orm
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def create_scoped_session() -> orm.scoped_session:
    """
    Create an unbound scoped session.
    """
    factory = orm.sessionmaker()
    return orm.scoped_session(factory)


@contextmanager
def session_scope(
    scoped: orm.scoped_session,
    bind: Optional[Engine] = None,
) -> Iterator[orm.Session]:
    """
    Provide a transaction scope around a series of operations.
    """
    session = scoped(bind=bind) if bind is not None else scoped()
    try:
        yield session
        session.commit()
    except Exception:
        logger.exception("Rolling back SQLAlchemy session after error")
        session.rollback()
        raise
    finally:
        scoped.remove()


def with_session(scoped: orm.scoped_session) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Wrap a function in a transaction and inject a session keyword argument.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        """
        Decorate a function with session handling.
        """

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """
            Execute the wrapped function inside a session scope.
            """
            with session_scope(scoped) as session:
                return func(*args, session=session, **kwargs)

        return wrapper

    return decorator


def initialize_engine(
    scoped: orm.scoped_session,
    url: str,
    *,
    pool_size: int = 20,
    max_overflow: int = 5,
    application_name: Optional[str] = None,
    lock_timeout_ms: int = 30_000,
    statement_timeout_ms: int = 300_000,
    echo: bool = False,
) -> Engine:
    """
    Create an engine and bind it to a scoped session.
    """
    connect_args: dict[str, Any] = {}
    if application_name:
        connect_args["application_name"] = application_name
        connect_args["options"] = f"-c lock_timeout={lock_timeout_ms} -c statement_timeout={statement_timeout_ms}"

    engine = create_engine(
        url,
        pool_size=pool_size,
        max_overflow=max_overflow,
        echo=echo,
        **({"connect_args": connect_args} if connect_args else {}),
    )

    scoped.configure(bind=engine)
    return engine
