from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional, List
from enum import Enum
from uuid import uuid4


class GoalType(Enum):
    PHD = "读博"
    EMPLOYMENT = "就业"
    PAPER = "发论文"
    SCHOLARSHIP = "奖学金"
    PROJECT = "项目"
    OTHER = "其他"


class GoalStatus(Enum):
    NOT_STARTED = "未开始"
    IN_PROGRESS = "进行中"
    ACHIEVED = "已达成"
    ABANDONED = "已放弃"


@dataclass
class Goal:
    id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    description: Optional[str] = None
    goal_type: GoalType = GoalType.OTHER
    status: GoalStatus = GoalStatus.NOT_STARTED
    target_date: Optional[date] = None
    start_date: date = field(default_factory=date.today)
    completed_date: Optional[date] = None
    progress: float = 0.0
    priority: str = "中"
    tags: List[str] = field(default_factory=list)
    notes: Optional[str] = None
    created_date: date = field(default_factory=date.today)
    updated_date: date = field(default_factory=date.today)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "goal_type": self.goal_type.value,
            "status": self.status.value,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "start_date": self.start_date.isoformat(),
            "completed_date": self.completed_date.isoformat() if self.completed_date else None,
            "progress": self.progress,
            "priority": self.priority,
            "tags": self.tags,
            "notes": self.notes,
            "created_date": self.created_date.isoformat(),
            "updated_date": self.updated_date.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Goal':
        goal_type = GoalType.OTHER
        for t in GoalType:
            if t.value == data.get("goal_type", "其他"):
                goal_type = t
                break

        status = GoalStatus.NOT_STARTED
        for s in GoalStatus:
            if s.value == data.get("status", "未开始"):
                status = s
                break

        return cls(
            id=data.get("id", str(uuid4())),
            name=data.get("name", ""),
            description=data.get("description"),
            goal_type=goal_type,
            status=status,
            target_date=date.fromisoformat(data["target_date"]) if data.get("target_date") else None,
            start_date=date.fromisoformat(data["start_date"]) if data.get("start_date") else date.today(),
            completed_date=date.fromisoformat(data["completed_date"]) if data.get("completed_date") else None,
            progress=data.get("progress", 0.0),
            priority=data.get("priority", "中"),
            tags=data.get("tags", []),
            notes=data.get("notes"),
            created_date=date.fromisoformat(data["created_date"]) if data.get("created_date") else date.today(),
            updated_date=date.fromisoformat(data["updated_date"]) if data.get("updated_date") else date.today()
        )

    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_date = date.today()

    def get_days_remaining(self) -> Optional[int]:
        if not self.target_date:
            return None
        return (self.target_date - date.today()).days

    def get_type_color(self) -> str:
        color_map = {
            GoalType.PHD: "#9C27B0",
            GoalType.EMPLOYMENT: "#FF9800",
            GoalType.PAPER: "#2196F3",
            GoalType.SCHOLARSHIP: "#FFEB3B",
            GoalType.PROJECT: "#4CAF50",
            GoalType.OTHER: "#607D8B"
        }
        return color_map.get(self.goal_type, "#607D8B")
