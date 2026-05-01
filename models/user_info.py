from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List
from enum import Enum


class TargetType(Enum):
    PHD = "读博"
    EMPLOYMENT = "就业"
    PAPER = "发论文"
    OTHER = "其他"


@dataclass
class UserInfo:
    name: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    research_direction: Optional[str] = None
    target: Optional[TargetType] = None
    custom_target: Optional[str] = None
    created_date: date = field(default_factory=date.today)
    updated_date: date = field(default_factory=date.today)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "major": self.major,
            "grade": self.grade,
            "research_direction": self.research_direction,
            "target": self.target.value if self.target else None,
            "custom_target": self.custom_target,
            "created_date": self.created_date.isoformat(),
            "updated_date": self.updated_date.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'UserInfo':
        target = None
        if data.get("target"):
            for t in TargetType:
                if t.value == data["target"]:
                    target = t
                    break

        return cls(
            name=data.get("name"),
            major=data.get("major"),
            grade=data.get("grade"),
            research_direction=data.get("research_direction"),
            target=target,
            custom_target=data.get("custom_target"),
            created_date=date.fromisoformat(data["created_date"]) if data.get("created_date") else date.today(),
            updated_date=date.fromisoformat(data["updated_date"]) if data.get("updated_date") else date.today()
        )

    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_date = date.today()
