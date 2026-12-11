"""Temporary in-memory storage, lost on restart. To be replaced by Postgres."""

from annoybot.domain.models import User


class UserStore:
    """`tg_id -> User`. Create one instance in `main()` and pass it to the handlers."""

    def __init__(self) -> None:
        self._users: dict[int, User] = {}

    def create_user(self, tg_id: int, name: str) -> User:
        user = self.get_user(tg_id)
        if not user:
            user = User(tg_id=tg_id, name=name)
            self._users[tg_id] = user
        return user

    def get_user(self, tg_id: int) -> User | None:
        return self._users.get(tg_id)

    def all(self) -> list[User]:
        return list(self._users.values())
