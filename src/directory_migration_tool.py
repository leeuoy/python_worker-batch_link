import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import sys
import shutil
import subprocess
import datetime
import threading

class DirectoryMigrationTool:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("目录批量迁移与软链接创建工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        self.source_dir = ""
        self.target_dir = ""
        self.selected_dirs = []
        self.is_running = False
        self.backup_enabled = False
        self.migration_enabled = True
        self.use_hardlink = False
        self.directory_list = []
        self.checkboxes = []
        
        self.log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "migration_log.txt")
        
        self.create_gui()
        self.check_admin_rights()
    
    def create_gui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="目录批量迁移与软链接创建工具", font=("微软雅黑", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # 目录选择区域
        path_frame = ttk.LabelFrame(main_frame, text="目录设置", padding="10")
        path_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 源目录
        source_frame = ttk.Frame(path_frame)
        source_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(source_frame, text="源目录:", width=10).pack(side=tk.LEFT, padx=(0, 10))
        self.source_var = tk.StringVar()
        source_entry = ttk.Entry(source_frame, textvariable=self.source_var, width=60)
        source_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(source_frame, text="浏览", command=self.browse_source, width=10).pack(side=tk.LEFT)
        
        # 目标目录
        target_frame = ttk.Frame(path_frame)
        target_frame.pack(fill=tk.X)
        
        ttk.Label(target_frame, text="目标目录:", width=10).pack(side=tk.LEFT, padx=(0, 10))
        self.target_var = tk.StringVar()
        target_entry = ttk.Entry(target_frame, textvariable=self.target_var, width=60)
        target_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(target_frame, text="浏览", command=self.browse_target, width=10).pack(side=tk.LEFT)
        
        # 目录列表区域
        list_frame = ttk.LabelFrame(main_frame, text="可用目录列表", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # 按钮区域
        button_frame = ttk.Frame(list_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(button_frame, text="全选", command=self.select_all, width=10).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消全选", command=self.unselect_all, width=10).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="刷新列表", command=self.scan_directories, width=10).pack(side=tk.LEFT)
        
        # 列表区域
        self.listbox_frame = ttk.Frame(list_frame)
        self.listbox_frame.pack(fill=tk.BOTH, expand=True)
        
        # 操作选项区域
        options_frame = ttk.LabelFrame(main_frame, text="操作选项", padding="10")
        options_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.backup_var = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="迁移前备份原目录", variable=self.backup_var).pack(side=tk.LEFT, padx=(0, 20))
        
        self.migration_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="仅创建软链接（不迁移）", variable=self.migration_var, command=self.toggle_migration_option).pack(side=tk.LEFT, padx=(0, 20))
        
        self.hardlink_var = tk.BooleanVar()
        ttk.Checkbutton(options_frame, text="创建硬链接而非软链接", variable=self.hardlink_var).pack(side=tk.LEFT)
        
        # 进度区域
        progress_frame = ttk.LabelFrame(main_frame, text="操作进度", padding="10")
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))
        
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(progress_frame, textvariable=self.status_var).pack(anchor=tk.W)
        
        # 操作按钮区域
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X)
        
        ttk.Button(action_frame, text="开始迁移", command=self.start_migration, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(action_frame, text="停止", command=self.stop_migration, width=15).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(action_frame, text="查看日志", command=self.view_log, width=15).pack(side=tk.LEFT)
        ttk.Button(action_frame, text="退出", command=self.root.quit, width=15).pack(side=tk.RIGHT)
    
    def browse_source(self):
        dir_path = filedialog.askdirectory(title="选择源目录")
        if dir_path:
            self.source_var.set(dir_path)
            self.scan_directories()
    
    def browse_target(self):
        dir_path = filedialog.askdirectory(title="选择目标目录")
        if dir_path:
            self.target_var.set(dir_path)
    
    def scan_directories(self):
        source_dir = self.source_var.get()
        if not source_dir or not os.path.exists(source_dir):
            messagebox.showerror("错误", "源目录不存在或无效")
            return
        
        self.directory_list = []
        for item in os.listdir(source_dir):
            item_path = os.path.join(source_dir, item)
            if os.path.isdir(item_path):
                self.directory_list.append(item)
        
        self.update_directory_list()
    
    def update_directory_list(self):
        # 清空现有列表
        for widget in self.listbox_frame.winfo_children():
            widget.destroy()
        
        # 创建滚动条
        scrollbar = ttk.Scrollbar(self.listbox_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建画布
        canvas = tk.Canvas(self.listbox_frame, yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=canvas.yview)
        
        # 创建内部框架
        inner_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=inner_frame, anchor=tk.NW)
        
        # 添加复选框
        self.checkboxes = []
        for dir_name in self.directory_list:
            var = tk.BooleanVar()
            checkbox = ttk.Checkbutton(inner_frame, text=dir_name, variable=var)
            checkbox.pack(anchor=tk.W, pady=2)
            self.checkboxes.append((var, dir_name))
        
        # 更新滚动区域
        inner_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
    
    def select_all(self):
        for var, _ in self.checkboxes:
            var.set(True)
    
    def unselect_all(self):
        for var, _ in self.checkboxes:
            var.set(False)
    
    def toggle_migration_option(self):
        if self.migration_var.get():
            self.migration_enabled = False
        else:
            self.migration_enabled = True
    
    def start_migration(self):
        if not self.validate_paths():
            return
        
        # 获取选中的目录
        self.selected_dirs = [dir_name for var, dir_name in self.checkboxes if var.get()]
        if not self.selected_dirs:
            messagebox.showerror("错误", "请至少选择一个目录")
            return
        
        # 确认操作
        if not messagebox.askyesno("确认", f"将迁移 {len(self.selected_dirs)} 个目录到目标位置，是否继续？"):
            return
        
        # 检查管理员权限
        if not self.check_admin_rights():
            messagebox.showerror("错误", "需要管理员权限来创建软链接")
            return
        
        # 启动迁移线程
        self.is_running = True
        self.backup_enabled = self.backup_var.get()
        self.migration_enabled = not self.migration_var.get()
        self.use_hardlink = self.hardlink_var.get()
        
        thread = threading.Thread(target=self.process_directories)
        thread.daemon = True
        thread.start()
    
    def stop_migration(self):
        self.is_running = False
        self.status_var.set("操作已停止")
    
    def process_directories(self):
        total = len(self.selected_dirs)
        success_count = 0
        
        for i, dir_name in enumerate(self.selected_dirs):
            if not self.is_running:
                break
            
            # 更新进度
            progress = (i + 1) / total * 100
            self.progress_var.set(progress)
            self.status_var.set(f"正在处理: {dir_name}")
            self.root.update_idletasks()
            
            # 执行操作
            source_path = os.path.join(self.source_var.get(), dir_name)
            target_path = os.path.join(self.target_var.get(), dir_name)
            
            try:
                if self.migration_enabled:
                    if self.migrate_directory(source_path, target_path):
                        success_count += 1
                else:
                    # 仅创建软链接模式
                    if self.create_symlink(source_path, target_path):
                        success_count += 1
            except Exception as e:
                self.log_message(f"处理 {dir_name} 失败: {str(e)}")
            
        # 完成操作
        self.progress_var.set(100)
        self.status_var.set("操作完成")
        self.show_summary(success_count, total)
        self.is_running = False
    
    def migrate_directory(self, source_path, target_path):
        try:
            # 1. 备份原目录（如果启用）
            if self.backup_enabled:
                self.backup_directory(source_path)
            
            # 2. 确保目标目录存在
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            
            # 3. 迁移目录
            shutil.move(source_path, target_path)
            self.log_message(f"迁移目录: {source_path} -> {target_path}")
            
            # 4. 创建软链接
            if self.create_symlink(source_path, target_path):
                return True
            else:
                # 回滚：如果软链接创建失败，移回原位置
                shutil.move(target_path, source_path)
                self.log_message(f"回滚目录: {target_path} -> {source_path}")
                return False
        except Exception as e:
            self.log_message(f"迁移失败: {str(e)}")
            return False
    
    def create_symlink(self, source_path, target_path):
        try:
            # 删除已存在的链接或目录
            if os.path.exists(source_path):
                if os.path.islink(source_path):
                    os.unlink(source_path)
                else:
                    return False
            
            # 创建链接
            if self.use_hardlink:
                # 创建硬链接（目录联接）
                subprocess.run(f'mklink /J "{source_path}" "{target_path}"', shell=True, check=True)
                self.log_message(f"创建硬链接: {source_path} -> {target_path}")
            else:
                # 创建软链接
                subprocess.run(f'mklink /D "{source_path}" "{target_path}"', shell=True, check=True)
                self.log_message(f"创建软链接: {source_path} -> {target_path}")
            
            return True
        except Exception as e:
            self.log_message(f"创建链接失败: {str(e)}")
            return False
    
    def backup_directory(self, source_path):
        try:
            backup_path = f"{source_path}_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copytree(source_path, backup_path)
            self.log_message(f"备份目录: {source_path} -> {backup_path}")
        except Exception as e:
            self.log_message(f"备份失败: {str(e)}")
    
    def validate_paths(self):
        source_dir = self.source_var.get()
        target_dir = self.target_var.get()
        
        if not source_dir:
            messagebox.showerror("错误", "请选择源目录")
            return False
        
        if not target_dir:
            messagebox.showerror("错误", "请选择目标目录")
            return False
        
        if not os.path.exists(source_dir):
            messagebox.showerror("错误", "源目录不存在")
            return False
        
        if not os.path.exists(target_dir):
            if messagebox.askyesno("确认", "目标目录不存在，是否创建？"):
                try:
                    os.makedirs(target_dir)
                except Exception as e:
                    messagebox.showerror("错误", f"创建目标目录失败: {str(e)}")
                    return False
            else:
                return False
        
        return True
    
    def check_admin_rights(self):
        try:
            # 尝试运行一个需要管理员权限的命令
            subprocess.run('net session', shell=True, capture_output=True, check=True)
            return True
        except:
            return False
    
    def log_message(self, message):
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] {message}\n"
        
        # 写入日志文件
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"写入日志失败: {str(e)}")
    
    def show_summary(self, success_count, total):
        message = f"操作完成！\n成功: {success_count}/{total} 个目录"
        messagebox.showinfo("操作结果", message)
        self.log_message(f"操作完成: 成功 {success_count}/{total}")
    
    def view_log(self):
        try:
            if os.path.exists(self.log_file):
                os.startfile(self.log_file)
            else:
                messagebox.showinfo("提示", "日志文件不存在")
        except Exception as e:
            messagebox.showerror("错误", f"打开日志文件失败: {str(e)}")
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = DirectoryMigrationTool()
    app.run()