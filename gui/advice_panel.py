import tkinter as tk
from tkinter import ttk
from typing import Dict, List

from models import UserInfo, Task, Goal
from gui.styles import Colors, Fonts, Styles
from logic import PlanAdvisor


class AdvicePanel(tk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.plan_advisor = PlanAdvisor()
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(10, 5), padx=15)

        title_label = tk.Label(
            header_frame,
            text="规划建议",
            font=(Fonts.FAMILY, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        self.advice_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.advice_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.refresh()

    def refresh(self):
        for widget in self.advice_container.winfo_children():
            widget.destroy()

        user_info = self.data_manager.get_user_info()
        tasks = self.data_manager.get_all_tasks()
        goals = self.data_manager.get_all_goals()

        advice_dict = self.plan_advisor.get_comprehensive_advice(user_info, tasks, goals)

        if not advice_dict:
            empty_label = tk.Label(
                self.advice_container,
                text="💡 你目前的规划状态良好\n请继续保持！",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD,
                justify=tk.CENTER
            )
            empty_label.pack(expand=True, pady=30)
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
            "基础建议": "📋",
            "目标相关建议": "🎯",
            "任务建议": "📝",
            "目标进度建议": "📊",
            "时间管理建议": "⏰"
        }

        for category, advice_list in advice_dict.items():
            self._create_advice_section(scrollable_frame, category, advice_list, icon_map.get(category, "💡"))

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_advice_section(self, parent, category: str, advice_list: List[str], icon: str):
        section_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        section_frame.pack(fill=tk.X, pady=5, padx=10)

        header_frame = tk.Frame(section_frame, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(5, 0))

        tk.Label(
            header_frame,
            text=f"{icon} {category}",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        ).pack(anchor=tk.W)

        for i, advice in enumerate(advice_list, 1):
            advice_frame = tk.Frame(section_frame, bg="#f8f9fa")
            advice_frame.pack(fill=tk.X, pady=3, padx=(15, 0))

            tk.Label(
                advice_frame,
                text=f"{i}. {advice}",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                fg=Colors.TEXT_PRIMARY,
                bg="#f8f9fa",
                wraplength=400,
                justify=tk.LEFT
            ).pack(anchor=tk.W, padx=10, pady=8)
