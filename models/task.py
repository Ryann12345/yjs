from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Optional
from enum import Enum
from uuid import uuid4


class TaskType(Enum):
    COURSE = "课程"
    PAPER = "论文"
    INTERNSHIP = "实习"
    COMPETITION = "竞赛"
    MENTOR_MEETING = "导师沟通"
    OTHER = "其他"


class TaskStatus(Enum):
    PENDING = "待开始"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    OVERDUE = "已逾期"


class Priority(Enum):
    HIGH = "高"
    MEDIUM = "中"
    LOW = "低"


@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid4()))
    title: str = ""
    description: Optional[str] = None
    task_type: TaskType = TaskType.OTHER
    priority: Priority = Priority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    created_date: date = field(default_factory=date.today)
    updated_date: date = field(default_factory=date.today)
    notes: Optional[str] = None
    progress: float = 0.0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "task_type": self.task_type.value,
            "priority": self.priority.value,
            "status": self.status.value,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "created_date": self.created_date.isoformat(),
            "updated_date": self.updated_date.isoformat(),
            "notes": self.notes,
            "progress": self.progress
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        task_type = TaskType.OTHER
        for t in TaskType:
            if t.value == data.get("task_type", "其他"):
                task_type = t
                break

        priority = Priority.MEDIUM
        for p in Priority:
            if p.value == data.get("priority", "中"):
                priority = p
                break

        status = TaskStatus.PENDING
        for s in TaskStatus:
            if s.value == data.get("status", "待开始"):
                status = s
                break

        return cls(
            id=data.get("id", str(uuid4())),
            title=data.get("title", ""),
            description=data.get("description"),
            task_type=task_type,
            priority=priority,
            status=status,
            start_date=date.fromisoformat(data["start_date"]) if data.get("start_date") else None,
            end_date=date.fromisoformat(data["end_date"]) if data.get("end_date") else None,
            created_date=date.fromisoformat(data["created_date"]) if data.get("created_date") else date.today(),
            updated_date=date.fromisoformat(data["updated_date"]) if data.get("updated_date") else date.today(),
            notes=data.get("notes"),
            progress=data.get("progress", 0.0)
        )

    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_date = date.today()
        self._update_status_based_on_dates()

    def _update_status_based_on_dates(self):
        today = date.today()
        if self.status == TaskStatus.COMPLETED:
            return

        if self.end_date and today > self.end_date:
            self.status = TaskStatus.OVERDUE
        elif self.start_date and self.start_date <= today:
            self.status = TaskStatus.IN_PROGRESS

    def get_days_until_deadline(self) -> Optional[int]:
        if not self.end_date:
            return None
        return (self.end_date - date.today()).days

    def is_urgent(self) -> bool:
        days = self.get_days_until_deadline()
        if days is None:
            return False
        return days <= 3 and self.status != TaskStatus.COMPLETED

    def get_type_color(self) -> str:
        color_map = {
            TaskType.COURSE: "#4CAF50",
            TaskType.PAPER: "#2196F3",
            TaskType.INTERNSHIP: "#FF9800",
            TaskType.COMPETITION: "#9C27B0",
            TaskType.MENTOR_MEETING: "#F44336",
            TaskType.OTHER: "#607D8B"
        }
        return color_map.get(self.task_type, "#607D8B")
