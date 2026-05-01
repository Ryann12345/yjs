import tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from typing import Dict, Optional

from models import Task, TaskType, TaskStatus, Goal, GoalStatus
from gui.styles import Colors, Fonts, Styles
from logic import ProgressCalculator


class ProgressPanel(tk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.progress_calculator = ProgressCalculator()
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(10, 5), padx=15)

        title_label = tk.Label(
            header_frame,
            text="进度概览",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        self.progress_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.progress_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.refresh()

    def refresh(self):
        for widget in self.progress_container.winfo_children():
            widget.destroy()

        tasks = self.data_manager.get_all_tasks()
        goals = self.data_manager.get_all_goals()

        overall = self.progress_calculator.calculate_overall_progress(tasks, goals)
        task_progress = overall["task_progress"]
        goal_progress = overall["goal_progress"]

        main_frame = tk.Frame(self.progress_container, bg=Colors.BG_CARD)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        overall_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        overall_frame.pack(fill=tk.X, pady=(0, 20))

        self._create_overall_progress(overall_frame, overall["overall"])

        stats_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        stats_frame.pack(fill=tk.X, pady=(0, 20))

        self._create_task_stats(stats_frame, task_progress)

        if goals:
            goals_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
            goals_frame.pack(fill=tk.X)

            self._create_goal_stats(goals_frame, goal_progress, len(goals))

    def _create_overall_progress(self, parent, overall_progress: float):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        label_frame = tk.Frame(frame, bg=Colors.BG_CARD)
        label_frame.pack(fill=tk.X)

        tk.Label(
            label_frame,
            text="整体进度",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        ).pack(side=tk.LEFT)

        tk.Label(
            label_frame,
            text=f"{overall_progress:.1f}%",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.get_progress_color(overall_progress),
            bg=Colors.BG_CARD
        ).pack(side=tk.RIGHT)

        bar_bg = tk.Frame(frame, bg=Colors.BORDER_COLOR, height=15)
        bar_bg.pack(fill=tk.X, pady=(10, 0))

        bar_color = Colors.get_progress_color(overall_progress)
        bar = tk.Frame(bar_bg, bg=bar_color, height=15)
        bar.place(x=0, y=0, relwidth=overall_progress/100, height=15)

    def _create_task_stats(self, parent, task_progress: Dict):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        tk.Label(
            frame,
            text="任务统计",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        ).pack(anchor=tk.W, pady=(0, 10))

        stats_row = tk.Frame(frame, bg=Colors.BG_CARD)
        stats_row.pack(fill=tk.X)

        total_count = task_progress.get("total_count", 0)
        completed_count = task_progress.get("completed_count", 0)
        in_progress_count = task_progress.get("in_progress_count", 0)
        overdue_count = task_progress.get("overdue_count", 0)

        stats = [
            ("总计", total_count, Colors.TEXT_PRIMARY),
            ("已完成", completed_count, Colors.ACCENT_SUCCESS),
            ("进行中", in_progress_count, Colors.ACCENT_WARNING),
            ("已逾期", overdue_count, Colors.ACCENT_DANGER)
        ]

        for label_text, count, color in stats:
            stat_frame = tk.Frame(stats_row, bg=Colors.BG_CARD)
            stat_frame.pack(side=tk.LEFT, expand=True)

            count_label = tk.Label(
                stat_frame,
                text=str(count),
                font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=Colors.BG_CARD
            )
            count_label.pack()

            text_label = tk.Label(
                stat_frame,
                text=label_text,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            text_label.pack()

    def _create_goal_stats(self, parent, goal_progress: Dict, total_goals: int):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        tk.Label(
            frame,
            text="目标统计",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        ).pack(anchor=tk.W, pady=(0, 10))

        stats_row = tk.Frame(frame, bg=Colors.BG_CARD)
        stats_row.pack(fill=tk.X)

        active_count = goal_progress.get("active_count", 0)
        avg_progress = goal_progress.get("average", 0)

        stats = [
            ("活跃目标", active_count, Colors.TEXT_PRIMARY),
            ("平均进度", f"{avg_progress:.0f}%", Colors.get_progress_color(avg_progress))
        ]

        for label_text, count, color in stats:
            stat_frame = tk.Frame(stats_row, bg=Colors.BG_CARD)
            stat_frame.pack(side=tk.LEFT, expand=True)

            count_label = tk.Label(
                stat_frame,
                text=str(count),
                font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=Colors.BG_CARD
            )
            count_label.pack()

            text_label = tk.Label(
                stat_frame,
                text=label_text,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            text_label.pack()
