from typing import Optional
from datetime import date
import json
import os
from pathlib import Path

from models import UserInfo, Task, TaskType, TaskStatus, Goal, GoalType, GoalStatus, Priority
from storage import DataManager


class FileManager:
    @staticmethod
    def export_to_json(data_manager: DataManager, file_path: str) -> bool:
        try:
            export_data = {
                "export_date": date.today().isoformat(),
                "user_info": None,
                "tasks": [],
                "goals": []
            }

            user_info = data_manager.get_user_info()
            if user_info:
                export_data["user_info"] = user_info.to_dict()

            for task in data_manager.get_all_tasks():
                export_data["tasks"].append(task.to_dict())

            for goal in data_manager.get_all_goals():
                export_data["goals"].append(goal.to_dict())

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            print(f"导出数据时出错: {e}")
            return False

    @staticmethod
    def import_from_json(data_manager: DataManager, file_path: str) -> bool:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)

            if "user_info" in import_data and import_data["user_info"]:
                user_info = UserInfo.from_dict(import_data["user_info"])
                data_manager.save_user_info(user_info)

            if "tasks" in import_data:
                for task_dict in import_data["tasks"]:
                    task = Task.from_dict(task_dict)
                    existing_task = data_manager.get_task(task.id)
                    if existing_task:
                        data_manager.update_task(task)
                    else:
                        data_manager.add_task(task)

            if "goals" in import_data:
                for goal_dict in import_data["goals"]:
                    goal = Goal.from_dict(goal_dict)
                    existing_goal = data_manager.get_goal(goal.id)
                    if existing_goal:
                        data_manager.update_goal(goal)
                    else:
                        data_manager.add_goal(goal)

            return True
        except Exception as e:
            print(f"导入数据时出错: {e}")
            return False
