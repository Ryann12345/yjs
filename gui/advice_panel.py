import tkinter as tk
from tkinter import ttk
from typing import Dict, List

from models import UserInfo, Task, Goal
from gui.styles import Colors, Fonts, Spacing, Styles
from logic import PlanAdvisor


class AdvicePanel(tk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.plan_advisor = PlanAdvisor()
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(Spacing.MD, Spacing.SM), padx=Spacing.XL)

        title_label = tk.Label(
            header_frame,
            text="规划建议",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W)

        self.advice_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.advice_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.MD, pady=Spacing.SM)

        self.refresh()

    def refresh(self):
        for widget in self.advice_container.winfo_children():
            widget.destroy()

        user_info = self.data_manager.get_user_info()
        tasks = self.data_manager.get_all_tasks()
        goals = self.data_manager.get_all_goals()

        advice_dict = self.plan_advisor.get_comprehensive_advice(user_info, tasks, goals)

        if not advice_dict:
            empty_frame = tk.Frame(self.advice_container, bg=Colors.BG_CARD)
            empty_frame.pack(expand=True, fill=tk.BOTH, pady=Spacing.XXXL)

            empty_icon = tk.Label(
                empty_frame,
                text="✅",
                font=(Fonts.FAMILY, 48),
                bg=Colors.BG_CARD
            )
            empty_icon.pack()

            empty_title = tk.Label(
                empty_frame,
                text="规划状态良好",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.ACCENT_SUCCESS,
                bg=Colors.BG_CARD
            )
            empty_title.pack(pady=(Spacing.LG, Spacing.XS))

            empty_desc = tk.Label(
                empty_frame,
                text="请继续保持当前的规划节奏",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            empty_desc.pack()
            return

        canvas = tk.Canvas(self.advice_container, bg=Colors.BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.advice_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_CARD)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)

        scrollable_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        icon_map = {
            "基础建议": ("📋", Colors.ACCENT_PRIMARY),
            "目标相关建议": ("🎯", Colors.ACCENT_SUCCESS),
            "任务建议": ("📝", Colors.ACCENT_WARNING),
            "目标进度建议": ("📊", Colors.ACCENT_INFO),
            "时间管理建议": ("⏰", Colors.ACCENT_PURPLE)
        }

        for category, advice_list in advice_dict.items():
            icon, color = icon_map.get(category, ("💡", Colors.TEXT_PRIMARY))
            self._create_advice_section(scrollable_frame, category, advice_list, icon, color)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_advice_section(self, parent, category: str, advice_list: List[str], icon: str, color: str):
        section_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        section_frame.pack(fill=tk.X, pady=Spacing.SM, padx=Spacing.SM)

        header_card = tk.Frame(section_frame, bg=Colors.BG_CARD)
        header_card.pack(fill=tk.X)
        header_card.configure(highlightbackground=Colors.BORDER_LIGHT, highlightthickness=1)

        header = tk.Frame(header_card, bg=Colors.BG_CARD)
        header.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        icon_label = tk.Label(
            header,
            text=icon,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        title_label = tk.Label(
            header,
            text=category,
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=color,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        count_label = tk.Label(
            header,
            text=f"{len(advice_list)} 条建议",
            font=(Fonts.FAMILY, Fonts.SIZE_TINY),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        count_label.pack(side=tk.RIGHT)

        for i, advice in enumerate(advice_list, 1):
            advice_card = tk.Frame(section_frame, bg=Colors.BG_HOVER)
            advice_card.pack(fill=tk.X, pady=(Spacing.XS, 0), padx=Spacing.MD)

            inner_frame = tk.Frame(advice_card, bg=Colors.BG_HOVER)
            inner_frame.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

            number_frame = tk.Frame(inner_frame, bg=color, width=20, height=20)
            number_frame.pack(side=tk.LEFT, padx=(0, Spacing.MD))
            number_frame.pack_propagate(False)

            number_label = tk.Label(
                number_frame,
                text=str(i),
                font=(Fonts.FAMILY, Fonts.SIZE_TINY, Fonts.WEIGHT_BOLD),
                fg="#ffffff",
                bg=color
            )
            number_label.pack(expand=True)

            text_frame = tk.Frame(inner_frame, bg=Colors.BG_HOVER)
            text_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            advice_label = tk.Label(
                text_frame,
                text=advice,
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_PRIMARY,
                bg=Colors.BG_HOVER,
                wraplength=300,
                justify=tk.LEFT
            )
            advice_label.pack(anchor=tk.W)
