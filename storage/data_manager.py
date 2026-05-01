from typing import List, Optional, Dict, Any
from datetime import date

from models import UserInfo, Task, TaskType, TaskStatus, Goal, GoalType, GoalStatus
from storage import JsonStorage


class DataManager:
    def __init__(self):
        self.storage = JsonStorage()
        self._user_info: Optional[UserInfo] = None
        self._tasks: Dict[str, Task] = {}
        self._goals: Dict[str, Goal] = {}
        self._load_all_data()

    def _load_all_data(self):
        user_info_dict = self.storage.load_user_info()
        if user_info_dict:
            self._user_info = UserInfo.from_dict(user_info_dict)

        tasks_list = self.storage.load_tasks()
        for task_dict in tasks_list:
            task = Task.from_dict(task_dict)
            self._tasks[task.id] = task

        goals_list = self.storage.load_goals()
        for goal_dict in goals_list:
            goal = Goal.from_dict(goal_dict)
            self._goals[goal.id] = goal

    def get_user_info(self) -> Optional[UserInfo]:
        return self._user_info

    def save_user_info(self, user_info: UserInfo) -> bool:
        self._user_info = user_info
        return self.storage.save_user_info(user_info.to_dict())

    def has_user_info(self) -> bool:
        return self._user_info is not None

    def get_task(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def get_all_tasks(self) -> List[Task]:
        return list(self._tasks.values())

    def get_tasks_by_type(self, task_type: TaskType) -> List[Task]:
        return [t for t in self._tasks.values() if t.task_type == task_type]

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        return [t for t in self._tasks.values() if t.status == status]

    def get_urgent_tasks(self) -> List[Task]:
        return [t for t in self._tasks.values() if t.is_urgent() and t.status != TaskStatus.COMPLETED]

    def get_today_tasks(self) -> List[Task]:
        today = date.today()
        return [
            t for t in self._tasks.values()
            if t.status != TaskStatus.COMPLETED
            and t.start_date is not None
            and t.start_date <= today
        ]

    def get_pending_tasks(self) -> List[Task]:
        return [t for t in self._tasks.values() if t.status == TaskStatus.PENDING]

    def get_in_progress_tasks(self) -> List[Task]:
        return [t for t in self._tasks.values() if t.status == TaskStatus.IN_PROGRESS]

    def get_overdue_tasks(self) -> List[Task]:
        return [t for t in self._tasks.values() if t.status == TaskStatus.OVERDUE]

    def add_task(self, task: Task) -> bool:
        if task.id in self._tasks:
            return False
        self._tasks[task.id] = task
        return self._save_tasks()

    def update_task(self, task: Task) -> bool:
        if task.id not in self._tasks:
            return False
        self._tasks[task.id] = task
        return self._save_tasks()

    def delete_task(self, task_id: str) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return self._save_tasks()

    def _save_tasks(self) -> bool:
        tasks_list = [t.to_dict() for t in self._tasks.values()]
        return self.storage.save_tasks(tasks_list)

    def get_goal(self, goal_id: str) -> Optional[Goal]:
        return self._goals.get(goal_id)

    def get_all_goals(self) -> List[Goal]:
        return list(self._goals.values())

    def get_goals_by_type(self, goal_type: GoalType) -> List[Goal]:
        return [g for g in self._goals.values() if g.goal_type == goal_type]

    def get_goals_by_status(self, status: GoalStatus) -> List[Goal]:
        return [g for g in self._goals.values() if g.status == status]

    def get_active_goals(self) -> List[Goal]:
        return [
            g for g in self._goals.values()
            if g.status in [GoalStatus.NOT_STARTED, GoalStatus.IN_PROGRESS]
        ]

    def add_goal(self, goal: Goal) -> bool:
        if goal.id in self._goals:
            return False
        self._goals[goal.id] = goal
        return self._save_goals()

    def update_goal(self, goal: Goal) -> bool:
        if goal.id not in self._goals:
            return False
        self._goals[goal.id] = goal
        return self._save_goals()

    def delete_goal(self, goal_id: str) -> bool:
        if goal_id not in self._goals:
            return False
        del self._goals[goal_id]
        return self._save_goals()

    def _save_goals(self) -> bool:
        goals_list = [g.to_dict() for g in self._goals.values()]
        return self.storage.save_goals(goals_list)

    def get_settings(self) -> Dict[str, Any]:
        return self.storage.load_settings()

    def save_settings(self, settings: Dict[str, Any]) -> bool:
        return self.storage.save_settings(settings)

    def get_overall_progress(self) -> float:
        total_tasks = len(self._tasks)
        if total_tasks == 0:
            return 0.0

        completed_tasks = sum(1 for t in self._tasks.values() if t.status == TaskStatus.COMPLETED)
        return (completed_tasks / total_tasks) * 100

    def get_goals_progress(self) -> float:
        active_goals = self.get_active_goals()
        if not active_goals:
            return 0.0

        total_progress = sum(g.progress for g in active_goals)
        return total_progress / len(active_goals)

    def backup_data(self):
        self.storage.backup_all()

    def clear_all_data(self):
        self.storage.clear_all_data()
        self._user_info = None
        self._tasks = {}
        self._goals = {}
