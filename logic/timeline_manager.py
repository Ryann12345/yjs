from typing import List, Dict, Optional
from datetime import date, timedelta
from collections import defaultdict

from models import Task, TaskType, TaskStatus


class TimelineManager:
    def __init__(self):
        pass

    def get_timeline_by_date(self, tasks: List[Task], start_date: date = None, 
                              end_date: date = None) -> Dict[date, List[Task]]:
        if start_date is None:
            start_date = date.today() - timedelta(days=7)
        if end_date is None:
            end_date = date.today() + timedelta(days=90)

        timeline = defaultdict(list)

        for task in tasks:
            if task.end_date:
                task_date = task.end_date
                if start_date <= task_date <= end_date:
                    timeline[task_date].append(task)
            elif task.start_date:
                task_date = task.start_date
                if start_date <= task_date <= end_date:
                    timeline[task_date].append(task)

        return dict(sorted(timeline.items()))

    def get_timeline_by_type(self, tasks: List[Task]) -> Dict[TaskType, List[Task]]:
        timeline_by_type = defaultdict(list)
        for task in tasks:
            timeline_by_type[task.task_type].append(task)

        for task_type in timeline_by_type:
            timeline_by_type[task_type].sort(key=lambda t: t.start_date or t.end_date or date.max)

        return dict(timeline_by_type)

    def get_weekly_timeline(self, tasks: List[Task]) -> Dict[str, List[Task]]:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        weekly_timeline = defaultdict(list)
        day_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

        for task in tasks:
            if task.end_date:
                task_date = task.end_date
                if week_start <= task_date <= week_end:
                    day_index = task_date.weekday()
                    day_name = day_names[day_index]
                    weekly_timeline[day_name].append(task)
            elif task.start_date:
                task_date = task.start_date
                if week_start <= task_date <= week_end:
                    day_index = task_date.weekday()
                    day_name = day_names[day_index]
                    weekly_timeline[day_name].append(task)

        result = {}
        for day_name in day_names:
            result[day_name] = weekly_timeline.get(day_name, [])

        return result

    def get_monthly_timeline(self, tasks: List[Task], year: int = None, month: int = None) -> Dict[int, List[Task]]:
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month

        monthly_timeline = defaultdict(list)

        for task in tasks:
            task_date = task.end_date or task.start_date
            if task_date and task_date.year == year and task_date.month == month:
                monthly_timeline[task_date.day].append(task)

        return dict(sorted(monthly_timeline.items()))

    def get_combined_timeline(self, tasks: List[Task], goals: List = None) -> List[Dict]:
        combined_items = []

        for task in tasks:
            item = {
                "type": "task",
                "data": task,
                "date": task.end_date or task.start_date,
                "title": task.title,
                "category": task.task_type.value,
                "status": task.status.value,
                "color": task.get_type_color()
            }
            combined_items.append(item)

        if goals:
            for goal in goals:
                item = {
                    "type": "goal",
                    "data": goal,
                    "date": goal.target_date,
                    "title": goal.name,
                    "category": goal.goal_type.value,
                    "status": goal.status.value,
                    "color": goal.get_type_color()
                }
                combined_items.append(item)

        combined_items.sort(key=lambda x: x["date"] or date.max)

        return combined_items

    def format_timeline_for_display(self, tasks: List[Task]) -> str:
        if not tasks:
            return "暂无任务"

        lines = []
        for task in tasks:
            date_str = task.end_date.strftime("%Y-%m-%d") if task.end_date else "未设置"
            status_str = task.status.value
            type_str = task.task_type.value

            line = f"[{type_str}] {task.title} - {status_str} (截止: {date_str})"
            if task.is_urgent():
                line = "🚨 " + line
            lines.append(line)

        return "\n".join(lines)
