import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import shutil
from datetime import datetime


class JsonStorage:
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            self.data_dir = Path(__file__).parent.parent / "data"
        else:
            self.data_dir = Path(data_dir)

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.files = {
            "user_info": self.data_dir / "user_info.json",
            "tasks": self.data_dir / "tasks.json",
            "goals": self.data_dir / "goals.json",
            "settings": self.data_dir / "settings.json"
        }
        self._ensure_files_exist()

    def _ensure_files_exist(self):
        default_data = {
            "user_info": None,
            "tasks": [],
            "goals": [],
            "settings": {
                "theme": "light",
                "reminder_enabled": True,
                "reminder_days_before": 3
            }
        }

        for name, file_path in self.files.items():
            if not file_path.exists():
                self._write_json(file_path, default_data[name])

    def _read_json(self, file_path: Path) -> Any:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return None

    def _write_json(self, file_path: Path, data: Any) -> bool:
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"写入文件失败: {e}")
            return False

    def _backup_file(self, file_path: Path):
        if file_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = file_path.parent / f"{file_path.stem}_backup_{timestamp}{file_path.suffix}"
            shutil.copy2(file_path, backup_path)

    def save_user_info(self, user_info_dict: dict) -> bool:
        return self._write_json(self.files["user_info"], user_info_dict)

    def load_user_info(self) -> Optional[dict]:
        return self._read_json(self.files["user_info"])

    def save_tasks(self, tasks_list: list) -> bool:
        return self._write_json(self.files["tasks"], tasks_list)

    def load_tasks(self) -> list:
        data = self._read_json(self.files["tasks"])
        return data if data else []

    def save_goals(self, goals_list: list) -> bool:
        return self._write_json(self.files["goals"], goals_list)

    def load_goals(self) -> list:
        data = self._read_json(self.files["goals"])
        return data if data else []

    def save_settings(self, settings_dict: dict) -> bool:
        return self._write_json(self.files["settings"], settings_dict)

    def load_settings(self) -> dict:
        data = self._read_json(self.files["settings"])
        return data if data else {}

    def backup_all(self):
        for file_path in self.files.values():
            self._backup_file(file_path)

    def clear_all_data(self):
        self._backup_file(self.files["user_info"])
        self._backup_file(self.files["tasks"])
        self._backup_file(self.files["goals"])
        
        self._write_json(self.files["user_info"], None)
        self._write_json(self.files["tasks"], [])
        self._write_json(self.files["goals"], [])
