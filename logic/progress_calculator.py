from typing import List, Dict, Optional
from datetime import date, timedelta
from collections import defaultdict

from models import Task, TaskType, TaskStatus, Goal, GoalStatus, UserInfo, TargetType


class ProgressCalculator:
    def __init__(self):
        pass

    def calculate_task_progress(self, tasks: List[Task]) -> Dict[str, float]:
        total_tasks = len(tasks)
        if total_tasks == 0:
            return {
                "total": 0.0,
                "completed": 0.0,
                "in_progress": 0.0,
                "pending": 0.0,
                "overdue": 0.0
            }

        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        in_progress = sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)
        pending = sum(1 for t in tasks if t.status == TaskStatus.PENDING)
        overdue = sum(1 for t in tasks if t.status == TaskStatus.OVERDUE)

        return {
            "total": (completed / total_tasks) * 100 if total_tasks > 0 else 0.0,
            "completed": (completed / total_tasks) * 100,
            "in_progress": (in_progress / total_tasks) * 100,
            "pending": (pending / total_tasks) * 100,
            "overdue": (overdue / total_tasks) * 100,
            "total_count": total_tasks,
            "completed_count": completed,
            "in_progress_count": in_progress,
            "pending_count": pending,
            "overdue_count": overdue
        }

    def calculate_progress_by_type(self, tasks: List[Task]) -> Dict[TaskType, Dict]:
        tasks_by_type = defaultdict(list)
        for task in tasks:
            tasks_by_type[task.task_type].append(task)

        progress_by_type = {}
        for task_type, type_tasks in tasks_by_type.items():
            progress_by_type[task_type] = self.calculate_task_progress(type_tasks)

        return progress_by_type

    def calculate_goal_progress(self, goals: List[Goal]) -> Dict[str, float]:
        active_goals = [g for g in goals if g.status in [GoalStatus.NOT_STARTED, GoalStatus.IN_PROGRESS]]
        if not active_goals:
            return {
                "average": 0.0,
                "total": 0.0
            }

        total_progress = sum(g.progress for g in active_goals)
        average_progress = total_progress / len(active_goals)

        return {
            "average": average_progress,
            "total": total_progress,
            "active_count": len(active_goals)
        }

    def calculate_overall_progress(self, tasks: List[Task], goals: List[Goal]) -> Dict:
        task_progress = self.calculate_task_progress(tasks)
        goal_progress = self.calculate_goal_progress(goals)

        task_weight = 0.6
        goal_weight = 0.4

        overall = (task_progress["total"] * task_weight + 
                   goal_progress["average"] * goal_weight)

        return {
            "overall": overall,
            "task_progress": task_progress,
            "goal_progress": goal_progress
        }

    def calculate_weekly_progress(self, tasks: List[Task]) -> Dict:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        week_tasks = [
            t for t in tasks
            if t.start_date and t.start_date >= week_start and t.start_date <= week_end
        ]

        completed_this_week = [
            t for t in tasks
            if t.status == TaskStatus.COMPLETED
            and t.updated_date >= week_start
        ]

        return {
            "total_tasks_this_week": len(week_tasks),
            "completed_this_week": len(completed_this_week),
            "week_start": week_start.isoformat(),
            "week_end": week_end.isoformat()
        }

    def generate_progress_report(self, tasks: List[Task], goals: List[Goal], 
                                 user_info: UserInfo = None) -> str:
        overall = self.calculate_overall_progress(tasks, goals)
        task_progress = overall["task_progress"]
        goal_progress = overall["goal_progress"]

        lines = ["=" * 50]
        lines.append("进度报告")
        lines.append("=" * 50)

        if user_info:
            lines.append(f"\n用户信息:")
            lines.append(f"  专业: {user_info.major or '未设置'}")
            lines.append(f"  年级: {user_info.grade or '未设置'}")
            lines.append(f"  研究方向: {user_info.research_direction or '未设置'}")
            lines.append(f"  目标: {user_info.target.value if user_info.target else '未设置'}")

        lines.append(f"\n整体进度: {overall['overall']:.1f}%")

        lines.append(f"\n任务进度:")
        lines.append(f"  总计: {task_progress.get('total_count', 0)} 个任务")
        lines.append(f"  已完成: {task_progress.get('completed_count', 0)} ({task_progress['completed']:.1f}%)")
        lines.append(f"  进行中: {task_progress.get('in_progress_count', 0)} ({task_progress['in_progress']:.1f}%)")
        lines.append(f"  待开始: {task_progress.get('pending_count', 0)} ({task_progress['pending']:.1f}%)")
        lines.append(f"  已逾期: {task_progress.get('overdue_count', 0)} ({task_progress['overdue']:.1f}%)")

        lines.append(f"\n目标进度:")
        lines.append(f"  活跃目标: {goal_progress.get('active_count', 0)} 个")
        lines.append(f"  平均进度: {goal_progress['average']:.1f}%")

        lines.append(f"\n{'=' * 50}")

        return "\n".join(lines)

    def get_progress_color(self, progress: float) -> str:
        if progress >= 80:
            return "#4CAF50"
        elif progress >= 50:
            return "#FF9800"
        elif progress >= 30:
            return "#FFC107"
        else:
            return "#F44336"
