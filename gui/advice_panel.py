import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, List, Tuple

from gui.styles import Colors, Fonts, Spacing, Styles
from models import Goal, Task
from logic import AdviceManager, Advices


class AdvicePanel(tk.Frame):
    def __init__(self, parent, data_manager, on_advice_click: Callable[[str, str], None] = None):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.on_advice_click = on_advice_click
        
        self._create_widgets()

    def _create_widgets(self):
        header_frame = tk.Frame(self, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(Spacing.XL, Spacing.SM), padx=Spacing.XXL)

        left_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        left_header.pack(side=tk.LEFT)

        title_frame = tk.Frame(left_header, bg=Colors.BG_CARD)
        title_frame.pack()

        icon_label = tk.Label(
            title_frame,
            text="💡",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        title_label = tk.Label(
            title_frame,
            text="规划建议",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        right_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        right_header.pack(side=tk.RIGHT)

        refresh_btn = tk.Button(
            right_header,
            text="刷新建议",
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.ACCENT_PRIMARY,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.LG,
            pady=Spacing.MD,
            cursor="hand2",
            activebackground=Colors.BG_HOVER,
            activeforeground=Colors.TEXT_PRIMARY,
            command=self.refresh
        )
        refresh_btn.pack()

        self.advice_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.advice_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.XL, pady=Spacing.SM)

        self.refresh()

    def refresh(self):
        for widget in self.advice_container.winfo_children():
            widget.destroy()

        active_goals = self.data_manager.get_active_goals()
        all_tasks = self.data_manager.get_all_tasks()
        urgent_tasks = self.data_manager.get_urgent_tasks()

        advice_manager = AdviceManager(all_tasks, active_goals)
        advices = advice_manager.get_all_advices()

        if not advices:
            empty_frame = tk.Frame(self.advice_container, bg=Colors.BG_CARD)
            empty_frame.pack(expand=True, fill=tk.BOTH, pady=Spacing.XXXL)

            empty_icon = tk.Label(
                empty_frame,
                text="🌟",
                font=(Fonts.FAMILY, 52),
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
            empty_title.pack(pady=(Spacing.XL, Spacing.XS))

            empty_desc = tk.Label(
                empty_frame,
                text="继续保持当前的学习节奏",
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

        if urgent_tasks:
            section_header = tk.Frame(scrollable_frame, bg=Colors.BG_CARD)
            section_header.pack(fill=tk.X, pady=(Spacing.MD, Spacing.SM))

            section_icon = tk.Label(
                section_header,
                text="⚡",
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
                bg=Colors.BG_CARD
            )
            section_icon.pack(side=tk.LEFT, padx=(0, Spacing.SM))

            section_label = tk.Label(
                section_header,
                text="紧急提醒",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.ACCENT_DANGER,
                bg=Colors.BG_CARD
            )
            section_label.pack(side=tk.LEFT)

            for task in urgent_tasks:
                days_remaining = task.get_days_until_deadline()
                if days_remaining is not None and days_remaining <= 2:
                    card_bg = "#fffbeb" if days_remaining >= 0 else "#fef2f2"
                    border_color = Colors.ACCENT_WARNING if days_remaining >= 0 else Colors.ACCENT_DANGER

                    card_frame = tk.Frame(scrollable_frame, bg=card_bg)
                    card_frame.pack(fill=tk.X, pady=Spacing.SM)
                    card_frame.configure(highlightbackground=border_color, highlightthickness=1)

                    card_inner = tk.Frame(card_frame, bg=card_bg)
                    card_inner.pack(fill=tk.X, padx=Spacing.XXL, pady=Spacing.LG)

                    icon_frame = tk.Frame(card_inner, bg=card_bg)
                    icon_frame.pack(side=tk.LEFT, padx=(0, Spacing.LG))

                    urgency_icon = "⚠️" if days_remaining < 0 else "⏰"
                    icon_label = tk.Label(
                        icon_frame,
                        text=urgency_icon,
                        font=(Fonts.FAMILY, Fonts.SIZE_LARGE),
                        bg=card_bg
                    )
                    icon_label.pack()

                    content_frame = tk.Frame(card_inner, bg=card_bg)
                    content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

                    title_text = f"任务「{task.title}」"
                    if days_remaining < 0:
                        desc_text = f"已逾期 {abs(days_remaining)} 天，请尽快完成"
                    elif days_remaining == 0:
                        desc_text = "今天截止，请优先处理"
                    else:
                        desc_text = f"还剩 {days_remaining} 天，建议尽快开始"

                    title_label = tk.Label(
                        content_frame,
                        text=title_text,
                        font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                        fg=Colors.TEXT_PRIMARY,
                        bg=card_bg,
                        anchor=tk.W
                    )
                    title_label.pack(fill=tk.X)

                    desc_label = tk.Label(
                        content_frame,
                        text=desc_text,
                        font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                        fg=Colors.TEXT_SECONDARY,
                        bg=card_bg,
                        anchor=tk.W,
                        wraplength=250
                    )
                    desc_label.pack(fill=tk.X, pady=(Spacing.XS, 0))

        category_icons = {
            "时间管理": "⏱️",
            "优先级": "🎯",
            "进度跟踪": "📈",
            "建议": "💡",
            "风险": "⚠️",
        }

        category_colors = {
            "时间管理": Colors.ACCENT_INFO,
            "优先级": Colors.ACCENT_PRIMARY,
            "进度跟踪": Colors.ACCENT_SUCCESS,
            "建议": Colors.ACCENT_WARNING,
            "风险": Colors.ACCENT_DANGER,
        }

        advices_by_category = {}
        for advice in advices:
            category = advice.category.value
            if category not in advices_by_category:
                advices_by_category[category] = []
            advices_by_category[category].append(advice)

        for category, category_advices in advices_by_category.items():
            section_header = tk.Frame(scrollable_frame, bg=Colors.BG_CARD)
            section_header.pack(fill=tk.X, pady=(Spacing.LG, Spacing.SM))

            section_icon = tk.Label(
                section_header,
                text=category_icons.get(category, "📌"),
                font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
                bg=Colors.BG_CARD
            )
            section_icon.pack(side=tk.LEFT, padx=(0, Spacing.SM))

            section_label = tk.Label(
                section_header,
                text=category,
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=category_colors.get(category, Colors.TEXT_PRIMARY),
                bg=Colors.BG_CARD
            )
            section_label.pack(side=tk.LEFT)

            for idx, advice in enumerate(category_advices):
                card_frame = tk.Frame(scrollable_frame, bg=Colors.BG_CARD)
                card_frame.pack(fill=tk.X, pady=Spacing.SM)
                card_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

                card_inner = tk.Frame(card_frame, bg=Colors.BG_CARD)
                card_inner.pack(fill=tk.X, padx=Spacing.XXL, pady=Spacing.LG)

                icon_frame = tk.Frame(card_inner, bg=Colors.BG_CARD)
                icon_frame.pack(side=tk.LEFT, padx=(0, Spacing.LG))

                type_bg = category_colors.get(category, Colors.ACCENT_INFO)
                icon_bg = tk.Frame(icon_frame, bg=type_bg, width=36, height=36)
                icon_bg.pack()
                icon_bg.pack_propagate(False)

                num_label = tk.Label(
                    icon_bg,
                    text=str(idx + 1),
                    font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                    fg="#ffffff",
                    bg=type_bg
                )
                num_label.pack(expand=True)

                content_frame = tk.Frame(card_inner, bg=Colors.BG_CARD)
                content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

                title_label = tk.Label(
                    content_frame,
                    text=advice.title,
                    font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_SEMIBOLD),
                    fg=Colors.TEXT_PRIMARY,
                    bg=Colors.BG_CARD,
                    anchor=tk.W
                )
                title_label.pack(fill=tk.X)

                desc_label = tk.Label(
                    content_frame,
                    text=advice.description,
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                    fg=Colors.TEXT_SECONDARY,
                    bg=Colors.BG_CARD,
                    anchor=tk.W,
                    wraplength=280
                )
                desc_label.pack(fill=tk.X, pady=(Spacing.XS, 0))

                if advice.action and self.on_advice_click:
                    action_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
                    action_frame.pack(fill=tk.X, pady=(Spacing.MD, 0))

                    action_btn = tk.Button(
                        action_frame,
                        text=advice.action_text,
                        bg=Colors.BG_CARD_LIGHT,
                        fg=Colors.ACCENT_PRIMARY,
                        font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                        relief=tk.FLAT,
                        bd=0,
                        padx=Spacing.LG,
                        pady=Spacing.MD,
                        cursor="hand2",
                        activebackground=Colors.BG_HOVER,
                        activeforeground=Colors.TEXT_PRIMARY,
                        command=lambda a=advice: self.on_advice_click(a.action, a.target_id)
                    )
                    action_btn.pack(side=tk.LEFT)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
