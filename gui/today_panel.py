import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from typing import List, Optional, Callable

from models import Task, TaskStatus, TaskType
from gui.styles import Colors, Fonts, Spacing, Styles
from logic import ReminderManager


class TodayPanel(tk.Frame):
    def __init__(self, parent, data_manager, on_task_click: Callable[[Task], None] = None, 
                 on_task_delete: Callable[[Task], None] = None):
        super().__init__(parent, bg=Colors.BG_CARD)
        self.data_manager = data_manager
        self.on_task_click = on_task_click
        self.on_task_delete = on_task_delete
        self.reminder_manager = ReminderManager()
        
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
            text="📋",
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD
        )
        icon_label.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        title_label = tk.Label(
            title_frame,
            text="今日待办",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_TITLE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(side=tk.LEFT)

        right_header = tk.Frame(header_frame, bg=Colors.BG_CARD)
        right_header.pack(side=tk.RIGHT)

        date_label = tk.Label(
            right_header,
            text=date.today().strftime("%m月%d日"),
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        date_label.pack(anchor=tk.E)

        self.task_container = tk.Frame(self, bg=Colors.BG_CARD)
        self.task_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.XL, pady=Spacing.SM)

        self.refresh()

    def refresh(self):
        for widget in self.task_container.winfo_children():
            widget.destroy()

        tasks = self.data_manager.get_today_tasks()
        urgent_tasks = self.data_manager.get_urgent_tasks()

        reminder_counts = self.reminder_manager.get_reminder_count(
            self.data_manager.get_all_tasks()
        )

        has_overdue = reminder_counts["overdue"] > 0
        has_urgent = reminder_counts["urgent"] > 0

        if has_overdue or has_urgent:
            alert_frame = tk.Frame(self.task_container, bg="#fef2f2")
            alert_frame.pack(fill=tk.X, pady=Spacing.SM)
            alert_frame.configure(highlightbackground=Colors.ACCENT_DANGER, highlightthickness=1)

            alert_text = ""
            if has_overdue:
                alert_text += f"🚨 有 {reminder_counts['overdue']} 个任务已逾期  "
            if has_urgent:
                alert_text += f"⚡ 有 {reminder_counts['urgent']} 个任务即将截止"

            alert_label = tk.Label(
                alert_frame,
                text=alert_text,
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                fg="#991b1b",
                bg="#fef2f2",
                padx=Spacing.LG,
                pady=Spacing.MD
            )
            alert_label.pack(fill=tk.X)

        if not tasks and not urgent_tasks:
            empty_frame = tk.Frame(self.task_container, bg=Colors.BG_CARD)
            empty_frame.pack(expand=True, fill=tk.BOTH, pady=Spacing.XXXL)

            empty_icon = tk.Label(
                empty_frame,
                text="✨",
                font=(Fonts.FAMILY, 52),
                bg=Colors.BG_CARD
            )
            empty_icon.pack()

            empty_title = tk.Label(
                empty_frame,
                text="今日状态良好",
                font=(Fonts.FAMILY_TITLE, Fonts.SIZE_SUBTITLE, Fonts.WEIGHT_BOLD),
                fg=Colors.ACCENT_SUCCESS,
                bg=Colors.BG_CARD
            )
            empty_title.pack(pady=(Spacing.XL, Spacing.XS))

            empty_desc = tk.Label(
                empty_frame,
                text="点击「新建任务」添加新的任务",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg=Colors.TEXT_SECONDARY,
                bg=Colors.BG_CARD
            )
            empty_desc.pack()
            return

        all_display_tasks = []
        seen_ids = set()

        for task in urgent_tasks:
            if task.id not in seen_ids:
                seen_ids.add(task.id)
                all_display_tasks.append((task, True))

        for task in tasks:
            if task.id not in seen_ids:
                seen_ids.add(task.id)
                all_display_tasks.append((task, False))

        canvas = tk.Canvas(self.task_container, bg=Colors.BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.task_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_CARD)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)

        scrollable_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)

        for task, is_urgent in all_display_tasks:
            self._create_task_card(scrollable_frame, task, is_urgent)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_task_card(self, parent, task: Task, is_urgent: bool):
        is_completed = task.status == TaskStatus.COMPLETED
        is_overdue = task.status == TaskStatus.OVERDUE
        
        if is_completed:
            card_bg = "#f8fafc"
            border_color = Colors.BORDER_COLOR
        elif is_urgent and not is_completed:
            card_bg = "#fffbeb"
            border_color = Colors.ACCENT_WARNING
        elif is_overdue:
            card_bg = "#fef2f2"
            border_color = Colors.ACCENT_DANGER
        else:
            card_bg = Colors.BG_CARD
            border_color = Colors.BORDER_COLOR

        card_frame = tk.Frame(parent, bg=card_bg)
        card_frame.pack(fill=tk.X, pady=Spacing.SM)
        card_frame.configure(highlightbackground=border_color, highlightthickness=1)

        left_section = tk.Frame(card_frame, bg=card_bg)
        left_section.pack(side=tk.LEFT, fill=tk.Y, padx=(Spacing.XXL, Spacing.MD), pady=Spacing.XXL)

        type_color = task.get_type_color()
        
        checkbox_var = tk.BooleanVar(value=is_completed)
        checkbox = tk.Checkbutton(
            left_section,
            variable=checkbox_var,
            bg=card_bg,
            activebackground=card_bg,
            selectcolor=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            cursor="hand2",
            command=lambda t=task, v=checkbox_var: self._toggle_task_status(t, v)
        )
        checkbox.pack(side=tk.LEFT)

        center_section = tk.Frame(card_frame, bg=card_bg)
        center_section.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=Spacing.XXL)

        title_text = task.title
        if is_completed:
            title_fg = Colors.TEXT_MUTED
        else:
            title_fg = Colors.TEXT_PRIMARY

        title_frame = tk.Frame(center_section, bg=card_bg)
        title_frame.pack(fill=tk.X)

        title_font_weight = Fonts.WEIGHT_BOLD if is_urgent and not is_completed else Fonts.WEIGHT_NORMAL
        title_label = tk.Label(
            title_frame,
            text=title_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE, title_font_weight),
            fg=title_fg,
            bg=card_bg,
            anchor=tk.W
        )
        title_label.pack(side=tk.LEFT)

        badges_frame = tk.Frame(center_section, bg=card_bg)
        badges_frame.pack(fill=tk.X, pady=(Spacing.SM, 0))

        type_chip = tk.Frame(badges_frame, bg=type_color)
        type_chip.pack(side=tk.LEFT, padx=(0, Spacing.SM))
        type_label = tk.Label(
            type_chip,
            text=f" {task.task_type.value} ",
            font=(Fonts.FAMILY, Fonts.SIZE_TINY, Fonts.WEIGHT_SEMIBOLD),
            fg="#ffffff",
            bg=type_color,
            padx=Spacing.SM,
            pady=Spacing.XS
        )
        type_label.pack()

        if task.priority.value == "高" and not is_completed:
            priority_chip = tk.Frame(badges_frame, bg=Colors.ACCENT_DANGER)
            priority_chip.pack(side=tk.LEFT, padx=(0, Spacing.SM))
            priority_label = tk.Label(
                priority_chip,
                text=" 高优先级 ",
                font=(Fonts.FAMILY, Fonts.SIZE_TINY, Fonts.WEIGHT_SEMIBOLD),
                fg="#ffffff",
                bg=Colors.ACCENT_DANGER,
                padx=Spacing.SM,
                pady=Spacing.XS
            )
            priority_label.pack()

        if task.end_date:
            days_remaining = task.get_days_until_deadline()
            if days_remaining is not None:
                if days_remaining < 0:
                    date_text = f"已逾期 {abs(days_remaining)} 天"
                    date_fg = Colors.ACCENT_DANGER
                elif days_remaining == 0:
                    date_text = "今天截止"
                    date_fg = Colors.ACCENT_DANGER
                elif days_remaining == 1:
                    date_text = "明天截止"
                    date_fg = Colors.ACCENT_WARNING
                else:
                    date_text = f"剩余 {days_remaining} 天"
                    date_fg = Colors.TEXT_SECONDARY

                date_label = tk.Label(
                    badges_frame,
                    text=date_text,
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                    fg=date_fg,
                    bg=card_bg
                )
                date_label.pack(side=tk.LEFT)

        if task.progress > 0 and not is_completed:
            progress_frame = tk.Frame(center_section, bg=card_bg)
            progress_frame.pack(fill=tk.X, pady=(Spacing.SM, 0))

            progress_bar_bg = tk.Frame(progress_frame, bg=Colors.BG_CARD_LIGHT, height=8)
            progress_bar_bg.pack(fill=tk.X)

            progress_color = Colors.get_progress_color(task.progress)
            progress_bar = tk.Frame(progress_bar_bg, bg=progress_color, height=8)
            progress_bar.place(x=0, y=0, relwidth=task.progress/100, height=8)

            progress_label = tk.Label(
                progress_frame,
                text=f"{task.progress:.0f}%",
                font=(Fonts.FAMILY, Fonts.SIZE_TINY),
                fg=Colors.TEXT_MUTED,
                bg=card_bg
            )
            progress_label.pack(anchor=tk.E, pady=(Spacing.XS, 0))

        right_section = tk.Frame(card_frame, bg=card_bg)
        right_section.pack(side=tk.RIGHT, padx=Spacing.XXL, pady=Spacing.XXL)

        btn_frame = tk.Frame(right_section, bg=card_bg)
        btn_frame.pack()

        if self.on_task_click and not is_completed:
            edit_btn = tk.Button(
                btn_frame,
                text="编辑",
                bg=card_bg,
                fg=Colors.ACCENT_PRIMARY,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                relief=tk.FLAT,
                bd=0,
                padx=Spacing.LG,
                pady=Spacing.MD,
                cursor="hand2",
                activebackground=Colors.BG_HOVER,
                activeforeground=Colors.TEXT_PRIMARY,
                command=lambda t=task: self.on_task_click(t)
            )
            edit_btn.pack(side=tk.RIGHT, padx=(Spacing.SM, 0))

        if self.on_task_delete and not is_completed:
            delete_btn = tk.Button(
                btn_frame,
                text="删除",
                bg=card_bg,
                fg=Colors.ACCENT_DANGER,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL, Fonts.WEIGHT_SEMIBOLD),
                relief=tk.FLAT,
                bd=0,
                padx=Spacing.LG,
                pady=Spacing.MD,
                cursor="hand2",
                activebackground=Colors.BG_HOVER,
                activeforeground=Colors.ACCENT_DANGER,
                command=lambda t=task: self.on_task_delete(t)
            )
            delete_btn.pack(side=tk.RIGHT)

    def _toggle_task_status(self, task: Task, var: tk.BooleanVar):
        if var.get():
            task.status = TaskStatus.COMPLETED
            task.progress = 100.0
        else:
            task.status = TaskStatus.IN_PROGRESS
        self.data_manager.update_task(task)
        self.refresh()
