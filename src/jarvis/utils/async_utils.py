from __future__ import annotations

import asyncio
import inspect
from collections.abc import Awaitable, Callable
from typing import TypeVar


T = TypeVar("T")


async def maybe_await(value: T | Awaitable[T]) -> T:
    if inspect.isawaitable(value):
        return await value  # type: ignore[return-value]
    return value


async def run_background(task_factory: Callable[[], Awaitable[T]]) -> T:
    task = asyncio.create_task(task_factory())
    return await task
