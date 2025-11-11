"""
Сховище даних для завдань
В реальному застосунку це була б база даних, але для навчальних цілей використовуємо in-memory сховище
"""

from typing import Dict, Optional
from app.schemas import Task


class TaskDatabase:
    """
    Клас для управління сховищем завдань
    Реалізує базові CRUD операції (Create, Read, Update, Delete)
    """

    def __init__(self):
        """
        Ініціалізація сховища
        tasks - словник для зберігання завдань (ключ - ID, значення - Task)
        current_id - лічильник для генерації унікальних ID
        """
        self.tasks: Dict[int, Task] = {}
        self.current_id: int = 1

    def create(self, title: str, description: str, completed: bool = False) -> Task:
        """
        Створити нове завдання

        Args:
            title: назва завдання
            description: опис завдання
            completed: статус виконання (за замовчуванням False)

        Returns:
            Task: створене завдання з присвоєним ID
        """
        task = Task(
            id=self.current_id,
            title=title,
            description=description,
            completed=completed
        )
        self.tasks[self.current_id] = task
        self.current_id += 1
        return task

    def get(self, task_id: int) -> Optional[Task]:
        """
        Отримати завдання за ID

        Args:
            task_id: унікальний ідентифікатор завдання

        Returns:
            Task | None: завдання якщо знайдено, інакше None
        """
        return self.tasks.get(task_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        completed: Optional[bool] = None
    ) -> list[Task]:
        """
        Отримати список всіх завдань з підтримкою пагінації та фільтрації

        Args:
            skip: скільки завдань пропустити (для пагінації)
            limit: максимальна кількість завдань для повернення
            completed: фільтр за статусом виконання (None = всі)

        Returns:
            list[Task]: список завдань
        """
        tasks = list(self.tasks.values())

        # Фільтрація за статусом виконання
        if completed is not None:
            tasks = [task for task in tasks if task.completed == completed]

        # Пагінація
        return tasks[skip:skip + limit]

    def update(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        completed: Optional[bool] = None
    ) -> Optional[Task]:
        """
        Оновити завдання
        Оновлюються тільки ті поля, які передані (не None)

        Args:
            task_id: ID завдання для оновлення
            title: нова назва (опціонально)
            description: новий опис (опціонально)
            completed: новий статус (опціонально)

        Returns:
            Task | None: оновлене завдання або None якщо не знайдено
        """
        task = self.tasks.get(task_id)
        if not task:
            return None

        # Оновлюємо тільки передані поля
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if completed is not None:
            task.completed = completed

        return task

    def delete(self, task_id: int) -> bool:
        """
        Видалити завдання за ID

        Args:
            task_id: ID завдання для видалення

        Returns:
            bool: True якщо видалено успішно, False якщо не знайдено
        """
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False

    def search(self, query: str) -> list[Task]:
        """
        Пошук завдань за текстом у назві або описі
        Пошук без урахування регістру (case-insensitive)

        Args:
            query: текст для пошуку

        Returns:
            list[Task]: список знайдених завдань
        """
        query_lower = query.lower()
        results = []

        for task in self.tasks.values():
            # Перевіряємо чи запит міститься в назві або описі
            if (query_lower in task.title.lower() or
                query_lower in task.description.lower()):
                results.append(task)

        return results


# Глобальний екземпляр бази даних
# В реальному застосунку використовували б dependency injection
db = TaskDatabase()
