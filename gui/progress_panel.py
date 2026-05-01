import tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from typing import Dict, Optional

from models import Task, TaskType, TaskStatus, Goal, GoalStatus
from gui.styles import Colors, Fonts, Spacing, Styles
from logic import ProgressCalculator


class ProgressPanel(tk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.progress_calculator = ProgressCalculator()
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(Spacing.MD, Spacing.SM), padx=Spacing.XL)

        title_label = tk.Label(
            header_frame,
            text="进度概览",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W)

        self.progress_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.progress_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.MD, pady=Spacing.SM)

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
        main_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.SM, pady=Spacing.SM)

        self._create_overall_progress(main_frame, overall["overall"])

        separator1 = ttk.Separator(main_frame, orient=tk.HORIZONTAL)
        separator1.pack(fill=tk.X, pady=Spacing.MD)

        self._create_task_stats(main_frame, task_progress)

        separator2 = ttk.Separator(main_frame, orient=tk.HORIZONTAL)
        separator2.pack(fill=tk.X, pady=Spacing.MD)

        self._create_goal_stats(main_frame, goal_progress)

    def _create_overall_progress(self, parent, overall_progress: float):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X, pady=(0, Spacing.SM))

        header = tk.Frame(frame, bg=Colors.BG_CARD)
        header.pack(fill=tk.X)

        title_label = tk.Label(
            header,
            text="整体进度",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        value_label = tk.Label(
            header,
            text=f"{overall_progress:.1f}%",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H3, Fonts.WEIGHT_BOLD),
            fg=Colors.get_progress_color(overall_progress),
            bg=Colors.BG_CARD
        )
        value_label.pack(side=tk.RIGHT)

        bar_container = tk.Frame(frame, bg=Colors.BG_CARD)
        bar_container.pack(fill=tk.X, pady=(Spacing.SM, 0))

        bar_bg = tk.Frame(bar_container, bg=Colors.BORDER_COLOR, height=16)
        bar_bg.pack(fill=tk.X)

        bar_color = Colors.get_progress_color(overall_progress)
        bar = tk.Frame(bar_bg, bg=bar_color, height=16)
        bar.place(x=0, y=0, relwidth=overall_progress/100, height=16)

    def _create_task_stats(self, parent, task_progress: Dict):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        header = tk.Frame(frame, bg=Colors.BG_CARD)
        header.pack(fill=tk.X, pady=(0, Spacing.SM))

        header_left = tk.Frame(header, bg=Colors.BG_CARD)
        header_left.pack(side=tk.LEFT)

        icon_label = tk.Label(
            header_left,
            text="📋",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.XS))

        title_label = tk.Label(
            header_left,
            text="任务统计",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        total_count = task_progress.get("total_count", 0)
        completed_count = task_progress.get("completed_count", 0)
        in_progress_count = task_progress.get("in_progress_count", 0)
        overdue_count = task_progress.get("overdue_count", 0)
        pending_count = task_progress.get("pending_count", 0)

        stats_row = tk.Frame(frame, bg=Colors.BG_CARD)
        stats_row.pack(fill=tk.X)

        stats = [
            ("总计", total_count, Colors.TEXT_PRIMARY),
            ("已完成", completed_count, Colors.ACCENT_SUCCESS),
            ("进行中", in_progress_count, Colors.ACCENT_WARNING),
            ("已逾期", overdue_count, Colors.ACCENT_DANGER),
        ]

        for label_text, count, color in stats:
            stat_card = tk.Frame(stats_row, bg=Colors.BG_CARD)
            stat_card.pack(side=tk.LEFT, expand=True, fill=tk.X)
            stat_card.configure(highlightbackground=Colors.BORDER_LIGHT, highlightthickness=1)

            inner_frame = tk.Frame(stat_card, bg=Colors.BG_CARD)
            inner_frame.pack(padx=Spacing.SM, pady=Spacing.SM)

            count_label = tk.Label(
                inner_frame,
                text=str(count),
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H2, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=Colors.BG_CARD
            )
            count_label.pack()

            text_label = tk.Label(
                inner_frame,
                text=label_text,
                font=(Fonts.FAMILY, Fonts.SIZE_TINY),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            text_label.pack()

    def _create_goal_stats(self, parent, goal_progress: Dict):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        header = tk.Frame(frame, bg=Colors.BG_CARD)
        header.pack(fill=tk.X, pady=(0, Spacing.SM))

        header_left = tk.Frame(header, bg=Colors.BG_CARD)
        header_left.pack(side=tk.LEFT)

        icon_label = tk.Label(
            header_left,
            text="🎯",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.XS))

        title_label = tk.Label(
            header_left,
            text="目标统计",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_SUCCESS,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        active_count = goal_progress.get("active_count", 0)
        avg_progress = goal_progress.get("average", 0)

        stats_row = tk.Frame(frame, bg=Colors.BG_CARD)
        stats_row.pack(fill=tk.X)

        stats = [
            ("活跃目标", active_count, Colors.TEXT_PRIMARY),
            ("平均进度", f"{avg_progress:.0f}%", Colors.get_progress_color(avg_progress)),
        ]

        for label_text, count, color in stats:
            stat_card = tk.Frame(stats_row, bg=Colors.BG_CARD)
            stat_card.pack(side=tk.LEFT, expand=True, fill=tk.X)
            stat_card.configure(highlightbackground=Colors.BORDER_LIGHT, highlightthickness=1)

            inner_frame = tk.Frame(stat_card, bg=Colors.BG_CARD)
            inner_frame.pack(padx=Spacing.SM, pady=Spacing.SM)

            count_label = tk.Label(
                inner_frame,
                text=str(count),
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H2, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=Colors.BG_CARD
            )
            count_label.pack()

            text_label = tk.Label(
                inner_frame,
                text=label_text,
                font=(Fonts.FAMILY, Fonts.SIZE_TINY),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            text_label.pack()
