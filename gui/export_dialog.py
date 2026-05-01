import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from typing import Optional

from gui.styles import Colors, Fonts, Spacing, Styles
from storage import DataManager
from logic import FileManager


class ExportDialog:
    def __init__(self, parent, data_manager: DataManager):
        self.parent = parent
        self.data_manager = data_manager
        self.result = False
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("导出数据")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        screen_width = parent.winfo_screenwidth()
        screen_height = parent.winfo_screenheight()
        dialog_width = 480
        dialog_height = 380
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=Colors.BG_CARD)
        
        self._create_widgets()
        
        self.dialog.wait_window(self.dialog)

    def _create_widgets(self):
        main_frame = tk.Frame(self.dialog, bg=Colors.BG_CARD)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=Spacing.XXL, pady=Spacing.XL)

        header_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        header_frame.pack(fill=tk.X, pady=(0, Spacing.LG))

        title_label = tk.Label(
            header_frame,
            text="导出数据",
            font=(Fonts.FAMILY_TITLE, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        title_label.pack(anchor=tk.W)

        desc_label = tk.Label(
            header_frame,
            text="导出你的任务和目标数据到 JSON 文件",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD
        )
        desc_label.pack(anchor=tk.W, pady=(Spacing.XS, 0))

        content_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        content_frame.pack(fill=tk.BOTH, expand=True)

        stats_frame = tk.Frame(content_frame, bg=Colors.BG_CARD_LIGHT)
        stats_frame.pack(fill=tk.X, pady=(0, Spacing.MD))
        stats_frame.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        stats_inner = tk.Frame(stats_frame, bg=Colors.BG_CARD_LIGHT)
        stats_inner.pack(fill=tk.X, padx=Spacing.LG, pady=Spacing.LG)

        tasks = self.data_manager.get_all_tasks()
        goals = self.data_manager.get_all_goals()

        tasks_frame = tk.Frame(stats_inner, bg=Colors.BG_CARD_LIGHT)
        tasks_frame.pack(side=tk.LEFT, padx=(0, Spacing.XXL))

        tasks_count_label = tk.Label(
            tasks_frame,
            text=str(len(tasks)),
            font=(Fonts.FAMILY, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_PRIMARY,
            bg=Colors.BG_CARD_LIGHT
        )
        tasks_count_label.pack(anchor=tk.W)

        tasks_desc_label = tk.Label(
            tasks_frame,
            text="个任务",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD_LIGHT
        )
        tasks_desc_label.pack(anchor=tk.W)

        goals_frame = tk.Frame(stats_inner, bg=Colors.BG_CARD_LIGHT)
        goals_frame.pack(side=tk.LEFT)

        goals_count_label = tk.Label(
            goals_frame,
            text=str(len(goals)),
            font=(Fonts.FAMILY, Fonts.SIZE_LARGE, Fonts.WEIGHT_BOLD),
            fg=Colors.ACCENT_SUCCESS,
            bg=Colors.BG_CARD_LIGHT
        )
        goals_count_label.pack(anchor=tk.W)

        goals_desc_label = tk.Label(
            goals_frame,
            text="个目标",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg=Colors.TEXT_SECONDARY,
            bg=Colors.BG_CARD_LIGHT
        )
        goals_desc_label.pack(anchor=tk.W)

        path_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        path_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        path_label = tk.Label(
            path_frame,
            text="导出位置",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        path_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        self.path_var = tk.StringVar()
        
        path_container = tk.Frame(path_frame, bg=Colors.BG_CARD)
        path_container.pack(fill=tk.X)

        self.path_entry = tk.Entry(
            path_container,
            textvariable=self.path_var,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            bg=Colors.BG_CARD_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=Colors.BORDER_COLOR,
            highlightcolor=Colors.ACCENT_PRIMARY
        )
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=Spacing.MD)

        browse_btn = tk.Button(
            path_container,
            text="浏览...",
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
            command=self._browse_file
        )
        browse_btn.pack(side=tk.LEFT, padx=(Spacing.SM, 0))

        default_name = f"yjs_plan_{date.today().isoformat()}.json"
        self.path_var.set(default_name)

        options_frame = tk.Frame(content_frame, bg=Colors.BG_CARD)
        options_frame.pack(fill=tk.X, pady=(0, Spacing.MD))

        options_label = tk.Label(
            options_frame,
            text="导出选项",
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL, Fonts.WEIGHT_SEMIBOLD),
            fg=Colors.TEXT_PRIMARY,
            bg=Colors.BG_CARD
        )
        options_label.pack(anchor=tk.W, pady=(0, Spacing.XS))

        options_inner = tk.Frame(options_frame, bg=Colors.BG_CARD_LIGHT)
        options_inner.pack(fill=tk.X)
        options_inner.configure(highlightbackground=Colors.BORDER_COLOR, highlightthickness=1)

        self.include_tasks_var = tk.BooleanVar(value=True)
        self.include_goals_var = tk.BooleanVar(value=True)

        tasks_check = tk.Checkbutton(
            options_inner,
            text="包含任务数据",
            variable=self.include_tasks_var,
            bg=Colors.BG_CARD_LIGHT,
            activebackground=Colors.BG_CARD_LIGHT,
            selectcolor=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            cursor="hand2"
        )
        tasks_check.pack(anchor=tk.W, padx=Spacing.LG, pady=(Spacing.MD, Spacing.XS))

        goals_check = tk.Checkbutton(
            options_inner,
            text="包含目标数据",
            variable=self.include_goals_var,
            bg=Colors.BG_CARD_LIGHT,
            activebackground=Colors.BG_CARD_LIGHT,
            selectcolor=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY,
            font=(Fonts.FAMILY, Fonts.SIZE_NORMAL),
            cursor="hand2"
        )
        goals_check.pack(anchor=tk.W, padx=Spacing.LG, pady=(Spacing.XS, Spacing.MD))

        button_frame = tk.Frame(main_frame, bg=Colors.BG_CARD)
        button_frame.pack(fill=tk.X, pady=(Spacing.MD, 0))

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

        export_btn = tk.Button(
            btn_right_frame,
            text="导出",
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
            command=self._do_export
        )
        export_btn.pack(side=tk.LEFT)

    def _browse_file(self):
        file_path = filedialog.asksaveasfilename(
            title="选择导出位置",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
            initialfile=self.path_var.get()
        )
        if file_path:
            self.path_var.set(file_path)

    def _do_export(self):
        file_path = self.path_var.get().strip()
        if not file_path:
            messagebox.showerror("错误", "请选择导出位置", parent=self.dialog)
            return

        if not self.include_tasks_var.get() and not self.include_goals_var.get():
            messagebox.showerror("错误", "请至少选择一项要导出的数据", parent=self.dialog)
            return

        try:
            if FileManager.export_to_json(self.data_manager, file_path):
                messagebox.showinfo("成功", f"数据已成功导出到：\n{file_path}", parent=self.dialog)
                self.result = True
                self.dialog.destroy()
            else:
                messagebox.showerror("错误", "导出数据失败，请检查文件路径是否正确", parent=self.dialog)
        except Exception as e:
            messagebox.showerror("错误", f"导出数据时出错：{str(e)}", parent=self.dialog)
