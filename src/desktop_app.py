#!/usr/bin/env python3
"""AI小说创作助手 - 桌面端应用"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext, filedialog
import os
import sys
import threading
import datetime
from typing import Optional, List

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import Config
from src.core import NovelManager
from src.utils import Outline, Chapter


class NovelApp:
    """AI小说创作助手桌面端应用"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI小说创作助手")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        # 初始化管理器
        self.config = Config()
        self.manager = NovelManager(self.config)
        
        # 检查默认模型
        default_model = self.config.get_default_model()
        if self.config.is_configured(default_model):
            self.manager.initialize_model(default_model)
        
        # 创建主界面
        self.create_widgets()
        
        # 加载小说列表
        self.load_novel_list()
        
    def create_widgets(self):
        """创建界面组件"""
        # 主容器
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左侧控制面板
        control_frame = ttk.Frame(main_container, width=300)
        main_container.add(control_frame, weight=0)
        
        # 右侧内容区域
        content_frame = ttk.Frame(main_container)
        main_container.add(content_frame, weight=1)
        
        # 创建控制面板
        self.create_control_panel(control_frame)
        
        # 创建内容区域
        self.create_content_area(content_frame)
        
        # 创建状态栏
        self.create_status_bar()
    
    def create_control_panel(self, parent):
        """创建左侧控制面板"""
        # 标题
        title_label = ttk.Label(parent, text="📖 AI小说创作助手", 
                               font=('Arial', 14, 'bold'))
        title_label.pack(pady=10)
        
        # 小说管理
        novel_frame = ttk.LabelFrame(parent, text="小说管理", padding=10)
        novel_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(novel_frame, text="📝 创建小说", 
                  command=self.create_novel).pack(fill=tk.X, pady=2)
        ttk.Button(novel_frame, text="📂 加载小说", 
                  command=self.load_novel).pack(fill=tk.X, pady=2)
        ttk.Button(novel_frame, text="💾 保存小说", 
                  command=self.save_novel).pack(fill=tk.X, pady=2)
        
        # 当前小说
        current_novel_frame = ttk.LabelFrame(parent, text="当前小说", padding=10)
        current_novel_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.current_novel_label = ttk.Label(current_novel_frame, text="未选择小说")
        self.current_novel_label.pack(fill=tk.X)
        
        self.model_label = ttk.Label(current_novel_frame, text="当前模型: 未选择")
        self.model_label.pack(fill=tk.X)
        
        # 大纲管理
        outline_frame = ttk.LabelFrame(parent, text="大纲管理", padding=10)
        outline_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(outline_frame, text="📋 生成大纲", 
                  command=self.generate_outline).pack(fill=tk.X, pady=2)
        ttk.Button(outline_frame, text="✏️ 修改大纲", 
                  command=self.modify_outline).pack(fill=tk.X, pady=2)
        ttk.Button(outline_frame, text="🔄 重新生成", 
                  command=self.regenerate_outline).pack(fill=tk.X, pady=2)
        ttk.Button(outline_frame, text="📖 查看大纲", 
                  command=self.view_outline).pack(fill=tk.X, pady=2)
        
        # 章节管理
        chapter_frame = ttk.LabelFrame(parent, text="章节管理", padding=10)
        chapter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(chapter_frame, text="📄 生成章节列表", 
                  command=self.generate_chapter_list).pack(fill=tk.X, pady=2)
        ttk.Button(chapter_frame, text="➕ 创建章节", 
                  command=self.create_chapter).pack(fill=tk.X, pady=2)
        ttk.Button(chapter_frame, text="✏️ 编写章节", 
                  command=self.write_chapter).pack(fill=tk.X, pady=2)
        ttk.Button(chapter_frame, text="📝 续写章节", 
                  command=self.continue_chapter).pack(fill=tk.X, pady=2)
        
        # 模型切换
        model_frame = ttk.LabelFrame(parent, text="模型切换", padding=10)
        model_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(model_frame, text="豆包模型", 
                  command=lambda: self.switch_model("doubao")).pack(fill=tk.X, pady=2)
        ttk.Button(model_frame, text="DeepSeek模型", 
                  command=lambda: self.switch_model("deepseek")).pack(fill=tk.X, pady=2)
    
    def create_content_area(self, parent):
        """创建右侧内容区域"""
        # 笔记本控件
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 小说列表标签页
        self.novel_list_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.novel_list_frame, text="📚 小说列表")
        self.create_novel_list_tab()
        
        # 大纲标签页
        self.outline_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.outline_frame, text="📋 大纲")
        self.create_outline_tab()
        
        # 章节列表标签页
        self.chapter_list_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.chapter_list_frame, text="📄 章节列表")
        self.create_chapter_list_tab()
        
        # 章节编辑标签页
        self.chapter_edit_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.chapter_edit_frame, text="✏️ 章节编辑")
        self.create_chapter_edit_tab()
    
    def create_novel_list_tab(self):
        """创建小说列表标签页"""
        # 搜索框
        search_frame = ttk.Frame(self.novel_list_frame)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        search_entry.bind('<KeyRelease>', self.filter_novel_list)
        
        # 小说列表
        list_frame = ttk.Frame(self.novel_list_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ('name', 'author', 'genre', 'chapters', 'created')
        self.novel_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        self.novel_tree.heading('name', text='小说名称')
        self.novel_tree.heading('author', text='作者')
        self.novel_tree.heading('genre', text='题材')
        self.novel_tree.heading('chapters', text='章节数')
        self.novel_tree.heading('created', text='创建时间')
        
        self.novel_tree.column('name', width=200)
        self.novel_tree.column('author', width=100)
        self.novel_tree.column('genre', width=100)
        self.novel_tree.column('chapters', width=60, anchor=tk.CENTER)
        self.novel_tree.column('created', width=150)
        
        self.novel_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.novel_tree.yview)
        self.novel_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击加载小说
        self.novel_tree.bind('<Double-1>', self.on_double_click_novel)
    
    def create_outline_tab(self):
        """创建大纲标签页"""
        # 大纲文本区域
        self.outline_text = scrolledtext.ScrolledText(self.outline_frame, wrap=tk.WORD, 
                                                      font=('Microsoft YaHei', 10))
        self.outline_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.outline_text.config(state=tk.DISABLED)
        
        # 大纲分析按钮
        analyze_frame = ttk.Frame(self.outline_frame)
        analyze_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(analyze_frame, text="📊 分析大纲", 
                  command=self.analyze_outline).pack(side=tk.LEFT, padx=5)
        ttk.Button(analyze_frame, text="📝 手动编辑", 
                  command=self.edit_outline_manually).pack(side=tk.LEFT, padx=5)
        ttk.Button(analyze_frame, text="💾 保存修改", 
                  command=self.save_outline_edits).pack(side=tk.LEFT, padx=5)
        self.outline_edit_mode = False
    
    def create_chapter_list_tab(self):
        """创建章节列表标签页"""
        # 章节列表
        list_frame = ttk.Frame(self.chapter_list_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ('num', 'title', 'status', 'summary')
        self.chapter_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=25)
        
        self.chapter_tree.heading('num', text='章节号')
        self.chapter_tree.heading('title', text='标题')
        self.chapter_tree.heading('status', text='状态')
        self.chapter_tree.heading('summary', text='简介')
        
        self.chapter_tree.column('num', width=80, anchor=tk.CENTER)
        self.chapter_tree.column('title', width=200)
        self.chapter_tree.column('status', width=80, anchor=tk.CENTER)
        self.chapter_tree.column('summary', width=400)
        
        self.chapter_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.chapter_tree.yview)
        self.chapter_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击加载章节
        self.chapter_tree.bind('<Double-1>', self.on_double_click_chapter)
    
    def create_chapter_edit_tab(self):
        """创建章节编辑标签页"""
        # 章节信息
        info_frame = ttk.LabelFrame(self.chapter_edit_frame, text="章节信息", padding=10)
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 章节号和标题
        top_info_frame = ttk.Frame(info_frame)
        top_info_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(top_info_frame, text="章节号:").pack(side=tk.LEFT)
        self.chapter_num_var = tk.StringVar()
        ttk.Entry(top_info_frame, textvariable=self.chapter_num_var, width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(top_info_frame, text="标题:").pack(side=tk.LEFT, padx=10)
        self.chapter_title_var = tk.StringVar()
        ttk.Entry(top_info_frame, textvariable=self.chapter_title_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 简介
        ttk.Label(info_frame, text="简介:").pack(anchor=tk.W, pady=(5,0))
        self.chapter_summary_text = scrolledtext.ScrolledText(info_frame, wrap=tk.WORD, height=3, 
                                                              font=('Microsoft YaHei', 10))
        self.chapter_summary_text.pack(fill=tk.X, pady=2)
        
        # 状态
        self.chapter_status_var = tk.StringVar(value="draft")
        ttk.Radiobutton(info_frame, text="草稿", variable=self.chapter_status_var, value="draft").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(info_frame, text="已确认", variable=self.chapter_status_var, value="confirmed").pack(side=tk.LEFT)
        
        # 章节内容
        content_frame = ttk.LabelFrame(self.chapter_edit_frame, text="章节内容", padding=10)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.chapter_content_text = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, 
                                                              font=('Microsoft YaHei', 10))
        self.chapter_content_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 操作按钮
        button_frame = ttk.Frame(self.chapter_edit_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(button_frame, text="💾 保存章节", 
                  command=self.save_chapter).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 刷新内容", 
                  command=self.refresh_chapter).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📋 复制内容", 
                  command=self.copy_chapter_content).pack(side=tk.LEFT, padx=5)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def update_status(self, message):
        """更新状态栏消息"""
        self.status_var.set(message)
        self.root.update_idletasks()
    
    def show_error(self, message):
        """显示错误消息"""
        messagebox.showerror("错误", message)
    
    def show_info(self, title, message):
        """显示信息消息"""
        messagebox.showinfo(title, message)
    
    def show_warning(self, message):
        """显示警告消息"""
        messagebox.showwarning("警告", message)
    
    def load_novel_list(self):
        """加载小说列表"""
        # 清空现有列表
        for item in self.novel_tree.get_children():
            self.novel_tree.delete(item)
        
        # 加载小说
        novels = self.manager.list_novels()
        for novel_name in novels:
            try:
                # 加载小说信息
                novel = self.manager.load_novel(novel_name)
                if novel:
                    chapters = len(novel.chapters)
                    author = novel.author if novel.author else ""
                    genre = novel.genre if novel.genre else ""
                    created = datetime.datetime.strptime(novel.created_at, '%Y-%m-%dT%H:%M:%S.%f').strftime('%Y-%m-%d %H:%M') if novel.created_at else ""
                    
                    self.novel_tree.insert('', tk.END, values=(
                        novel.name, author, genre, chapters, created
                    ))
            except Exception as e:
                print(f"加载小说 {novel_name} 失败: {e}")
    
    def filter_novel_list(self, event):
        """过滤小说列表"""
        search_text = self.search_var.get().lower()
        for item in self.novel_tree.get_children():
            values = self.novel_tree.item(item, 'values')
            if any(search_text in str(v).lower() for v in values):
                self.novel_tree.item(item, open=True)
            else:
                self.novel_tree.item(item, open=False)
    
    def create_novel(self):
        """创建新小说"""
        # 跳转到AI小说自动生成助手
        self.root.destroy()
        from src.auto_generate_app_complete import AutoGenerateApp
        app = AutoGenerateApp()
        app.run()
    
    def load_novel(self):
        """加载现有小说"""
        novels = self.manager.list_novels()
        if not novels:
            self.show_info("信息", "没有找到小说，请先创建。")
            return
        
        novel_name = simpledialog.askstring("加载小说", "请输入小说名称:", parent=self.root)
        if novel_name and novel_name in novels:
            self.manager.load_novel(novel_name)
            self.update_current_novel_info()
            self.load_chapter_list()
            self.load_outline()
            self.show_info("信息", f"小说 '{novel_name}' 加载成功！")
    
    def on_double_click_novel(self, event):
        """双击小说列表项"""
        try:
            item = self.novel_tree.selection()[0]
            values = self.novel_tree.item(item, 'values')
            novel_name = values[0]
            
            # 加载小说
            novel = self.manager.load_novel(novel_name)
            if novel:
                self.update_current_novel_info()
                self.load_chapter_list()
                self.load_outline()
                
                # 打开小说详情页面
                self.show_novel_detail_page(novel)
        except Exception as e:
            self.show_error(f"加载小说失败：{str(e)}")
            
    def show_novel_detail_page(self, novel):
        """显示小说详情页面"""
        # 创建新窗口
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"小说详情 - {novel.name}")
        detail_window.geometry("800x600")
        detail_window.minsize(600, 400)
        
        # 创建主容器
        main_frame = ttk.Frame(detail_window, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 小说基本信息
        info_frame = ttk.LabelFrame(main_frame, text="小说基本信息", padding=10)
        info_frame.pack(fill=tk.X, pady=5)
        
        info_text = f"小说名称：{novel.name}\n"
        info_text += f"作者：{novel.author or '未设置'}\n"
        info_text += f"题材：{novel.genre or '未设置'}\n"
        info_text += f"章节数：{len(novel.chapters)}\n"
        info_text += f"创建时间：{novel.created_at[:10] if novel.created_at else '未知'}\n"
        info_text += f"更新时间：{novel.updated_at[:10] if novel.updated_at else '未知'}\n"
        
        info_label = ttk.Label(info_frame, text=info_text, justify=tk.LEFT)
        info_label.pack(fill=tk.X)
        
        # 小说大纲
        outline_frame = ttk.LabelFrame(main_frame, text="小说大纲", padding=10)
        outline_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 创建滚动文本框显示大纲
        outline_text = scrolledtext.ScrolledText(outline_frame, wrap=tk.WORD, font=('Arial', 10))
        outline_text.pack(fill=tk.BOTH, expand=True)
        
        # 填充大纲内容
        if novel.outline:
            outline_content = f"📖 小说名称：{novel.name}\n\n"
            outline_content += f"📝 主线剧情：{novel.outline.main_story}\n\n"
            outline_content += f"📚 分卷剧情：\n"
            for i, volume in enumerate(novel.outline.volumes, 1):
                outline_content += f"\n第{i}卷：{volume['title']}\n"
                outline_content += f"  内容：{volume['summary']}\n"
            outline_content += f"\n\n"
            outline_content += f"👥 人物设定：\n"
            for i, character in enumerate(novel.outline.characters, 1):
                outline_content += f"\n{i}. {character['name']} - {character['role']}\n"
                outline_content += f"  描述：{character['description']}\n"
        else:
            outline_content = "该小说尚未生成大纲"
        
        outline_text.insert(tk.END, outline_content)
        
        # 设置文本框为只读
        outline_text.config(state=tk.DISABLED)
        
        # 关闭按钮
        close_button = ttk.Button(main_frame, text="关闭", command=detail_window.destroy)
        close_button.pack(side=tk.RIGHT, pady=5)
    
    def save_novel(self):
        """保存当前小说"""
        if not self.manager.current_novel:
            self.show_warning("请先加载或创建小说！")
            return
        
        try:
            self.manager.save_current_novel()
            self.show_info("信息", "小说保存成功！")
            self.load_novel_list()
        except Exception as e:
            self.show_error(f"保存失败: {str(e)}")
    
    def update_current_novel_info(self):
        """更新当前小说信息显示"""
        if self.manager.current_novel:
            novel = self.manager.current_novel
            info = f"小说: {novel.name}"
            if novel.author:
                info += f" | 作者: {novel.author}"
            if novel.genre:
                info += f" | 题材: {novel.genre}"
            info += f" | 章节: {len(novel.chapters)}"
            self.current_novel_label.config(text=info)
        else:
            self.current_novel_label.config(text="未选择小说")
            
        # 更新模型信息
        model_name = self.manager.get_model_name() if hasattr(self.manager, 'get_model_name') else "未选择"
        self.model_label.config(text=f"当前模型: {model_name}")
    
    def load_outline(self):
        """加载大纲内容"""
        self.outline_text.config(state=tk.NORMAL)
        self.outline_text.delete(1.0, tk.END)
        
        if self.manager.current_novel and self.manager.current_novel.outline:
            outline = self.manager.current_novel.outline
            content = "📋 小说大纲\n\n"
            content += "📝 主线剧情\n"
            content += """{}""".format(outline.main_story)
            content += "\n\n📚 分卷剧情\n"
            for i, volume in enumerate(outline.volumes, 1):
                content += f"\n第{i}卷: {volume['title']}\n"
                content += """{}""".format(volume['summary'])
            content += "\n\n👥 人物设定\n"
            for i, character in enumerate(outline.characters, 1):
                content += f"\n{i}. {character['name']} - {character['role']}\n"
                content += """{}""".format(character['description'])
            
            self.outline_text.insert(1.0, content)
        
        self.outline_text.config(state=tk.DISABLED)
    
    def generate_outline(self):
        """生成大纲"""
        if not self.manager.current_novel:
            self.show_warning("请先加载或创建小说！")
            return
        
        dialog = OutlineGenerateDialog(self.root, "生成大纲")
        if dialog.result:
            reference_works, style_keywords = dialog.result
            
            reference_list = [x.strip() for x in reference_works.split(',')] if reference_works else None
            style_list = [x.strip() for x in style_keywords.split(',')] if style_keywords else None
            
            self.update_status("正在生成大纲，请稍候...")
            
            def run_generate():
                try:
                    outline = self.manager.outline_manager.generate_outline(
                        self.manager.current_novel.name, reference_list, style_list
                    )
                    
                    if outline:
                        self.manager.set_outline(outline)
                        self.load_outline()
                        self.update_status("大纲生成完成！")
                        self.show_info("信息", "大纲生成成功！")
                    else:
                        self.update_status("大纲生成失败！")
                        self.show_error("大纲生成失败，请重试。")
                except Exception as e:
                    self.update_status("大纲生成失败！")
                    self.show_error(f"大纲生成失败: {str(e)}")
            
            threading.Thread(target=run_generate, daemon=True).start()
    
    def modify_outline(self):
        """修改大纲"""
        if not self.manager.validate_current_state(require_novel=True, require_outline=True):
            self.show_warning("请先加载或创建小说！")
            return
        
        modification = simpledialog.askstring("修改大纲", "请输入修改要求:", parent=self.root)
        if modification:
            self.update_status("正在修改大纲，请稍候...")
            
            def run_modify():
                try:
                    new_outline = self.manager.outline_manager.modify_outline(
                        self.manager.current_novel.outline, modification
                    )
                    
                    if new_outline:
                        self.manager.set_outline(new_outline)
                        self.load_outline()
                        self.update_status("大纲修改完成！")
                        self.show_info("信息", "大纲修改成功！")
                    else:
                        self.update_status("大纲修改失败！")
                        self.show_error("大纲修改失败，请重试。")
                except Exception as e:
                    self.update_status("大纲修改失败！")
                    self.show_error(f"大纲修改失败: {str(e)}")
            
            threading.Thread(target=run_modify, daemon=True).start()
    
    def regenerate_outline(self):
        """重新生成大纲"""
        if not self.manager.validate_current_state(require_novel=True, require_outline=True):
            self.show_warning("请先加载或创建小说！")
            return
        
        dialog = OutlineGenerateDialog(self.root, "重新生成大纲")
        if dialog.result:
            reference_works, style_keywords = dialog.result
            
            reference_list = [x.strip() for x in reference_works.split(',')] if reference_works else None
            style_list = [x.strip() for x in style_keywords.split(',')] if style_keywords else None
            
            self.update_status("正在重新生成大纲，请稍候...")
            
            def run_regenerate():
                try:
                    new_outline = self.manager.outline_manager.regenerate_outline(
                        self.manager.current_novel.name, self.manager.current_novel.outline, 
                        reference_list, style_list
                    )
                    
                    if new_outline:
                        self.manager.set_outline(new_outline)
                        self.load_outline()
                        self.update_status("大纲重新生成完成！")
                        self.show_info("信息", "大纲重新生成成功！")
                    else:
                        self.update_status("大纲重新生成失败！")
                        self.show_error("大纲重新生成失败，请重试。")
                except Exception as e:
                    self.update_status("大纲重新生成失败！")
                    self.show_error(f"大纲重新生成失败: {str(e)}")
            
            threading.Thread(target=run_regenerate, daemon=True).start()
    
    def view_outline(self):
        """查看大纲"""
        if not self.manager.validate_current_state(require_novel=True, require_outline=True):
            self.show_warning("请先加载小说并生成大纲！")
            return
            
        self.notebook.select(self.outline_frame)
    
    def analyze_outline(self):
        """分析大纲"""
        if not self.manager.validate_current_state(require_novel=True, require_outline=True):
            self.show_warning("请先加载小说并生成大纲！")
            return
            
        outline = self.manager.current_novel.outline
        analysis = f"📊 大纲分析报告\n\n"
        analysis += f"📖 主线剧情长度: {len(outline.main_story)} 字符\n"
        analysis += f"📚 分卷数量: {len(outline.volumes)} 卷\n"
        analysis += f"👥 人物数量: {len(outline.characters)} 人\n\n"
        
        analysis += "📝 分卷详情:\n"
        for i, volume in enumerate(outline.volumes, 1):
            analysis += f"  第{i}卷: {volume['title']} ({len(volume['summary'])} 字符)\n"
        
        analysis += "\n👥 人物详情:\n"
        for i, character in enumerate(outline.characters, 1):
            analysis += f"  {i}. {character['name']} ({character['role']})\n"
        
        dialog = InfoDialog(self.root, "大纲分析", analysis)
    
    def edit_outline_manually(self):
        """手动编辑大纲"""
        if not self.manager.current_novel:
            self.show_warning("请先加载或创建小说！")
            return
        
        if not self.outline_edit_mode:
            self.outline_text.config(state=tk.NORMAL)
            self.outline_edit_mode = True
            self.show_info("信息", "大纲编辑模式已开启，可以直接修改内容。")
        else:
            self.outline_text.config(state=tk.DISABLED)
            self.outline_edit_mode = False
            self.show_info("信息", "大纲编辑模式已关闭。")
    
    def save_outline_edits(self):
        """保存大纲修改"""
        if not self.outline_edit_mode or not self.manager.current_novel:
            self.show_warning("没有可保存的修改！")
            return
        
        content = self.outline_text.get(1.0, tk.END).strip()
        if not content:
            self.show_warning("大纲内容不能为空！")
            return
        
        try:
            outline = self.manager.outline_manager._parse_outline_response(content)
            if outline:
                self.manager.set_outline(outline)
                self.outline_text.config(state=tk.DISABLED)
                self.outline_edit_mode = False
                self.show_info("信息", "大纲修改已保存！")
            else:
                self.show_error("大纲格式错误，请检查内容。")
        except Exception as e:
            self.show_error(f"保存大纲失败: {str(e)}")
    
    def load_chapter_list(self):
        """加载章节列表"""
        # 清空现有列表
        for item in self.chapter_tree.get_children():
            self.chapter_tree.delete(item)
        
        if self.manager.current_novel:
            chapters = sorted(self.manager.current_novel.chapters, key=lambda x: x.chapter_num)
            for chapter in chapters:
                self.chapter_tree.insert('', tk.END, values=(
                    chapter.chapter_num,
                    chapter.title,
                    "已确认" if chapter.status == "confirmed" else "草稿",
                    chapter.summary[:50] + "..." if len(chapter.summary) > 50 else chapter.summary
                ))
    
    def on_double_click_chapter(self, event):
        """双击章节列表项"""
        if not self.manager.current_novel:
            return
            
        try:
            item = self.chapter_tree.selection()[0]
            values = self.chapter_tree.item(item, 'values')
            chapter_num = float(values[0])
            chapter = self.manager.get_chapter(chapter_num)
            if chapter:
                self.load_chapter_edit(chapter)
        except Exception as e:
            print(f"加载章节失败: {e}")
    
    def generate_chapter_list(self):
        """生成章节列表"""
        if not self.manager.validate_current_state(require_novel=True, require_outline=True):
            self.show_warning("请先加载小说并生成大纲！")
            return
        
        volume_num = simpledialog.askstring("生成章节列表", "请输入卷号（留空则生成所有卷）:", parent=self.root)
        volume = int(volume_num) if (volume_num and volume_num.isdigit()) else None
        
        self.update_status("正在生成章节列表，请稍候...")
        
        def run_generate():
            try:
                chapters = self.manager.chapter_manager.generate_chapter_list(
                    self.manager.current_novel.outline, volume
                )
                
                if chapters:
                    # 检查是否要覆盖现有章节
                    existing = [c for c in self.manager.current_novel.chapters 
                               if any(c.chapter_num == ch['chapter_num'] for ch in chapters)]
                    
                    if existing:
                        if not messagebox.askyesno("确认覆盖", "部分章节已存在，是否覆盖?", parent=self.root):
                            self.update_status("已取消生成")
                            return
                    
                    # 添加/更新章节
                    for chapter_data in chapters:
                        # 删除可能存在的旧章节
                        old_chapters = [c for c in self.manager.current_novel.chapters 
                                       if c.chapter_num == chapter_data['chapter_num']]
                        for old in old_chapters:
                            self.manager.current_novel.chapters.remove(old)
                        
                        # 创建新章节
                        chapter = self.manager.chapter_manager.create_chapter(
                            chapter_data['chapter_num'],
                            chapter_data['title'],
                            chapter_data['summary']
                        )
                        self.manager.current_novel.chapters.append(chapter)
                    
                    self.manager.save_current_novel()
                    self.load_chapter_list()
                    self.update_status("章节列表生成完成！")
                    self.show_info("信息", f"章节列表生成成功！共生成{len(chapters)}章。")
                else:
                    self.update_status("章节列表生成失败！")
                    self.show_error("章节列表生成失败，请重试。")
            except Exception as e:
                self.update_status("章节列表生成失败！")
                self.show_error(f"章节列表生成失败: {str(e)}")
        
        threading.Thread(target=run_generate, daemon=True).start()
    
    def create_chapter(self):
        """创建新章节"""
        if not self.manager.current_novel:
            self.show_warning("请先加载或创建小说！")
            return
        
        # 获取最新章节号
        latest_chapter = self.manager.get_latest_chapter()
        default_num = latest_chapter.chapter_num + 1 if latest_chapter else 1
        
        dialog = ChapterCreateDialog(self.root, "创建新章节", default_num)
        if dialog.result:
            chapter_num, chapter_title, chapter_summary = dialog.result
            
            if not chapter_title:
                self.show_warning("章节标题不能为空！")
                return
                
            # 检查章节是否已存在
            existing = self.manager.get_chapter(chapter_num)
            if existing:
                if not messagebox.askyesno("确认覆盖", "该章节已存在，是否覆盖?", parent=self.root):
                    return
            
            try:
                # 创建章节
                chapter = self.manager.chapter_manager.create_chapter(
                    chapter_num, chapter_title, chapter_summary
                )
                
                # 替换或添加章节
                if existing:
                    idx = self.manager.current_novel.chapters.index(existing)
                    self.manager.current_novel.chapters[idx] = chapter
                else:
                    self.manager.current_novel.chapters.append(chapter)
                
                self.manager.save_current_novel()
                self.load_chapter_list()
                self.show_info("信息", f"章节 {chapter_num} 创建成功！")
                self.load_chapter_edit(chapter)
            except Exception as e:
                self.show_error(f"创建章节失败: {str(e)}")
    
    def write_chapter(self):
        """编写章节内容"""
        if not self.manager.current_novel:
            self.show_warning("请先加载或创建小说！")
            return
        
        # 获取章节号
        latest_chapter = self.manager.get_latest_chapter()
        default_num = latest_chapter.chapter_num if latest_chapter else 1
        
        chapter_num = simpledialog.askfloat("编写章节", "请输入章节号:", 
                                           initialvalue=default_num, parent=self.root)
        if chapter_num is None:
            return
            
        chapter = self.manager.get_chapter(chapter_num)
        if not chapter:
            self.show_error(f"第{chapter_num}章不存在，请先创建章节。")
            return
        
        if chapter.content:
            if not messagebox.askyesno("确认覆盖", "该章节已有内容，是否覆盖?", parent=self.root):
                return
        
        self.update_status("正在生成章节内容，请稍候...")
        
        def run_write():
            try:
                content = self.manager.chapter_manager.generate_chapter_content(
                    self.manager.current_novel.outline,
                    self.manager.current_novel,
                    chapter_num,
                    chapter.title,
                    chapter.summary
                )
                
                if content:
                    chapter.content = content
                    chapter.status = "confirmed"
                    self.manager.save_current_novel()
                    self.load_chapter_list()
                    self.load_chapter_edit(chapter)
                    self.update_status("章节内容生成完成！")
                    self.show_info("信息", f"章节 {chapter_num} 内容生成成功！")
                else:
                    self.update_status("章节内容生成失败！")
                    self.show_error("章节内容生成失败，请重试。")
            except Exception as e:
                self.update_status("章节内容生成失败！")
                self.show_error(f"章节内容生成失败: {str(e)}")
        
        threading.Thread(target=run_write, daemon=True).start()
    
    def continue_chapter(self):
        """续写章节"""
        if not self.manager.current_novel:
            self.show_warning("请先加载或创建小说！")
            return
        
        # 获取章节号
        latest_chapter = self.manager.get_latest_chapter()
        if not latest_chapter:
            self.show_error("没有已创建的章节，请先创建章节。")
            return
            
        default_num = latest_chapter.chapter_num
        chapter_num = simpledialog.askfloat("续写章节", "请输入章节号:", 
                                           initialvalue=default_num, parent=self.root)
        if chapter_num is None:
            return
            
        chapter = self.manager.get_chapter(chapter_num)
        if not chapter or not chapter.content:
            self.show_error(f"第{chapter_num}章没有内容可续写。")
            return
            
        continue_prompt = simpledialog.askstring("续写要求", "请输入续写要求（可选）:", parent=self.root)
        
        self.update_status("正在续写章节内容，请稍候...")
        
        def run_continue():
            try:
                continuation = self.manager.chapter_manager.continue_chapter(
                    self.manager.current_novel.outline,
                    self.manager.current_novel,
                    chapter_num,
                    continue_prompt
                )
                
                if continuation:
                    # 询问是否追加
                    dialog = ContinuePreviewDialog(self.root, "续写内容", continuation)
                    if dialog.result:
                        chapter.content += "\n\n" + continuation
                        self.manager.save_current_novel()
                        self.load_chapter_edit(chapter)
                        self.update_status("章节续写完成！")
                        self.show_info("信息", f"章节 {chapter_num} 续写成功！")
                    else:
                        self.update_status("已取消续写")
                else:
                    self.update_status("章节续写失败！")
                    self.show_error("章节续写失败，请重试。")
            except Exception as e:
                self.update_status("章节续写失败！")
                self.show_error(f"章节续写失败: {str(e)}")
        
        threading.Thread(target=run_continue, daemon=True).start()
    
    def load_chapter_edit(self, chapter):
        """加载章节编辑内容"""
        self.chapter_num_var.set(chapter.chapter_num)
        self.chapter_title_var.set(chapter.title)
        self.chapter_status_var.set(chapter.status)
        
        self.chapter_summary_text.delete(1.0, tk.END)
        self.chapter_summary_text.insert(1.0, chapter.summary)
        
        self.chapter_content_text.delete(1.0, tk.END)
        self.chapter_content_text.insert(1.0, chapter.content if chapter.content else "")
        
        # 切换到编辑标签页
        self.notebook.select(self.chapter_edit_frame)
    
    def save_chapter(self):
        """保存当前编辑的章节"""
        if not self.manager.current_novel:
            self.show_warning("请先加载小说！")
            return
        
        try:
            chapter_num = float(self.chapter_num_var.get())
        except ValueError:
            self.show_warning("章节号必须是数字！")
            return
            
        chapter = self.manager.get_chapter(chapter_num)
        if not chapter:
            self.show_warning("该章节不存在！")
            return
            
        # 更新内容
        chapter.title = self.chapter_title_var.get().strip()
        chapter.summary = self.chapter_summary_text.get(1.0, tk.END).strip()
        chapter.content = self.chapter_content_text.get(1.0, tk.END).strip()
        chapter.status = self.chapter_status_var.get()
        
        try:
            self.manager.save_current_novel()
            self.load_chapter_list()
            self.show_info("信息", "章节保存成功！")
        except Exception as e:
            self.show_error(f"保存章节失败: {str(e)}")
    
    def refresh_chapter(self):
        """刷新当前章节"""
        if not self.manager.current_novel:
            return
            
        try:
            chapter_num = float(self.chapter_num_var.get())
            chapter = self.manager.get_chapter(chapter_num)
            if chapter:
                self.load_chapter_edit(chapter)
                self.show_info("信息", "章节内容已刷新！")
        except:
            pass
    
    def copy_chapter_content(self):
        """复制章节内容"""
        content = self.chapter_content_text.get(1.0, tk.END).strip()
        if content:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.show_info("信息", "章节内容已复制到剪贴板！")
        else:
            self.show_warning("没有内容可复制！")
    
    def switch_model(self, model_name):
        """切换AI模型"""
        try:
            self.manager.initialize_model(model_name)
            self.update_current_novel_info()
            self.show_info("信息", f"已切换到{model_name}模型！")
        except Exception as e:
            self.show_error(f"切换模型失败: {str(e)}")
    
    def run(self):
        """运行应用"""
        self.root.mainloop()


class NovelCreateDialog(tk.Toplevel):
    """创建小说对话框"""
    
    def __init__(self, parent, title):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x200")
        self.result = None
        self.transient(parent)
        self.grab_set()
        
        # 输入字段
        ttk.Label(self, text="小说名称:").pack(anchor=tk.W, padx=20, pady=(20, 5))
        self.name_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.name_var, width=50).pack(padx=20, fill=tk.X)
        
        ttk.Label(self, text="作者名:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        self.author_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.author_var, width=50).pack(padx=20, fill=tk.X)
        
        ttk.Label(self, text="题材:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        self.genre_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.genre_var, width=50).pack(padx=20, fill=tk.X)
        
        # 按钮
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=self.on_cancel).pack(side=tk.LEFT, padx=5)
        
        # 聚焦到名称输入框
        self.name_var.set("")
        self.after(100, lambda: self.name_var.set(""))

    def on_ok(self):
        self.result = (self.name_var.get().strip(), self.author_var.get().strip(), self.genre_var.get().strip())
        self.destroy()

    def on_cancel(self):
        self.result = None
        self.destroy()


class OutlineGenerateDialog(tk.Toplevel):
    """生成大纲对话框"""
    
    def __init__(self, parent, title):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x200")
        self.result = None
        self.transient(parent)
        self.grab_set()
        
        # 输入字段
        ttk.Label(self, text="参考作品（多个用逗号分隔）:").pack(anchor=tk.W, padx=20, pady=(20, 5))
        self.reference_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.reference_var, width=60).pack(padx=20, fill=tk.X)
        
        ttk.Label(self, text="风格关键词（多个用逗号分隔）:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        self.style_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.style_var, width=60).pack(padx=20, fill=tk.X)
        
        # 按钮
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=self.on_cancel).pack(side=tk.LEFT, padx=5)

    def on_ok(self):
        self.result = (self.reference_var.get().strip(), self.style_var.get().strip())
        self.destroy()

    def on_cancel(self):
        self.result = None
        self.destroy()


class ChapterCreateDialog(tk.Toplevel):
    """创建章节对话框"""
    
    def __init__(self, parent, title, default_num):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x250")
        self.result = None
        self.transient(parent)
        self.grab_set()
        
        # 输入字段
        ttk.Label(self, text="章节号:").pack(anchor=tk.W, padx=20, pady=(20, 5))
        self.num_var = tk.StringVar(value=str(default_num))
        ttk.Entry(self, textvariable=self.num_var, width=10).pack(padx=20, fill=tk.X)
        
        ttk.Label(self, text="章节标题:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        self.title_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.title_var, width=60).pack(padx=20, fill=tk.X)
        
        ttk.Label(self, text="章节简介:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        self.summary_text = scrolledtext.ScrolledText(self, wrap=tk.WORD, height=4)
        self.summary_text.pack(padx=20, fill=tk.X, pady=(0, 10))
        
        # 自动生成简介按钮
        ttk.Button(self, text="🔄 自动生成简介", command=self.generate_summary).pack(padx=20, fill=tk.X)
        
        # 按钮
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=self.on_cancel).pack(side=tk.LEFT, padx=5)
        
        self.parent = parent

    def generate_summary(self):
        """自动生成简介"""
        # 这里可以调用AI生成简介
        # 暂时显示提示信息
        messagebox.showinfo("提示", "自动生成简介功能需要在实际使用时连接AI模型。", parent=self)

    def on_ok(self):
        try:
            chapter_num = float(self.num_var.get())
            chapter_title = self.title_var.get().strip()
            chapter_summary = self.summary_text.get(1.0, tk.END).strip()
            
            self.result = (chapter_num, chapter_title, chapter_summary)
            self.destroy()
        except ValueError:
            messagebox.showerror("错误", "章节号必须是数字！", parent=self)

    def on_cancel(self):
        self.result = None
        self.destroy()


class ContinuePreviewDialog(tk.Toplevel):
    """续写内容预览对话框"""
    
    def __init__(self, parent, title, content):
        super().__init__(parent)
        self.title(title)
        self.geometry("600x400")
        self.result = False
        self.transient(parent)
        self.grab_set()
        
        # 内容预览
        self.content_text = scrolledtext.ScrolledText(self, wrap=tk.WORD, height=20)
        self.content_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.content_text.insert(1.0, content)
        self.content_text.config(state=tk.DISABLED)
        
        # 按钮
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="追加", command=self.on_append).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=self.on_cancel).pack(side=tk.LEFT, padx=5)

    def on_append(self):
        self.result = True
        self.destroy()

    def on_cancel(self):
        self.result = False
        self.destroy()


class InfoDialog(tk.Toplevel):
    """信息显示对话框"""
    
    def __init__(self, parent, title, content):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x400")
        self.transient(parent)
        self.grab_set()
        
        # 内容显示
        self.content_text = scrolledtext.ScrolledText(self, wrap=tk.WORD, height=20)
        self.content_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.content_text.insert(1.0, content)
        self.content_text.config(state=tk.DISABLED)
        
        # 关闭按钮
        ttk.Button(self, text="关闭", command=self.destroy).pack(pady=10)


if __name__ == "__main__":
    app = NovelApp()
    app.run()
