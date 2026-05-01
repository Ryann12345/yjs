from typing import List, Dict, Optional
from datetime import date, timedelta
from collections import defaultdict

from models import Task, TaskStatus, Goal, GoalStatus


class ReminderManager:
    def __init__(self, default_reminder_days: int = 3):
        self.default_reminder_days = default_reminder_days
        self.reminder_levels = {
            "urgent": 1,
            "warning": 3,
            "info": 7
        }

    def get_urgent_reminders(self, tasks: List[Task]) -> List[Task]:
        urgent_tasks = []
        today = date.today()

        for task in tasks:
            if task.status in [TaskStatus.COMPLETED, TaskStatus.OVERDUE]:
                continue

            if task.end_date:
                days_remaining = (task.end_date - today).days
                if days_remaining <= self.reminder_levels["urgent"] and days_remaining >= 0:
                    urgent_tasks.append(task)

        return urgent_tasks

    def get_warning_reminders(self, tasks: List[Task]) -> List[Task]:
        warning_tasks = []
        today = date.today()

        for task in tasks:
            if task.status in [TaskStatus.COMPLETED, TaskStatus.OVERDUE]:
                continue

            if task.end_date:
                days_remaining = (task.end_date - today).days
                if self.reminder_levels["urgent"] < days_remaining <= self.reminder_levels["warning"]:
                    warning_tasks.append(task)

        return warning_tasks

    def get_info_reminders(self, tasks: List[Task]) -> List[Task]:
        info_tasks = []
        today = date.today()

        for task in tasks:
            if task.status in [TaskStatus.COMPLETED, TaskStatus.OVERDUE]:
                continue

            if task.end_date:
                days_remaining = (task.end_date - today).days
                if self.reminder_levels["warning"] < days_remaining <= self.reminder_levels["info"]:
                    info_tasks.append(task)

        return info_tasks

    def get_overdue_reminders(self, tasks: List[Task]) -> List[Task]:
        overdue_tasks = []
        today = date.today()

        for task in tasks:
            if task.status == TaskStatus.COMPLETED:
                continue

            if task.end_date:
                days_remaining = (task.end_date - today).days
                if days_remaining < 0:
                    overdue_tasks.append(task)

        return overdue_tasks

    def get_all_reminders(self, tasks: List[Task]) -> Dict[str, List[Task]]:
        return {
            "overdue": self.get_overdue_reminders(tasks),
            "urgent": self.get_urgent_reminders(tasks),
            "warning": self.get_warning_reminders(tasks),
            "info": self.get_info_reminders(tasks)
        }

    def get_goal_reminders(self, goals: List[Goal]) -> List[Dict]:
        goal_reminders = []
        today = date.today()

        for goal in goals:
            if goal.status in [GoalStatus.ACHIEVED, GoalStatus.ABANDONED]:
                continue

            if goal.target_date:
                days_remaining = (goal.target_date - today).days
                if days_remaining <= self.reminder_levels["info"] and days_remaining >= 0:
                    level = "info"
                    if days_remaining <= self.reminder_levels["urgent"]:
                        level = "urgent"
                    elif days_remaining <= self.reminder_levels["warning"]:
                        level = "warning"

                    goal_reminders.append({
                        "goal": goal,
                        "level": level,
                        "days_remaining": days_remaining
                    })

        return goal_reminders

    def format_reminder_message(self, task: Task) -> str:
        days_remaining = task.get_days_until_deadline()
        if days_remaining is None:
            return f"【{task.task_type.value}】{task.title} - 未设置截止日期"

        if days_remaining < 0:
            return f"【逾期】{task.task_type.value}：{task.title} 已逾期 {abs(days_remaining)} 天"
        elif days_remaining == 0:
            return f"【紧急】{task.task_type.value}：{task.title} 今天截止！"
        elif days_remaining == 1:
            return f"【紧急】{task.task_type.value}：{task.title} 明天截止！"
        else:
            return f"【提醒】{task.task_type.value}：{task.title} 还有 {days_remaining} 天截止"

    def get_daily_reminder_summary(self, tasks: List[Task], goals: List[Goal] = None) -> str:
        all_reminders = self.get_all_reminders(tasks)

        lines = ["=== 今日提醒 ===\n"]

        if all_reminders["overdue"]:
            lines.append(f"🚨 逾期任务 ({len(all_reminders['overdue'])} 项)：")
            for task in all_reminders["overdue"]:
                lines.append(f"   - {self.format_reminder_message(task)}")
            lines.append("")

        if all_reminders["urgent"]:
            lines.append(f"⚡ 紧急任务 ({len(all_reminders['urgent'])} 项)：")
            for task in all_reminders["urgent"]:
                lines.append(f"   - {self.format_reminder_message(task)}")
            lines.append("")

        if all_reminders["warning"]:
            lines.append(f"⚠️ 即将截止 ({len(all_reminders['warning'])} 项)：")
            for task in all_reminders["warning"]:
                lines.append(f"   - {self.format_reminder_message(task)}")
            lines.append("")

        if all_reminders["info"]:
            lines.append(f"📋 近期任务 ({len(all_reminders['info'])} 项)：")
            for task in all_reminders["info"]:
                lines.append(f"   - {self.format_reminder_message(task)}")
            lines.append("")

        if goals:
            goal_reminders = self.get_goal_reminders(goals)
            if goal_reminders:
                lines.append(f"🎯 目标提醒 ({len(goal_reminders)} 项)：")
                for gr in goal_reminders:
                    goal = gr["goal"]
                    lines.append(f"   - 【{goal.goal_type.value}】{goal.name} (剩余 {gr['days_remaining']} 天，进度 {goal.progress:.0f}%)")

        if len(lines) == 1:
            lines.append("🎉 今日无需要特别关注的任务和目标！")

        return "\n".join(lines)

    def get_reminder_count(self, tasks: List[Task]) -> Dict[str, int]:
        reminders = self.get_all_reminders(tasks)
        return {
            "overdue": len(reminders["overdue"]),
            "urgent": len(reminders["urgent"]),
            "warning": len(reminders["warning"]),
            "info": len(reminders["info"])
        }
