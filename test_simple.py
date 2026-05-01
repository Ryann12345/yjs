import tkinter as tk
from tkinter import ttk, messagebox

print("开始测试简单的 tkinter 窗口...")

class SimpleTestWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("测试窗口")
        self.geometry("600x400")
        
        print("创建主窗口...")
        
        self._create_widgets()
        
        print("窗口创建完成，进入主循环...")
        
    def _create_widgets(self):
        menu_bar = tk.Menu(self)
        self.config(menu=menu_bar)
        
        file_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="测试命令", command=self._test_command)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit)
        
        label = tk.Label(self, text="测试窗口 - 点击按钮测试功能", font=("微软雅黑", 14))
        label.pack(pady=20)
        
        btn1 = tk.Button(self, text="点击我测试", command=self._on_button_click, 
                         bg="#3498db", fg="white", font=("微软雅黑", 12), padx=20, pady=10)
        btn1.pack(pady=10)
        
        btn2 = tk.Button(self, text="打开对话框", command=self._open_dialog,
                         bg="#27ae60", fg="white", font=("微软雅黑", 12), padx=20, pady=10)
        btn2.pack(pady=10)
        
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tab1 = tk.Frame(notebook, bg="lightblue")
        notebook.add(tab1, text="标签页1")
        tk.Label(tab1, text="这是标签页1", bg="lightblue", font=("微软雅黑", 12)).pack(pady=20)
        
        tab2 = tk.Frame(notebook, bg="lightgreen")
        notebook.add(tab2, text="标签页2")
        tk.Label(tab2, text="这是标签页2", bg="lightgreen", font=("微软雅黑", 12)).pack(pady=20)
        
        print("所有组件创建完成")
        
    def _test_command(self):
        print("菜单命令被点击！")
        messagebox.showinfo("成功", "菜单命令正常工作！")
        
    def _on_button_click(self):
        print("按钮被点击！")
        messagebox.showinfo("成功", "按钮点击正常工作！")
        
    def _open_dialog(self):
        print("打开对话框...")
        dialog = tk.Toplevel(self)
        dialog.title("测试对话框")
        dialog.geometry("300x200")
        dialog.transient(self)
        
        tk.Label(dialog, text="这是一个对话框", font=("微软雅黑", 12)).pack(pady=20)
        tk.Button(dialog, text="关闭", command=dialog.destroy).pack(pady=10)
        
        dialog.wait_window()
        print("对话框已关闭")

if __name__ == "__main__":
    try:
        app = SimpleTestWindow()
        app.mainloop()
        print("程序正常结束")
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()
