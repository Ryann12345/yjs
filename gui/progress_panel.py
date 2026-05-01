import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, List, Tuple
from datetime import date, timedelta

from gui.styles import Colors, Fonts, Spacing, Styles
from models import Goal, GoalStatus, Task, TaskStatus


class ProgressPanel(tk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(Spacing.XL, Spacing.LG), padx=Spacing.XXL)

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
            text="进度统计",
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

        all_goals = self.data_manager.get_all_goals()
        all_tasks = self.data_manager.get_all_tasks()

        total_goals = len(all_goals)
        active_goals = len(self.data_manager.get_active_goals())
        completed_goals = len([g for g in all_goals if g.status == GoalStatus.ACHIEVED])
        goal_completion_rate = self.data_manager.get_goals_progress()

        total_tasks = len(all_tasks)
        pending_tasks = len([t for t in all_tasks if t.status == TaskStatus.PENDING])
        in_progress_tasks = len([t for t in all_tasks if t.status == TaskStatus.IN_PROGRESS])
        completed_tasks = len([t for t in all_tasks if t.status == TaskStatus.COMPLETED])
        overdue_tasks = len([t for t in all_tasks if t.status == TaskStatus.OVERDUE])
        task_completion_rate = self.data_manager.get_overall_progress()

        stats_frame = tk.Frame(self.progress_container, bg=Colors.BG_CARD)
        stats_frame.pack(fill=tk.X, pady=(0, Spacing.LG))

        goal_stats_bg = tk.Frame(stats_frame, bg=Colors.BG_CARD_LIGHT)
        goal_stats_bg.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, Spacing.SM), pady=(0, Spacing.SM))

        goal_stats_frame = tk.Frame(goal_stats_bg, bg=Colors.BG_CARD_LIGHT)
        goal_stats_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.XXL, pady=Spacing.XXL)

        goal_title_frame = tk.Frame(goal_stats_frame, bg=Colors.BG_CARD_LIGHT)
        goal_title_frame.pack(fill=tk.X)

        goal_icon = tk.Label(
            goal_title_frame,
            text="🎯",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD_LIGHT
        )
        goal_icon.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        goal_section_label = tk.Label(
            goal_title_frame,
            text="目标统计",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_PRIMARY,
            bg=Colors.BG_CARD_LIGHT
        )
        goal_section_label.pack(side=tk.LEFT)

        goal_grid = tk.Frame(goal_stats_frame, bg=Colors.BG_CARD_LIGHT)
        goal_grid.pack(fill=tk.X, pady=(Spacing.MD, 0))

        goal_numbers = [
            (f"{active_goals}", "活跃目标", Colors.ACCENT_PRIMARY),
            (f"{completed_goals}", "已达成", Colors.ACCENT_SUCCESS),
            (f"{goal_completion_rate:.0f}%", "完成率", Colors.ACCENT_WARNING),
        ]

        for i, (value, label, color) in enumerate(goal_numbers):
            stat_frame = tk.Frame(goal_grid, bg=Colors.BG_CARD_LIGHT)
            stat_frame.grid(row=0, column=i, sticky="nsew", padx=(0, Spacing.XXL if i < len(goal_numbers)-1 else 0))

            value_label = tk.Label(
                stat_frame,
                text=value,
                font=(Fonts.FAMILY, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=Colors.BG_CARD_LIGHT
            )
            value_label.pack(anchor=tk.W)

            desc_label = tk.Label(
                stat_frame,
                text=label,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD_LIGHT
            )
            desc_label.pack(anchor=tk.W)

        for i in range(len(goal_numbers)):
            goal_grid.columnconfigure(i, weight=1)

        task_stats_bg = tk.Frame(stats_frame, bg=Colors.BG_CARD_LIGHT)
        task_stats_bg.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(Spacing.SM, 0), pady=(0, Spacing.SM))

        task_stats_frame = tk.Frame(task_stats_bg, bg=Colors.BG_CARD_LIGHT)
        task_stats_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.XXL, pady=Spacing.XXL)

        task_title_frame = tk.Frame(task_stats_frame, bg=Colors.BG_CARD_LIGHT)
        task_title_frame.pack(fill=tk.X)

        task_icon = tk.Label(
            task_title_frame,
            text="📋",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD_LIGHT
        )
        task_icon.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        task_section_label = tk.Label(
            task_title_frame,
            text="任务统计",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_SUCCESS,
            bg=Colors.BG_CARD_LIGHT
        )
        task_section_label.pack(side=tk.LEFT)

        task_grid = tk.Frame(task_stats_frame, bg=Colors.BG_CARD_LIGHT)
        task_grid.pack(fill=tk.X, pady=(Spacing.MD, 0))

        task_numbers = [
            (f"{in_progress_tasks + pending_tasks}", "待完成", Colors.ACCENT_WARNING),
            (f"{completed_tasks}", "已完成", Colors.ACCENT_SUCCESS),
            (f"{task_completion_rate:.0f}%", "完成率", Colors.ACCENT_PRIMARY),
        ]

        for i, (value, label, color) in enumerate(task_numbers):
            stat_frame = tk.Frame(task_grid, bg=Colors.BG_CARD_LIGHT)
            stat_frame.grid(row=0, column=i, sticky="nsew", padx=(0, Spacing.XXL if i < len(task_numbers)-1 else 0))

            value_label = tk.Label(
                stat_frame,
                text=value,
                font=(Fonts.FAMILY, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
                fg=color,
                bg=Colors.BG_CARD_LIGHT
            )
            value_label.pack(anchor=tk.W)

            desc_label = tk.Label(
                stat_frame,
                text=label,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD_LIGHT
            )
            desc_label.pack(anchor=tk.W)

        for i in range(len(task_numbers)):
            task_grid.columnconfigure(i, weight=1)

        if overdue_tasks > 0:
            alert_frame = tk.Frame(self.progress_container, bg="#fef2f2")
            alert_frame.pack(fill=tk.X, pady=Spacing.SM)
            alert_frame.configure(highlightbackground=Colors.ACCENT_DANGER, highlightthickness=1)

            alert_label = tk.Label(
                alert_frame,
                text=f"⚠️ 有 {overdue_tasks} 个任务已逾期，请尽快处理",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                fg="#991b1b",
                bg="#fef2f2",
                padx=Spacing.LG,
                pady=Spacing.MD
            )
            alert_label.pack(fill=tk.X)

        if active_goals > 0:
            goal_progress_frame = tk.Frame(self.progress_container, bg=Colors.BG_CARD)
            goal_progress_frame.pack(fill=tk.X, pady=Spacing.MD)

            section_header = tk.Frame(goal_progress_frame, bg=Colors.BG_CARD)
            section_header.pack(fill=tk.X, pady=(0, Spacing.SM))

            section_icon = tk.Label(
                section_header,
                text="📌",
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
                bg=Colors.BG_CARD
            )
            section_icon.pack(side=tk.LEFT, padx=(0, Spacing.SM))

            section_label = tk.Label(
                section_header,
                text="活跃目标进度",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.TEXT_PRIMARY,
                bg=Colors.BG_CARD
            )
            section_label.pack(side=tk.LEFT)

            for goal in self.data_manager.get_active_goals():
                goal_card = tk.Frame(goal_progress_frame, bg=Colors.BG_CARD)
                goal_card.pack(fill=tk.X, pady=Spacing.SM)
                goal_card.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

                goal_inner = tk.Frame(goal_card, bg=Colors.BG_CARD)
                goal_inner.pack(fill=tk.X, padx=Spacing.XL, pady=Spacing.LG)

                goal_name_label = tk.Label(
                    goal_inner,
                    text=goal.name,
                    font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_SEMIBOLD),
                    fg=Colors.TEXT_PRIMARY,
                    bg=Colors.BG_CARD
                )
                goal_name_label.pack(anchor=tk.W)

                progress_bg = tk.Frame(goal_inner, bg=Colors.BG_CARD_LIGHT, height=10)
                progress_bg.pack(fill=tk.X, pady=(Spacing.SM, 0))

                progress_color = Colors.get_progress_color(goal.progress)
                progress_bar = tk.Frame(progress_bg, bg=progress_color, height=10)
                progress_bar.place(x=0, y=0, relwidth=goal.progress/100, height=10)

                progress_text_frame = tk.Frame(goal_inner, bg=Colors.BG_CARD)
                progress_text_frame.pack(fill=tk.X, pady=(Spacing.XS, 0))

                progress_label = tk.Label(
                    progress_text_frame,
                    text=f"{goal.progress:.0f}%",
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                    fg=progress_color,
                    bg=Colors.BG_CARD
                )
                progress_label.pack(side=tk.LEFT)

                if goal.target_date:
                    days_remaining = goal.get_days_remaining()
                    if days_remaining is not None:
                        if days_remaining < 0:
                            date_text = f"已逾期 {abs(days_remaining)} 天"
                            date_fg = Colors.ACCENT_DANGER
                        elif days_remaining == 0:
                            date_text = "今天截止"
                            date_fg = Colors.ACCENT_WARNING
                        else:
                            date_text = f"剩余 {days_remaining} 天"
                            date_fg = Colors.TEXT_SECONDARY

                        date_label = tk.Label(
                            progress_text_frame,
                            text=date_text,
                            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                            fg=date_fg,
                            bg=Colors.BG_CARD
                        )
                        date_label.pack(side=tk.RIGHT)
