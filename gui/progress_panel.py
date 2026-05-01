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
        header_frame.pack(fill=tk.X, pady=(Spacing.XL, Spacing.SM), padx=Spacing.XXL)

        title_frame = tk.Frame(header_frame, bg=Colors.BG_CARD)
        title_frame.pack()

        icon_label = tk.Label(
            title_frame,
            text="📊",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        title_label = tk.Label(
            title_frame,
            text="进度概览",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        self.progress_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.progress_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.XL, pady=Spacing.SM)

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

        separator1 = tk.Frame(main_frame, bg=Colors.BORDER_COLOR, height=1)
        separator1.pack(fill=tk.X, pady=Spacing.LG)

        self._create_task_stats(main_frame, task_progress)

        separator2 = tk.Frame(main_frame, bg=Colors.BORDER_COLOR, height=1)
        separator2.pack(fill=tk.X, pady=Spacing.LG)

        self._create_goal_stats(main_frame, goal_progress)

    def _create_overall_progress(self, parent, overall_progress: float):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        header = tk.Frame(frame, bg=Colors.BG_CARD)
        header.pack(fill=tk.X, pady=(0, Spacing.SM))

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
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H2, Fonts.WEIGHT_BOLD),
            fg=Colors.get_progress_color(overall_progress),
            bg=Colors.BG_CARD
        )
        value_label.pack(side=tk.RIGHT)

        bar_container = tk.Frame(frame, bg=Colors.BG_CARD)
        bar_container.pack(fill=tk.X)

        bar_bg = tk.Frame(bar_container, bg=Colors.BG_CARD_LIGHT, height=14)
        bar_bg.pack(fill=tk.X)

        bar_color = Colors.get_progress_color(overall_progress)
        bar = tk.Frame(bar_bg, bg=bar_color, height=14)
        bar.place(x=0, y=0, relwidth=overall_progress/100, height=14)

    def _create_task_stats(self, parent, task_progress: Dict):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        header = tk.Frame(frame, bg=Colors.BG_CARD)
        header.pack(fill=tk.X, pady=(0, Spacing.MD))

        header_left = tk.Frame(header, bg=Colors.BG_CARD)
        header_left.pack(side=tk.LEFT)

        icon_label = tk.Label(
            header_left,
            text="📋",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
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
            ("总计", total_count, Colors.TEXT_PRIMARY, Colors.BG_CARD_LIGHT),
            ("已完成", completed_count, Colors.ACCENT_SUCCESS, "#1a2f1f"),
            ("进行中", in_progress_count, Colors.ACCENT_WARNING, "#2d1f0a"),
            ("已逾期", overdue_count, Colors.ACCENT_DANGER, "#2d0a0a"),
        ]

        for i, (label_text, count, color, bg_color) in enumerate(stats):
            stat_card = tk.Frame(stats_row, bg=bg_color)
            stat_card.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0 if i == 0 else Spacing.XS, 0))

            inner_frame = tk.Frame(stat_card, bg=bg_color)
            inner_frame.pack(padx=Spacing.MD, pady=Spacing.MD)

            count_label = tk.Label(
                inner_frame,
                text=str(count),
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H3, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=bg_color
            )
            count_label.pack()

            text_label = tk.Label(
                inner_frame,
                text=label_text,
                font=(Fonts.FAMILY, Fonts.SIZE_TINY),
                fg=Colors.TEXT_SECONDARY,
                bg=bg_color
            )
            text_label.pack()

    def _create_goal_stats(self, parent, goal_progress: Dict):
        frame = tk.Frame(parent, bg=Colors.BG_CARD)
        frame.pack(fill=tk.X)

        header = tk.Frame(frame, bg=Colors.BG_CARD)
        header.pack(fill=tk.X, pady=(0, Spacing.MD))

        header_left = tk.Frame(header, bg=Colors.BG_CARD)
        header_left.pack(side=tk.LEFT)

        icon_label = tk.Label(
            header_left,
            text="🎯",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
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
            ("活跃目标", active_count, Colors.TEXT_PRIMARY, Colors.BG_CARD_LIGHT),
            ("平均进度", f"{avg_progress:.0f}%", Colors.get_progress_color(avg_progress), Colors.BG_CARD_LIGHT),
        ]

        for i, (label_text, count, color, bg_color) in enumerate(stats):
            stat_card = tk.Frame(stats_row, bg=bg_color)
            stat_card.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0 if i == 0 else Spacing.XS, 0))

            inner_frame = tk.Frame(stat_card, bg=bg_color)
            inner_frame.pack(padx=Spacing.MD, pady=Spacing.MD)

            count_label = tk.Label(
                inner_frame,
                text=str(count),
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_H3, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=bg_color
            )
            count_label.pack()

            text_label = tk.Label(
                inner_frame,
                text=label_text,
                font=(Fonts.FAMILY, Fonts.SIZE_TINY),
                fg=Colors.TEXT_SECONDARY,
                bg=bg_color
            )
            text_label.pack()
