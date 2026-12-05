from dataclasses import dataclass, field


@dataclass(slots=True)
class Task:
    id: int
    title: str
    is_done: bool = False


@dataclass(slots=True)
class User:
    tg_id: int  # Telegram user id: the key we look users up by
    name: str
    tasks: list[Task] = field(default_factory=list)
    _next_task_id: int = 1  # per-user counter, so ids are unique inside one user

    def add_task(self, title: str) -> Task:
        task = Task(id=self._next_task_id, title=title)
        self._next_task_id += 1
        self.tasks.append(task)
        return task

    def get_task(self, task_id: int) -> Task | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    def open_tasks(self) -> list[Task]:
        return [t for t in self.tasks]


class UserStore:
    """`tg_id -> User`. Create one instance in `main()` and pass it to the handlers."""

    def __init__(self) -> None:
        self._users: dict[int, User] = {}

    def get_or_create(self, tg_id: int, name: str) -> User:
        user = self._users.get(tg_id)
        if user is None:
            user = User(tg_id=tg_id, name=name)
            self._users[tg_id] = user
        return user

    def get(self, tg_id: int) -> User | None:
        return self._users.get(tg_id)

    def all(self) -> list[User]:
        return list(self._users.values())
