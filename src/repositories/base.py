from typing import Generic, TypeVar

T = TypeVar("T")


class BaseRepository(Generic[T]):
    model: type[T] | None = None

    def __init__(self, session):
        self.session = session

    def get_by_id(self, id: int) -> T | None:
        return self.session.get(self.model, id)
