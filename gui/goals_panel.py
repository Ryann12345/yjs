import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from typing import List, Optional

from models import Goal, GoalStatus, GoalType
from gui.styles import Colors, Fonts, Styles


class GoalsPanel(tk.Frame):
    def __init__(self, parent, data_manager, on_goal_click=None):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.on_goal_click = on_goal_click
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(10, 5), padx=15)

        title_label = tk.Label(
            header_frame,
            text="长期目标",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        active_goals = self.data_manager.get_active_goals()
        count_label = tk.Label(
            header_frame,
            text=f"共 {len(active_goals)} 个活跃目标",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        count_label.pack(side=tk.RIGHT)

        self.goals_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.goals_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.refresh()

    def refresh(self):
        for widget in self.goals_container.winfo_children():
            widget.destroy()

        all_goals = self.data_manager.get_all_goals()
        active_goals = self.data_manager.get_active_goals()

        if not all_goals:
            empty_label = tk.Label(
                self.goals_container,
                text="🎯 还没有设定长期目标\n设定目标让规划更有方向！",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD,
                justify=tk.CENTER
            )
            empty_label.pack(expand=True, pady=30)
            return

        canvas = tk.Canvas(self.goals_container, bg=Colors.BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.goals_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_CARD)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)

        scrollable_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        if active_goals:
            section_label = tk.Label(
                scrollable_frame,
                text="进行中",
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.TEXT_PRIMARY,
                bg=Colors.BG_CARD
            )
            section_label.pack(fill=tk.X, pady=(10, 5), padx=10)

            for goal in active_goals:
                self._create_goal_card(scrollable_frame, goal)

        completed_goals = [g for g in all_goals if g.status == GoalStatus.ACHIEVED]
        if completed_goals:
            section_label = tk.Label(
                scrollable_frame,
                text="已达成",
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.ACCENT_SUCCESS,
                bg=Colors.BG_CARD
            )
            section_label.pack(fill=tk.X, pady=(15, 5), padx=10)

            for goal in completed_goals:
                self._create_goal_card(scrollable_frame, goal, is_completed=True)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_goal_card(self, parent, goal: Goal, is_completed: bool = False):
        card_bg = Colors.BG_CARD
        card_frame = tk.Frame(parent, bg=card_bg, relief=tk.FLAT, bd=1)
        card_frame.pack(fill=tk.X, pady=5, padx=5)

        header_frame = tk.Frame(card_frame, bg=card_bg)
        header_frame.pack(fill=tk.X, padx=15, pady=(15, 5))

        type_color = goal.get_type_color()
        color_indicator = tk.Frame(header_frame, bg=type_color, width=4, height=20)
        color_indicator.pack(side=tk.LEFT, padx=(0, 10))

        name_text = goal.name
        if is_completed:
            name_fg = Colors.TEXT_SECONDARY
        else:
            name_fg = Colors.TEXT_PRIMARY

        name_label = tk.Label(
            header_frame,
            text=name_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=name_fg,
            bg=card_bg
        )
        name_label.pack(side=tk.LEFT)

        type_label = tk.Label(
            header_frame,
            text=f"【{goal.goal_type.value}】",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=type_color,
            bg=card_bg
        )
        type_label.pack(side=tk.LEFT, padx=(10, 0))

        if self.on_goal_click and not is_completed:
            edit_btn = tk.Button(
                header_frame,
                text="编辑",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.ACCENT_PRIMARY,
                bg=card_bg,
                relief=tk.FLAT,
                cursor="hand2",
                command=lambda g=goal: self.on_goal_click(g)
            )
            edit_btn.pack(side=tk.RIGHT)

        progress_frame = tk.Frame(card_frame, bg=card_bg)
        progress_frame.pack(fill=tk.X, padx=15, pady=10)

        progress_bar_bg = tk.Frame(progress_frame, bg=Colors.BORDER_COLOR, height=10)
        progress_bar_bg.pack(fill=tk.X)

        progress_width = int(goal.progress)
        progress_color = Colors.get_progress_color(goal.progress)
        
        progress_bar_container = tk.Frame(progress_bar_bg, bg=card_bg)
        progress_bar_container.place(x=0, y=0, relwidth=1, height=10)

        progress_bar = tk.Frame(progress_bar_container, bg=progress_color, height=10)
        progress_bar.place(x=0, y=0, relwidth=goal.progress/100, height=10)

        progress_text_frame = tk.Frame(progress_frame, bg=card_bg)
        progress_text_frame.pack(fill=tk.X, pady=(5, 0))

        progress_label = tk.Label(
            progress_text_frame,
            text=f"进度: {goal.progress:.0f}%",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=progress_color,
            bg=card_bg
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
                    bg=card_bg
                )
                date_label.pack(side=tk.RIGHT)
