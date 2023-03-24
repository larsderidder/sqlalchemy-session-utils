"""
Tests for SQLAlchemy session helpers.
"""

from unittest.mock import MagicMock

import pytest

from sqlalchemy_session_utils import create_scoped_session, session_scope, with_session


class TestSessionScope:
    """
    Tests for the session scope context manager.
    """

    def test_commit_on_success(self) -> None:
        """
        Commit and remove the session after successful work.
        """
        scoped = MagicMock()
        session = MagicMock()
        scoped.return_value = session

        with session_scope(scoped) as active_session:
            active_session.execute("SELECT 1")

        session.commit.assert_called_once()
        session.rollback.assert_not_called()
        scoped.remove.assert_called_once()

    def test_rollback_on_exception(self) -> None:
        """
        Roll back and remove the session after an error.
        """
        scoped = MagicMock()
        session = MagicMock()
        scoped.return_value = session

        with pytest.raises(ValueError):
            with session_scope(scoped):
                raise ValueError("boom")

        session.rollback.assert_called_once()
        session.commit.assert_not_called()
        scoped.remove.assert_called_once()

    def test_bind_passed_to_session(self) -> None:
        """
        Pass an explicit bind to the scoped session.
        """
        scoped = MagicMock()
        fake_engine = MagicMock()

        with session_scope(scoped, bind=fake_engine):
            pass

        scoped.assert_called_with(bind=fake_engine)

    def test_no_bind_uses_default(self) -> None:
        """
        Call the scoped session without arguments when no bind is provided.
        """
        scoped = MagicMock()

        with session_scope(scoped):
            pass

        scoped.assert_called_with()


class TestWithSession:
    """
    Tests for the with_session decorator.
    """

    def test_injects_session(self) -> None:
        """
        Inject the active session into the wrapped function.
        """
        scoped = MagicMock()
        session = MagicMock()
        scoped.return_value = session

        @with_session(scoped)
        def do_work(*, session, value=None):
            """
            Return a value while receiving an injected session.
            """
            assert session is not None
            return value

        result = do_work(value=42)

        assert result == 42
        session.commit.assert_called_once()

    def test_rollback_on_error(self) -> None:
        """
        Roll back when the wrapped function raises an error.
        """
        scoped = MagicMock()
        session = MagicMock()
        scoped.return_value = session

        @with_session(scoped)
        def fail(*, session):
            """
            Raise an error after receiving an injected session.
            """
            assert session is not None
            raise RuntimeError("fail")

        with pytest.raises(RuntimeError):
            fail()

        session.rollback.assert_called_once()


class TestCreateScopedSession:
    """
    Tests for scoped session creation.
    """

    def test_returns_scoped_session(self) -> None:
        """
        Return a SQLAlchemy scoped session object.
        """
        scoped = create_scoped_session()

        assert scoped is not None
