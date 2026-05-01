import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
from typing import Optional, Callable

from models import Goal, GoalStatus, GoalType, Priority
from gui.styles import Colors, Fonts, Spacing, Styles


class GoalDialog:
    def __init__(self, parent, data_manager, goal: Optional[Goal] = None, 
                 on_save: Callable[[Goal], None] = None, 
                 on_delete: Callable[[Goal], None] = None):
        self.parent = parent
        self.data_manager = data_manager
        self.goal = goal
        self.on_save = on_save
        self.on_delete = on_delete
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("编辑目标" if goal else "新建目标")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        screen_width = parent.winfo_screenwidth()
        screen_height = parent.winfo_screenheight()
        dialog_width = 520
        dialog_height = 640
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=Colors.BG_CARD)
        
        self._create_widgets()
        
        if goal:
            self._load_goal_data()
        
        self.dialog.wait_window(self.dialog)

    def _create_widgets(self):
        main_frame = tk.Frame(self.dialog, bg=Colors.BG_CARD)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.XXL, pady=Spacing.XL)

        header_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(0, Spacing.LG))

        title_label = tk.Label(
            header_frame,
            text="编辑目标" if self.goal else "新建目标",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W)

        content_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        content_frame.pack(fill=tk.BOTH, expand=True)

        name_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        name_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        name_label = tk.Label(
            name_frame,
            text="目标名称",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        name_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.name_entry = tk.Entry(
            name_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=Colors.BORDER_COLOR,
            highlightcolor=Colors.ACCENT_PRIMARY
        )
        self.name_entry.pack(fill=tk.X, ipady=Spacing.MD)

        type_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        type_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        type_label = tk.Label(
            type_frame,
            text="目标类型",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        type_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.type_var = tk.StringVar(value="科研")
        type_options = [t.value for t in GoalType]
        
        type_container = tk.Frame(type_frame, bg=Colors.BG_CARD_LIGHT)
        type_container.pack(fill=tk.X)
        type_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.type_combobox = ttk.Combobox(
            type_container,
            textvariable=self.type_var,
            values=type_options,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            state="readonly"
        )
        self.type_combobox.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        priority_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        priority_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        priority_label = tk.Label(
            priority_frame,
            text="优先级",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        priority_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.priority_var = tk.StringVar(value="中")
        priority_options = [p.value for p in Priority]
        
        priority_container = tk.Frame(priority_frame, bg=Colors.BG_CARD_LIGHT)
        priority_container.pack(fill=tk.X)
        priority_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.priority_combobox = ttk.Combobox(
            priority_container,
            textvariable=self.priority_var,
            values=priority_options,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            state="readonly"
        )
        self.priority_combobox.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        date_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        date_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        date_label = tk.Label(
            date_frame,
            text="目标日期",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        date_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.target_date_var = tk.StringVar()
        
        date_container = tk.Frame(date_frame, bg=Colors.BG_CARD_LIGHT)
        date_container.pack(fill=tk.X)
        date_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.target_date_entry = tk.Entry(
            date_container,
            textvariable=self.target_date_var,
            font=(Fonts.FAMILY, Fonts.SIZE_SUBTITLE),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT
        )
        self.target_date_entry.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

        if self.goal:
            progress_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
            progress_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

            progress_label = tk.Label(
                progress_frame,
                text="完成进度",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                fg=Colors.TEXT_PRIMARY,
                bg=Colors.BG_CARD
            )
            progress_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

            slider_frame = tk.Frame(progress_frame, bg=Colors.BG_CARD_LIGHT)
            slider_frame.pack(fill=tk.X)
            slider_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

            progress_inner = tk.Frame(slider_frame, bg=Colors.BG_CARD_LIGHT)
            progress_inner.pack(fill=tk.X, padx=Spacing.MD, pady=Spacing.MD)

            self.progress_var = tk.IntVar(value=0)
            self.progress_slider = tk.Scale(
                progress_inner,
                from_=0,
                to=100,
                orient=tk.HORIZONTAL,
                variable=self.progress_var,
                bg=Colors.BG_CARD_LIGHT,
                fg=Colors.TEXT_PRIMARY,
                highlightthickness=0,
                troughcolor=Colors.BG_HOVER,
                activebackground=Colors.ACCENT_PRIMARY,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL)
            )
            self.progress_slider.pack(fill=tk.X)

            self.progress_value_label = tk.Label(
                progress_inner,
                text="0%",
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                fg=Colors.ACCENT_PRIMARY,
                bg=Colors.BG_CARD_LIGHT
            )
            self.progress_value_label.pack(anchor=tk.E)

            self.progress_slider.config(command=self._update_progress_label)

        desc_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        desc_frame.pack(fill=tk.BOTH, expand=True, pady=(0, Spacing.MD))

        desc_label = tk.Label(
            desc_frame,
            text="目标描述",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        desc_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        desc_container = tk.Frame(desc_frame, bg=Colors.BG_CARD_LIGHT)
        desc_container.pack(fill=tk.BOTH, expand=True)
        desc_container.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.desc_text = tk.Text(
            desc_container,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT,
            wrap=tk.WORD,
            height=4
        )
        self.desc_text.pack(fill=tk.BOTH, expand=True, padx=Spacing.MD, pady=Spacing.MD)

        button_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        button_frame.pack(fill=tk.X, pady=(Spacing.MD, 0))

        if self.goal and self.on_delete:
            delete_btn = tk.Button(
                button_frame,
                text="删除目标",
                bg=Colors.BG_CARD_LIGHT,
                fg=Colors.ACCENT_DANGER,
                font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
                relief=tk.FLAT,
                bd=0,
                padx=Spacing.XL,
                pady=Spacing.LG,
                cursor="hand2",
                activebackground=Colors.BG_HOVER,
                activeforeground=Colors.ACCENT_DANGER,
                command=self._delete_goal
            )
            delete_btn.pack(side=tk.LEFT)

        btn_right_frame = tk.Frame(button_frame, bg=Colors.BG_CARD)
        btn_right_frame.pack(side=tk.RIGHT)

        cancel_btn = tk.Button(
            btn_right_frame,
            text="取消",
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.XL,
            pady=Spacing.LG,
            cursor="hand2",
            activebackground=Colors.BG_HOVER,
            activeforeground=Colors.TEXT_PRIMARY,
            command=self.dialog.destroy
        )
        cancel_btn.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        save_btn = tk.Button(
            btn_right_frame,
            text="保存目标",
            bg=Colors.ACCENT_PRIMARY,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.XL,
            pady=Spacing.LG,
            cursor="hand2",
            activebackground=Colors.ACCENT_HOVER,
            activeforeground="#ffffff",
            command=self._save_goal
        )
        save_btn.pack(side=tk.LEFT)

    def _update_progress_label(self, value):
        self.progress_value_label.config(text=f"{value}%")

    def _load_goal_data(self):
        if self.goal:
            self.name_entry.insert(0, self.goal.name)
            self.type_var.set(self.goal.goal_type.value)
            self.priority_var.set(self.goal.priority)
            
            if self.goal.target_date:
                self.target_date_var.set(self.goal.target_date.strftime("%Y-%m-%d"))
            
            if hasattr(self, 'progress_var'):
                self.progress_var.set(int(self.goal.progress))
            
            if self.goal.description:
                self.desc_text.insert(tk.END, self.goal.description)

    def _save_goal(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入目标名称", parent=self.dialog)
            return

        goal_type = GoalType(self.type_var.get())
        priority = Priority(self.priority_var.get())

        target_date_str = self.target_date_var.get().strip()
        target_date = None
        if target_date_str:
            try:
                target_date = date.fromisoformat(target_date_str)
            except ValueError:
                messagebox.showerror("错误", "请输入正确的日期格式 (YYYY-MM-DD)", parent=self.dialog)
                return

        description = self.desc_text.get("1.0", tk.END).strip()

        if self.goal:
            self.goal.name = name
            self.goal.goal_type = goal_type
            self.goal.priority = priority
            self.goal.target_date = target_date
            self.goal.description = description
            
            if hasattr(self, 'progress_var'):
                new_progress = float(self.progress_var.get())
                if new_progress >= 100 and self.goal.progress < 100:
                    self.goal.status = GoalStatus.ACHIEVED
                elif new_progress < 100 and self.goal.progress >= 100:
                    self.goal.status = GoalStatus.IN_PROGRESS
                self.goal.progress = new_progress
            
            self.data_manager.update_goal(self.goal)
            self.result = self.goal
        else:
            new_goal = Goal(
                name=name,
                goal_type=goal_type,
                priority=priority,
                target_date=target_date,
                description=description
            )
            self.data_manager.add_goal(new_goal)
            self.result = new_goal

        if self.on_save:
            self.on_save(self.result)
        
        self.dialog.destroy()

    def _delete_goal(self):
        if self.goal and self.on_delete:
            if messagebox.askyesno(
                "确认删除", 
                f"确定要删除目标「{self.goal.name}」吗？\n\n此操作无法撤销。",
                parent=self.dialog
            ):
                self.on_delete(self.goal)
                self.dialog.destroy()
