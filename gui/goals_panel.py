import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from typing import List, Optional, Callable

from models import Goal, GoalStatus, GoalType
from gui.styles import Colors, Fonts, Spacing, Styles


class GoalsPanel(tk.Frame):
    def __init__(self, parent, data_manager, on_goal_click: Callable[[Goal], None] = None,
                 on_goal_delete: Callable[[Goal], None] = None):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.on_goal_click = on_goal_click
        self.on_goal_delete = on_goal_delete
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(Spacing.MD, Spacing.SM), padx=Spacing.XL)

        left_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        left_header.pack(side=tk.LEFT)

        title_label = tk.Label(
            left_header,
            text="长期目标",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W)

        right_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        right_header.pack(side=tk.RIGHT)

        active_goals = self.data_manager.get_active_goals()
        count_label = tk.Label(
            right_header,
            text=f"共 {len(active_goals)} 个活跃目标",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        count_label.pack(anchor=tk.E)

        self.goals_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.goals_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.MD, pady=Spacing.SM)

        self.refresh()

    def refresh(self):
        for widget in self.goals_container.winfo_children():
            widget.destroy()

        all_goals = self.data_manager.get_all_goals()
        active_goals = self.data_manager.get_active_goals()

        if not all_goals:
            empty_frame = tk.Frame(self.goals_container, bg=Colors.BG_CARD)
            empty_frame.pack(expand=True, fill=tk.BOTH, pady=Spacing.XXXL)

            empty_icon = tk.Label(
                empty_frame,
                text="🎯",
                font=(Fonts.FAMILY, 48),
                bg=Colors.BG_CARD
            )
            empty_icon.pack()

            empty_title = tk.Label(
                empty_frame,
                text="还没有设定长期目标",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.TEXT_PRIMARY,
                bg=Colors.BG_CARD
            )
            empty_title.pack(pady=(Spacing.LG, Spacing.XS))

            empty_desc = tk.Label(
                empty_frame,
                text="点击「新建目标」按钮设定你的发展方向",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            empty_desc.pack()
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
            section_header = tk.Frame(scrollable_frame, bg=Colors.BG_CARD)
            section_header.pack(fill=tk.X, pady=(Spacing.MD, Spacing.SM), padx=Spacing.MD)
            
            section_icon = tk.Label(
                section_header,
                text="📌",
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
                bg=Colors.BG_CARD
            )
            section_icon.pack(side=tk.LEFT, padx=(0, Spacing.XS))

            section_label = tk.Label(
                section_header,
                text="进行中",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.TEXT_PRIMARY,
                bg=Colors.BG_CARD
            )
            section_label.pack(side=tk.LEFT)

            for goal in active_goals:
                self._create_goal_card(scrollable_frame, goal)

        completed_goals = [g for g in all_goals if g.status == GoalStatus.ACHIEVED]
        if completed_goals:
            section_header = tk.Frame(scrollable_frame, bg=Colors.BG_CARD)
            section_header.pack(fill=tk.X, pady=(Spacing.LG, Spacing.SM), padx=Spacing.MD)
            
            section_icon = tk.Label(
                section_header,
                text="✅",
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
                bg=Colors.BG_CARD
            )
            section_icon.pack(side=tk.LEFT, padx=(0, Spacing.XS))

            section_label = tk.Label(
                section_header,
                text="已达成",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.ACCENT_SUCCESS,
                bg=Colors.BG_CARD
            )
            section_label.pack(side=tk.LEFT)

            for goal in completed_goals:
                self._create_goal_card(scrollable_frame, goal, is_completed=True)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_goal_card(self, parent, goal: Goal, is_completed: bool = False):
        if is_completed:
            card_bg = "#f8f9fa"
        else:
            card_bg = Colors.BG_CARD

        card_frame = tk.Frame(parent, bg=card_bg)
        card_frame.pack(fill=tk.X, pady=Spacing.SM, padx=Spacing.MD)
        card_frame.configure(highlightbackground=Colors.BORDER_LIGHT, highlightthickness=1)

        header_frame = tk.Frame(card_frame, bg=card_bg)
        header_frame.pack(fill=tk.X, padx=Spacing.LG, pady=(Spacing.LG, Spacing.SM))

        left_header = tk.Frame(header_frame, bg=card_bg)
        left_header.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        type_color = goal.get_type_color()
        color_bar = tk.Frame(left_header, bg=type_color, width=4, height=24)
        color_bar.pack(side=tk.LEFT, padx=(0, Spacing.MD))

        title_text = goal.name
        if is_completed:
            title_fg = Colors.TEXT_SECONDARY
        else:
            title_fg = Colors.TEXT_PRIMARY

        name_frame = tk.Frame(left_header, bg=card_bg)
        name_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        name_label = tk.Label(
            name_frame,
            text=title_text,
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=title_fg,
            bg=card_bg,
            anchor=tk.W
        )
        name_label.pack(fill=tk.X)

        badges_frame = tk.Frame(name_frame, bg=card_bg)
        badges_frame.pack(fill=tk.X, pady=(Spacing.XS, 0))

        type_chip = tk.Frame(badges_frame, bg=type_color)
        type_chip.pack(side=tk.LEFT, padx=(0, Spacing.SM))
        type_label = tk.Label(
            type_chip,
            text=f" {goal.goal_type.value} ",
            font=(Fonts.FAMILY, Fonts.SIZE_TINY, Fonts.WEIGHT_SEMIBOLD),
            fg="#ffffff",
            bg=type_color,
            padx=Spacing.XS,
            pady=Spacing.XS
        )
        type_label.pack()

        if goal.priority == "高" and not is_completed:
            priority_chip = tk.Frame(badges_frame, bg=Colors.ACCENT_DANGER)
            priority_chip.pack(side=tk.LEFT, padx=(0, Spacing.SM))
            priority_label = tk.Label(
                priority_chip,
                text=" 高优先级 ",
                font=(Fonts.FAMILY, Fonts.SIZE_TINY, Fonts.WEIGHT_SEMIBOLD),
                fg="#ffffff",
                bg=Colors.ACCENT_DANGER,
                padx=Spacing.XS,
                pady=Spacing.XS
            )
            priority_label.pack()

        right_header = tk.Frame(header_frame, bg=card_bg)
        right_header.pack(side=tk.RIGHT)

        btn_frame = tk.Frame(right_header, bg=card_bg)
        btn_frame.pack()

        if self.on_goal_click and not is_completed:
            edit_btn = tk.Button(
                btn_frame,
                text="编辑",
                **Styles.get_text_button_style()
            )
            edit_btn.configure(bg=card_bg)
            edit_btn.configure(command=lambda g=goal: self.on_goal_click(g))
            edit_btn.pack(side=tk.RIGHT, padx=(Spacing.XS, 0))

        if self.on_goal_delete and not is_completed:
            delete_btn = tk.Button(
                btn_frame,
                text="删除",
                bg=card_bg,
                fg=Colors.ACCENT_DANGER,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                relief=tk.FLAT,
                bd=0,
                padx=8,
                pady=4,
                cursor="hand2",
                activebackground=Colors.BG_HOVER,
                command=lambda g=goal: self.on_goal_delete(g)
            )
            delete_btn.pack(side=tk.RIGHT)

        progress_frame = tk.Frame(card_frame, bg=card_bg)
        progress_frame.pack(fill=tk.X, padx=Spacing.LG, pady=(Spacing.SM, Spacing.LG))

        progress_bar_bg = tk.Frame(progress_frame, bg=Colors.BORDER_COLOR, height=12)
        progress_bar_bg.pack(fill=tk.X)

        progress_color = Colors.get_progress_color(goal.progress)
        
        progress_bar = tk.Frame(progress_bar_bg, bg=progress_color, height=12)
        progress_bar.place(x=0, y=0, relwidth=goal.progress/100, height=12)

        progress_text_frame = tk.Frame(progress_frame, bg=card_bg)
        progress_text_frame.pack(fill=tk.X, pady=(Spacing.SM, 0))

        progress_label = tk.Label(
            progress_text_frame,
            text=f"进度: {goal.progress:.0f}%",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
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
