from collections.abc import Callable
from typing import cast


class Lazy[T]:
    def __init__(self, factory: Callable[[], T]):
        self._factory = factory
        self._instance: T | None = None

    def __getattribute__(self, attr):  # type: ignore [no-untyped-def]
        instance = object.__getattribute__(self, "_instance")
        if instance is None:
            factory = object.__getattribute__(self, "_factory")
            self._instance = instance = factory()

        return getattr(instance, attr)

    def __call__(self, *args, **kwargs):  # type: ignore [no-untyped-def]
        instance = object.__getattribute__(self, "_instance")
        if instance is None:
            factory = object.__getattribute__(self, "_factory")
            self._instance = instance = factory()

        return instance(*args, **kwargs)


def lazy[T](factory: Callable[[], T]) -> T:
    return cast(T, Lazy(factory))
