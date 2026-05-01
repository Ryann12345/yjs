import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
import os

from models import Goal, Task
from gui.styles import Colors, Fonts, Spacing, Styles
from gui.today_panel import TodayPanel
from gui.goals_panel import GoalsPanel
from gui.progress_panel import ProgressPanel
from gui.advice_panel import AdvicePanel
from gui.task_dialog import TaskDialog
from gui.goal_dialog import GoalDialog
from gui.export_dialog import ExportDialog
from storage import DataManager
from logic import FileManager, ReminderManager


class MainWindow:
    def __init__(self, data_manager: DataManager):
        self.data_manager = data_manager
        self.root = tk.Tk()
        self.root.title("研究生规划工作台")
        self.root.minsize(1200, 800)
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        window_width = 1400
        window_height = 900
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.root.configure(bg=Colors.BG_MAIN)
        
        self._setup_styles()
        self._create_menu()
        self._create_layout()
        
        self._active_dialog = None
        
        self._check_reminders()

    def _setup_styles(self):
        style = ttk.Style()
        
        style.configure('TNotebook', 
                       background=Colors.BG_CARD, 
                       borderwidth=0,
                       tabmargins=[0, 0, 0, 0])
        
        style.configure('TNotebook.Tab', 
                       font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                       padding=[20, 12],
                       background=Colors.BG_CARD_LIGHT,
                       foreground=Colors.TEXT_SECONDARY,
                       borderwidth=0,
                       focusthickness=0)
        
        style.map('TNotebook.Tab',
                 background=[('selected', Colors.BG_CARD), ('active', Colors.BG_HOVER)],
                 foreground=[('selected', Colors.TEXT_PRIMARY)],
                 expand=[('selected', [1, 1, 1, 0])])

        style.configure('TFrame', background=Colors.BG_CARD)
        
        style.configure('TSeparator', 
                       background=Colors.BORDER_COLOR,
                       foreground=Colors.BORDER_COLOR)

        style.configure('TPanedwindow', 
                       background=Colors.BG_MAIN,
                       sashwidth=4,
                       sashrelief=tk.FLAT,
                       sashpad=0)

        self.root.option_add('*Dialog.msg.font', (Fonts.FAMILY, Fonts.SIZE_NORMAL))
        self.root.option_add('*Dialog.msg.wrapLength', '5i')

    def _create_menu(self):
        menubar = tk.Menu(self.root, bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY, 
                          font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                          activebackground=Colors.BG_HOVER,
                          activeforeground=Colors.TEXT_PRIMARY,
                          relief=tk.FLAT,
                          bd=0)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0, 
                           bg=Colors.BG_CARD, 
                           fg=Colors.TEXT_PRIMARY,
                           font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                           activebackground=Colors.BG_HOVER,
                           activeforeground=Colors.TEXT_PRIMARY,
                           relief=tk.FLAT,
                           bd=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        file_menu.add_command(label="新建任务", command=self._new_task)
        file_menu.add_command(label="新建目标", command=self._new_goal)
        file_menu.add_separator()
        file_menu.add_command(label="导入数据", command=self._import_data)
        file_menu.add_command(label="导出数据", command=self._export_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        edit_menu = tk.Menu(menubar, tearoff=0,
                           bg=Colors.BG_CARD, 
                           fg=Colors.TEXT_PRIMARY,
                           font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                           activebackground=Colors.BG_HOVER,
                           activeforeground=Colors.TEXT_PRIMARY,
                           relief=tk.FLAT,
                           bd=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        
        edit_menu.add_command(label="新建任务", command=self._new_task)
        edit_menu.add_command(label="新建目标", command=self._new_goal)
        edit_menu.add_separator()
        edit_menu.add_command(label="刷新", command=self._refresh_all)

        help_menu = tk.Menu(menubar, tearoff=0,
                           bg=Colors.BG_CARD, 
                           fg=Colors.TEXT_PRIMARY,
                           font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
                           activebackground=Colors.BG_HOVER,
                           activeforeground=Colors.TEXT_PRIMARY,
                           relief=tk.FLAT,
                           bd=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        help_menu.add_command(label="关于", command=self._show_about)

    def _create_layout(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        toolbar = tk.Frame(self.root, bg=Colors.BG_CARD, height=60)
        toolbar.pack(fill=tk.X, pady=(0, 1))
        toolbar.pack_propagate(False)

        toolbar_inner = tk.Frame(toolbar, bg=Colors.BG_CARD)
        toolbar_inner.pack(fill=tk.BOTH, expand=True, padx=Spacing.XXL, pady=Spacing.MD)

        left_toolbar = tk.Frame(toolbar_inner, bg=Colors.BG_CARD)
        left_toolbar.pack(side=tk.LEFT)

        new_task_btn = tk.Button(
            left_toolbar,
            text="+ 新建任务",
            bg=Colors.ACCENT_PRIMARY,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.XL,
            pady=Spacing.MD,
            cursor="hand2",
            activebackground=Colors.ACCENT_HOVER,
            activeforeground="#ffffff",
            command=self._new_task
        )
        new_task_btn.pack(side=tk.LEFT, padx=(0, Spacing.SM))

        new_goal_btn = tk.Button(
            left_toolbar,
            text="+ 新建目标",
            bg=Colors.ACCENT_SUCCESS,
            fg="#ffffff",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.XL,
            pady=Spacing.MD,
            cursor="hand2",
            activebackground="#16a34a",
            activeforeground="#ffffff",
            command=self._new_goal
        )
        new_goal_btn.pack(side=tk.LEFT)

        right_toolbar = tk.Frame(toolbar_inner, bg=Colors.BG_CARD)
        right_toolbar.pack(side=tk.RIGHT)

        refresh_btn = tk.Button(
            right_toolbar,
            text="刷新",
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_SECONDARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            relief=tk.FLAT,
            bd=0,
            padx=Spacing.LG,
            pady=Spacing.MD,
            cursor="hand2",
            activebackground=Colors.BG_HOVER,
            activeforeground=Colors.TEXT_PRIMARY,
            command=self._refresh_all
        )
        refresh_btn.pack()

        main_container = tk.Frame(self.root, bg=Colors.BG_MAIN)
        main_container.pack(fill=tk.BOTH, expand=True, padx=Spacing.XL, pady=Spacing.LG)

        main_container.columnconfigure(0, weight=3)
        main_container.columnconfigure(1, weight=0)
        main_container.columnconfigure(2, weight=1)
        main_container.rowconfigure(0, weight=1)

        left_panel = tk.Frame(main_container, bg=Colors.BG_CARD)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, Spacing.SM))

        left_panel.columnconfigure(0, weight=1)
        left_panel.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(left_panel, style='TNotebook')
        self.notebook.grid(row=0, column=0, sticky="nsew")

        self.today_panel = TodayPanel(
            self.notebook, 
            self.data_manager,
            on_task_click=self._edit_task,
            on_task_delete=self._delete_task
        )
        self.notebook.add(self.today_panel, text="  今日待办  ")

        self.goals_panel = GoalsPanel(
            self.notebook, 
            self.data_manager,
            on_goal_click=self._edit_goal,
            on_goal_delete=self._delete_goal
        )
        self.notebook.add(self.goals_panel, text="  长期目标  ")

        self.progress_panel = ProgressPanel(self.notebook, self.data_manager)
        self.notebook.add(self.progress_panel, text="  进度统计  ")

        separator = tk.Frame(main_container, bg=Colors.BORDER_COLOR, width=1)
        separator.grid(row=0, column=1, sticky="ns", padx=Spacing.SM)

        right_panel = tk.Frame(main_container, bg=Colors.BG_CARD)
        right_panel.grid(row=0, column=2, sticky="nsew", padx=(Spacing.SM, 0))

        self.advice_panel = AdvicePanel(
            right_panel, 
            self.data_manager,
            on_advice_click=self._handle_advice_click
        )
        self.advice_panel.pack(fill=tk.BOTH, expand=True)

    def _check_reminders(self):
        reminder_manager = ReminderManager()
        tasks = self.data_manager.get_all_tasks()
        reminder_counts = reminder_manager.get_reminder_count(tasks)
        
        has_overdue = reminder_counts["overdue"] > 0
        has_urgent = reminder_counts["urgent"] > 0
        
        if has_overdue or has_urgent:
            overdue_count = reminder_counts["overdue"]
            urgent_count = reminder_counts["urgent"]
            
            message_parts = []
            if overdue_count > 0:
                message_parts.append(f"有 {overdue_count} 个任务已逾期")
            if urgent_count > 0:
                message_parts.append(f"有 {urgent_count} 个任务即将截止")
            
            message = "\n\n".join(message_parts)
            message += "\n\n请尽快处理这些任务。"
            
            self.root.after(500, lambda: messagebox.showwarning(
                "任务提醒",
                message,
                parent=self.root
            ))

    def _refresh_all(self):
        self.today_panel.refresh()
        self.goals_panel.refresh()
        self.progress_panel.refresh()
        self.advice_panel.refresh()

    def _new_task(self):
        if self._active_dialog:
            try:
                self._active_dialog.lift()
            except:
                self._active_dialog = None
        
        if not self._active_dialog:
            dialog = TaskDialog(self.root, self.data_manager, on_save=self._on_task_saved)
            self._active_dialog = dialog.dialog
            self._refresh_all()

    def _edit_task(self, task: Task):
        if self._active_dialog:
            try:
                self._active_dialog.lift()
                return
            except:
                self._active_dialog = None
        
        dialog = TaskDialog(self.root, self.data_manager, task, 
                           on_save=self._on_task_saved,
                           on_delete=self._delete_task)
        self._active_dialog = dialog.dialog
        self._refresh_all()

    def _on_task_saved(self, task: Task):
        self._active_dialog = None
        self._refresh_all()

    def _delete_task(self, task: Task):
        if self._active_dialog:
            try:
                self._active_dialog.destroy()
            except:
                pass
            self._active_dialog = None
        
        if messagebox.askyesno(
            "确认删除", 
            f"确定要删除任务「{task.title}」吗？\n\n此操作无法撤销。",
            parent=self.root
        ):
            self.data_manager.delete_task(task)
            self._refresh_all()

    def _new_goal(self):
        if self._active_dialog:
            try:
                self._active_dialog.lift()
            except:
                self._active_dialog = None
        
        if not self._active_dialog:
            dialog = GoalDialog(self.root, self.data_manager, on_save=self._on_goal_saved)
            self._active_dialog = dialog.dialog
            self._refresh_all()

    def _edit_goal(self, goal: Goal):
        if self._active_dialog:
            try:
                self._active_dialog.lift()
                return
            except:
                self._active_dialog = None
        
        dialog = GoalDialog(self.root, self.data_manager, goal,
                           on_save=self._on_goal_saved,
                           on_delete=self._delete_goal)
        self._active_dialog = dialog.dialog
        self._refresh_all()

    def _on_goal_saved(self, goal: Goal):
        self._active_dialog = None
        self._refresh_all()

    def _delete_goal(self, goal: Goal):
        if self._active_dialog:
            try:
                self._active_dialog.destroy()
            except:
                pass
            self._active_dialog = None
        
        if messagebox.askyesno(
            "确认删除", 
            f"确定要删除目标「{goal.name}」吗？\n\n此操作无法撤销。",
            parent=self.root
        ):
            self.data_manager.delete_goal(goal)
            self._refresh_all()

    def _handle_advice_click(self, action: str, target_id: str):
        if action == "create_task":
            self._new_task()
        elif action == "create_goal":
            self._new_goal()
        elif action == "edit_task" and target_id:
            task = None
            for t in self.data_manager.get_all_tasks():
                if t.id == target_id:
                    task = t
                    break
            if task:
                self._edit_task(task)
        elif action == "edit_goal" and target_id:
            goal = None
            for g in self.data_manager.get_all_goals():
                if g.id == target_id:
                    goal = g
                    break
            if goal:
                self._edit_goal(goal)

    def _import_data(self):
        file_path = filedialog.askopenfilename(
            title="导入数据",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        if file_path:
            try:
                if FileManager.import_from_json(self.data_manager, file_path):
                    messagebox.showinfo("成功", "数据导入成功！", parent=self.root)
                    self._refresh_all()
                else:
                    messagebox.showerror("错误", "数据导入失败，请检查文件格式。", parent=self.root)
            except Exception as e:
                messagebox.showerror("错误", f"导入数据时出错：{str(e)}", parent=self.root)

    def _export_data(self):
        dialog = ExportDialog(self.root, self.data_manager)
        if dialog.result:
            self._refresh_all()

    def _show_about(self):
        about_text = """
研究生规划工作台 v1.0

帮助研究生高效管理学习目标和任务的工具。

功能特性：
• 目标管理 - 设置长期发展目标
• 任务管理 - 管理日常学习任务
• 进度跟踪 - 实时查看完成进度
• 智能建议 - 基于数据提供建议

© 2024 研究生规划工作台
        """
        messagebox.showinfo("关于", about_text.strip(), parent=self.root)

    def run(self):
        self.root.mainloop()
