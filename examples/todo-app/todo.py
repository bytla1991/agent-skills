"""A tiny to-do list used as the autobuild example workspace."""
from dataclasses import dataclass, field


@dataclass
class Task:
    title: str
    done: bool = False


@dataclass
class TodoList:
    tasks: list[Task] = field(default_factory=list)

    def add(self, title: str) -> Task:
        if not title.strip():
            raise ValueError("title must not be empty")
        task = Task(title.strip())
        self.tasks.append(task)
        return task

    def complete(self, title: str) -> None:
        for task in self.tasks:
            if task.title == title:
                task.done = True
                return
        raise KeyError(title)

    def open_tasks(self) -> list[Task]:
        return [t for t in self.tasks if not t.done]
