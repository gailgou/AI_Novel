#!/usr/bin/env python3
"""AI小说自动生成助手 - 现代化桌面端应用"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font
import os
import sys
import threading
from typing import Optional, List

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import Config
from src.core import NovelManager
from src.utils import Outline


class AutoGenerateApp:
    """AI小说自动生成助手"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("✨ AI小说自动生成助手")
        self.root.geometry("1200x900")
        self.root.minsize(1000, 700)
        self.root.configure(bg='#f5f7fa')
        
        # 初始化管理器
        self.config = Config()
        self.manager = NovelManager(self.config)
        self.generated_data = None  # 存储自动生成的数据
        
        # 设置字体
        self.setup_fonts()
        
        # 创建主界面
        self.create_initial_view()
        
        # 检查API配置
        self.check_api_config()
        
    def setup_fonts(self):
        """设置应用字体"""
        self.title_font = font.Font(family='Microsoft YaHei', size=16, weight='bold')
        self.subtitle_font = font.Font(family='Microsoft YaHei', size=12, weight='bold')
        self.normal_font = font.Font(family='Microsoft YaHei', size=10)
        self.small_font = font.Font(family='Microsoft YaHei', size=9)
        self.bold_font = font.Font(family='Microsoft YaHei', size=10, weight='bold')
        
    def check_api_config(self):
        """检查API配置"""
        default_model = self.config.get_default_model()
        if not self.config.is_configured(default_model):
            self.show_error("API配置未完成", 
                          "请先在配置文件中添加API密钥后再使用自动生成功能。\n\n" 
                          "配置文件路径: config/config.yaml")
            return False
        
        # 初始化模型
        try:
            self.manager.initialize_model(default_model)
            return True
        except Exception as e:
            self.show_error("模型初始化失败", str(e))
            return False
    
    def create_initial_view(self):
        """创建初始输入界面"""
        # 清除现有界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 主容器
        main_container = ttk.Frame(self.root, padding=20)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 标题区域
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill=tk.X, pady=(0, 30))
        
        title_label = ttk.Label(title_frame, text="✨ AI小说自动生成助手", 
                               font=self.title_font, foreground='#2c3e50')
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame, 
                                  text="只需输入参考作品，AI自动为您生成小说名和完整大纲",
                                  font=self.subtitle_font, foreground='#7f8c8d')
        subtitle_label.pack(pady=(10, 0))
        
        # 输入区域
        input_frame = ttk.LabelFrame(main_container, text="📚 参考作品信息", padding=20)
        input_frame.pack(fill=tk.X, pady=10)
        
        # 参考作品
        ref_label = ttk.Label(input_frame, text="参考作品（用逗号分隔）:", 
                              font=self.bold_font)
        ref_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.ref_works_text = scrolledtext.ScrolledText(input_frame, wrap=tk.WORD, 
                                                        height=4, font=self.normal_font)
        self.ref_works_text.pack(fill=tk.X, pady=5)
        self.ref_works_text.insert(1.0, "鬼灭之刃")
        self.ref_works_text.bind('<FocusIn>', self.on_ref_works_focus)
        
        # 关键角色个数
        character_count_label = ttk.Label(input_frame, text="👥 关键角色个数:", 
                              font=self.bold_font)
        character_count_label.pack(anchor=tk.W, pady=(15, 5))
        self.character_count_var = tk.StringVar(value="4")
        character_count_spin = ttk.Spinbox(input_frame, from_=1, to=20, 
                                   textvariable=self.character_count_var, width=10,
                                   font=self.normal_font)
        character_count_spin.pack(anchor=tk.W, pady=5)
        
        # 额外提示
        extra_label = ttk.Label(input_frame, text="💡 可以补充风格或主题（例如：科幻悬疑，现实主义）:", 
                              font=self.bold_font)
        extra_label.pack(anchor=tk.W, pady=(15, 5))
        
        self.extra_info_var = tk.StringVar()
        self.extra_info_entry = ttk.Entry(input_frame, textvariable=self.extra_info_var, 
                                          font=self.normal_font)
        self.extra_info_entry.pack(fill=tk.X, pady=5)
        self.extra_info_entry.insert(0, "古风仙侠，热血励志")
        
        # 自定义提示词
        custom_prompt_label = ttk.Label(input_frame, text="✍️ 自定义提示词（可选）:", 
                                      font=self.bold_font)
        custom_prompt_label.pack(anchor=tk.W, pady=(15, 5))
        
        self.custom_prompt_text = scrolledtext.ScrolledText(input_frame, wrap=tk.WORD, 
                                                           height=3, font=self.normal_font)
        self.custom_prompt_text.pack(fill=tk.X, pady=5)
        self.custom_prompt_text.insert(1.0, "例如：主角性格要坚韧不拔，结局要有反转")
        self.custom_prompt_text.bind('<FocusIn>', self.on_custom_prompt_focus)
        
        # 高级选项
        advanced_frame = ttk.LabelFrame(main_container, text="⚙️ 高级选项", padding=20)
        advanced_frame.pack(fill=tk.X, pady=10)
        
        # 章节数量
        chapter_frame = ttk.Frame(advanced_frame)
        chapter_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(chapter_frame, text="建议章节数量:", font=self.bold_font).pack(side=tk.LEFT)
        self.chapter_count_var = tk.StringVar(value="30")
        chapter_spin = ttk.Spinbox(chapter_frame, from_=10, to=100, 
                                   textvariable=self.chapter_count_var, width=10,
                                   font=self.normal_font)
        chapter_spin.pack(side=tk.LEFT, padx=10)
        
        # 大纲详细程度
        detail_frame = ttk.Frame(advanced_frame)
        detail_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(detail_frame, text="大纲详细程度:", font=self.bold_font).pack(side=tk.LEFT)
        self.detail_var = tk.StringVar(value="详细")
        detail_combobox = ttk.Combobox(detail_frame, textvariable=self.detail_var, 
                                       values=["简洁", "详细", "非常详细"], width=15,
                                       font=self.normal_font)
        detail_combobox.pack(side=tk.LEFT, padx=10)
        
        # 生成按钮
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=tk.X, pady=30)
        
        self.generate_btn = ttk.Button(button_frame, text="✨ 开始自动生成", 
                                      command=self.start_generation)
        self.generate_btn.pack(side=tk.LEFT)
        
        ttk.Button(button_frame, text="📋 查看已有小说", 
                  command=self.show_existing_novels).pack(side=tk.RIGHT)
        
        # 创建样式
        self.create_styles()
    
    def create_styles(self):
        """创建界面样式"""
        style = ttk.Style()
        style.configure('Accent.TButton', foreground='#ffffff', background='#3498db',
                        font=self.bold_font)
        style.configure('Success.TButton', foreground='#ffffff', background='#27ae60',
                        font=self.bold_font)
        style.configure('Warning.TButton', foreground='#ffffff', background='#e67e22',
                        font=self.bold_font)
        style.configure('Danger.TButton', foreground='#ffffff', background='#e74c3c',
                        font=self.bold_font)
        
    def on_ref_works_focus(self, event):
        """参考作品输入框获取焦点时的处理"""
        if self.ref_works_text.get(1.0, tk.END).strip() == "例如：《红楼梦》,《三体》,《百年孤独》":
            self.ref_works_text.delete(1.0, tk.END)
    
    def on_custom_prompt_focus(self, event):
        """自定义提示词输入框获取焦点时的处理"""
        if self.custom_prompt_text.get(1.0, tk.END).strip() == "例如：主角性格要坚韧不拔，结局要有反转":
            self.custom_prompt_text.delete(1.0, tk.END)
    
    def update_status(self, message):
        """更新状态消息"""
        self.root.title(f"✨ AI小说自动生成助手 - {message}")
        self.root.update_idletasks()
    
    def show_error(self, title, message):
        """显示错误消息"""
        messagebox.showerror(title, message)
    
    def show_info(self, title, message):
        """显示信息消息"""
        messagebox.showinfo(title, message)
    
    def show_warning(self, title, message):
        """显示警告消息"""
        messagebox.showwarning(title, message)
    
    def start_generation(self):
        """开始自动生成流程"""
        ref_works = self.ref_works_text.get(1.0, tk.END).strip()
        extra_info = self.extra_info_var.get().strip()
        custom_prompt = self.custom_prompt_text.get(1.0, tk.END).strip()
        
        if not ref_works or ref_works == "例如：《红楼梦》,《三体》,《百年孤独》":
            self.show_error("输入不完整", "请至少输入一部参考作品！")
            return
        
        # 验证API配置
        if not self.check_api_config():
            return
        
        self.update_status("🎭 AI正在分析参考作品并生成小说...")
        self.generate_btn.config(state=tk.DISABLED)
        
        def run_generation():
            """在后台线程执行生成"""
            import time
            total_start_time = time.time()
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] =============== 开始小说自动生成流程 ===============")
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 输入参考作品：{ref_works}")
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 输入风格信息：{extra_info}")
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 输入自定义提示词：{custom_prompt}")
            
            try:
                # 生成小说名称候选
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ---------------- 步骤1：生成小说名称候选 ----------------")
                novel_names = self.generate_novel_names(ref_works, extra_info)
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 生成的小说名称候选：{novel_names}")
                
                # 选择最适合的小说名
                best_name = novel_names[0] if novel_names else "AI生成的小说"
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 选择的最佳小说名：{best_name}")
                
                # 生成完整大纲
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ---------------- 步骤2：生成完整小说大纲 ----------------")
                outline = self.generate_novel_outline(best_name, ref_works, extra_info, custom_prompt)
                
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 大纲对象生成状态：{'成功' if outline else '失败'}")
                
                if outline:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 准备保存生成结果...")
                    
                    # 自动生成角色人物志
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ---------------- 步骤3：自动生成角色人物志 ----------------")
                    try:
                        # 获取角色个数
                        character_count = int(self.character_count_var.get())
                    except:
                        character_count = 4
                    
                    character_prompt = f"请为小说《{best_name}》生成{character_count}个主要角色的详细设定，包括："
                    character_prompt += "姓名、性格、背景、外貌特征、能力/特长等信息。\n"
                    character_prompt += "请用清晰的格式输出每个角色的信息。"
                    
                    characters = self.manager.outline_manager.model.generate(character_prompt)
                    
                    self.generated_data = {
                        'name': best_name,
                        'all_names': novel_names,
                        'outline': outline,
                        'characters': characters,
                        'reference_works': ref_works,
                        'extra_info': extra_info
                    }
                    
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 生成结果保存成功，准备展示预览界面")
                    self.root.after(0, self.show_preview_view)
                    self.root.after(0, lambda: self.update_status("✅ 生成完成！"))
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 生成流程总耗时：{time.time() - total_start_time:.2f}秒")
                else:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 未能生成有效的小说大纲")
                    self.root.after(0, lambda: self.show_error("生成失败", "AI未能生成有效的小说大纲。"))
            except Exception as e:
                # 创建一个本地变量来捕获异常
                error_msg = str(e)
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [CRITICAL] 生成流程发生严重错误：{error_msg}")
                import traceback
                traceback.print_exc()
                self.root.after(0, lambda msg=error_msg: self.show_error("生成出错", f"生成过程中发生错误：{msg}"))
            finally:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] =============== 生成流程结束 ===============")
                self.root.after(0, lambda: self.generate_btn.config(state=tk.NORMAL))
        
        threading.Thread(target=run_generation, daemon=True).start()
    
    def generate_novel_names(self, ref_works, extra_info):
        """生成小说名称候选"""
        import time
        start_time = time.time()
        
        prompt = f"基于参考作品：{ref_works}"
        if extra_info:
            prompt += f"，风格：{extra_info}"
        prompt += "\n\n请为新小说生成5个原创且有吸引力的中文书名，每个书名一行，不需要编号和标点。"
        
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始生成小说名称候选")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 参考作品：{ref_works}")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 风格信息：{extra_info}")
        
        try:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 发送AI请求生成小说名称...")
            response = self.manager.outline_manager.model.generate(prompt)
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] AI响应接收成功")
            
            if response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 响应内容长度：{len(response)}字符")
                lines = [line.strip() for line in response.split('\n') if line.strip()]
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 响应分割为{len(lines)}行")
                
                # 提取书名（去掉编号等）
                names = []
                for i, line in enumerate(lines[:5], 1):  # 最多5个
                    # 去掉可能的编号
                    if line.startswith(('1.', '2.', '3.', '4.', '5.', '、', '.', '）')):
                        name = line.split(' ', 1)[-1].split('、')[-1].strip()
                    else:
                        name = line.strip()
                    if name and len(name) > 2 and len(name) < 20:
                        names.append(name)
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 提取到书名 {i}：{name}")
                
                result = names[:5] if names else ["AI创作的小说"]
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 最终书名候选：{result}")
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 小说名称生成完成，耗时：{time.time() - start_time:.2f}秒")
                return result
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] AI响应为空")
        except Exception as e:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 生成小说名称失败：{str(e)}")
            import traceback
            traceback.print_exc()
        
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 返回默认书名候选：['AI生成的小说']")
        return ["AI生成的小说"]
    
    def generate_novel_outline(self, novel_name, ref_works, extra_info, custom_prompt=""):
        """生成完整小说大纲"""
        import time
        start_time = time.time()
        
        detail_level = self.detail_var.get()
        chapter_count = int(self.chapter_count_var.get())
        
        detail_prompt = {
            "简洁": "保持简洁的要点",
            "详细": "提供详细的分卷和章节说明",
            "非常详细": "提供非常详细的分卷、章节和人物设定"
        }[detail_level]
        
        prompt = f"小说名称：{novel_name}"
        prompt += f"\n参考作品：{ref_works}"
        if extra_info:
            prompt += f"\n风格/主题：{extra_info}"
        prompt += f"\n章节数量：建议{chapter_count}章左右"
        prompt += f"\n详细程度：{detail_prompt}"
        prompt += "\n\n请生成一份完整的小说大纲，包含以下部分："
        prompt += "\n\n1. 主线剧情：小说的核心故事线和主题"
        prompt += "\n\n2. 分卷剧情：将小说分为3-5卷，每卷要有标题和详细内容梗概"
        prompt += "\n\n3. 人物设定：主要人物的姓名、身份和性格特点"
        prompt += "\n\n4. 核心冲突：小说中的主要冲突和转折点"
        prompt += "\n\n5. 结局展望：小说的可能结局和主题升华"
        prompt += "\n\n请用清晰的中文格式输出，结构分明，逻辑清晰。"
        if custom_prompt:
            prompt += f"\n\n用户额外要求：{custom_prompt}"
        
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始生成小说大纲")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 小说名称：{novel_name}")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 参考作品：{ref_works}")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 风格信息：{extra_info}")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 章节数量：{chapter_count}")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 详细程度：{detail_level}")
        
        try:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 发送AI请求生成小说大纲...")
            response = self.manager.outline_manager.model.generate(prompt)
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] AI响应接收成功")
            
            if response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 响应内容长度：{len(response)}字符")
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] API返回大纲内容：")
                print(response)
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 小说大纲生成完成，耗时：{time.time() - start_time:.2f}秒")
                return response
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] AI响应为空")
        except Exception as e:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 生成小说大纲失败：{str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"大纲生成失败：{str(e)}")
        
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 返回None，未能生成有效大纲")
        return None
    
    def show_preview_view(self):
        """展示生成结果预览界面"""
        if not self.generated_data:
            return
        
        # 清除现有界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 主容器
        main_container = ttk.Frame(self.root, padding=20)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 标题区域
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(title_frame, text="📋 生成结果预览", 
                               font=self.title_font, foreground='#2c3e50')
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame, 
                                  text="预览AI生成的小说名和大纲，确认无误后点击保存",
                                  font=self.subtitle_font, foreground='#7f8c8d')
        subtitle_label.pack(pady=(5, 0))
        
        # 内容容器
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左半部分：小说信息
        left_frame = ttk.Frame(content_frame, width=400)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 20))
        
        # 小说名称
        name_frame = ttk.LabelFrame(left_frame, text="📖 小说名称", padding=15)
        name_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.selected_name_var = tk.StringVar(value=self.generated_data['name'])
        name_combobox = ttk.Combobox(name_frame, textvariable=self.selected_name_var, 
                                     values=self.generated_data['all_names'], 
                                     font=self.bold_font, width=40, state='readonly')
        name_combobox.pack(fill=tk.X)
        
        # 自定义名称输入
        custom_frame = ttk.Frame(name_frame)
        custom_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(custom_frame, text="或自定义名称:", font=self.small_font).pack(side=tk.LEFT)
        self.custom_name_var = tk.StringVar()
        custom_entry = ttk.Entry(custom_frame, textvariable=self.custom_name_var, 
                                 font=self.normal_font)
        custom_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        custom_entry.bind('<KeyRelease>', self.on_custom_name_change)
        
        # 作者信息
        author_frame = ttk.LabelFrame(left_frame, text="✍️ 作者信息", padding=15)
        author_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.author_var = tk.StringVar(value="AI创作")
        author_entry = ttk.Entry(author_frame, textvariable=self.author_var, 
                                 font=self.normal_font)
        author_entry.pack(fill=tk.X)
        
        # 题材标签
        genre_frame = ttk.LabelFrame(left_frame, text="🏷️ 题材标签", padding=15)
        genre_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.genre_var = tk.StringVar(value=self.generated_data['extra_info'] or "")
        genre_entry = ttk.Entry(genre_frame, textvariable=self.genre_var, 
                                font=self.normal_font)
        genre_entry.pack(fill=tk.X)
        
        # 操作按钮
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        ttk.Button(button_frame, text="💾 保存为新小说", 
                  command=self.save_generated_novel).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(button_frame, text="🔄 重新生成", 
                  command=self.create_initial_view).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 右半部分：大纲和角色人物志预览
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 标签页控件
        notebook = ttk.Notebook(right_frame)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 大纲标签页
        outline_frame = ttk.Frame(notebook)
        notebook.add(outline_frame, text="📋 完整大纲")
        
        self.outline_preview = scrolledtext.ScrolledText(outline_frame, wrap=tk.WORD, 
                                                         font=self.normal_font)
        self.outline_preview.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 角色人物志标签页
        character_frame = ttk.Frame(notebook)
        notebook.add(character_frame, text="👥 角色人物志")
        
        self.character_preview = scrolledtext.ScrolledText(character_frame, wrap=tk.WORD, 
                                                           font=self.normal_font)
        self.character_preview.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 填充内容
        self.fill_outline_preview()
        self.fill_character_preview()
        
        # 重新生成按钮
        regenerate_frame = ttk.Frame(right_frame)
        regenerate_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(regenerate_frame, text="🔄 重新生成大纲", 
                  command=self.regenerate_outline).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 2))
        
        ttk.Button(regenerate_frame, text="🔄 重新生成角色", 
                  command=self.regenerate_characters).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(2, 5))
    
    def on_custom_name_change(self, event):
        """自定义名称变化时更新选中名称"""
        custom_name = self.custom_name_var.get().strip()
        if custom_name:
            self.selected_name_var.set(custom_name)
    
    def fill_outline_preview(self):
        """填充大纲预览内容"""
        outline_content = self.generated_data['outline']
        content = f"📖 小说：{self.generated_data['name']}\n\n"
        content += "📋 完整大纲\n"
        content += "----------------------------------------"
        content += f"\n{outline_content}\n"
        
        self.outline_preview.delete(1.0, tk.END)
        self.outline_preview.insert(1.0, content)
        self.outline_preview.config(state=tk.DISABLED)
    
    def fill_character_preview(self):
        """填充角色人物志预览内容"""
        # 检查是否已有生成的角色信息
        if 'characters' in self.generated_data and self.generated_data['characters']:
            content = self.generated_data['characters']
        else:
            # 默认占位内容
            content = "👥 角色人物志\n"
            content += "----------------------------------------\n"
            content += "角色信息将在这里展示...\n"
            content += "\n您可以点击'重新生成角色'按钮来生成详细的角色设定。\n"
        
        self.character_preview.delete(1.0, tk.END)
        self.character_preview.insert(1.0, content)
        self.character_preview.config(state=tk.DISABLED)
    
    def regenerate_outline(self):
        """重新生成大纲"""
        novel_name = self.selected_name_var.get().strip()
        if not novel_name:
            self.show_error("错误", "请先选择或输入小说名称！")
            return
        
        ref_works = self.generated_data['reference_works']
        extra_info = self.generated_data['extra_info']
        custom_prompt = ""
        
        print(f"[DEBUG] 开始重新生成大纲，小说名称: {novel_name}")
        print(f"[DEBUG] 参考作品: {ref_works}")
        print(f"[DEBUG] 额外信息: {extra_info}")
        
        def run_regenerate():
            try:
                print("[DEBUG] 调用 generate_novel_outline 方法...")
                outline = self.generate_novel_outline(novel_name, ref_works, extra_info, custom_prompt)
                print(f"[DEBUG] 大纲生成完成，结果长度: {len(outline) if outline else 0}")
                print(f"[DEBUG] 大纲内容预览: {outline[:200]}..." if outline else "[DEBUG] 大纲生成失败")
                
                if outline:
                    self.generated_data['outline'] = outline
                    print("[DEBUG] 大纲已保存到 generated_data")
                    self.fill_outline_preview()
                    print("[DEBUG] 大纲预览已更新")
                    self.show_info("成功", "大纲已重新生成！")
                else:
                    self.show_error("失败", "大纲生成失败，请重试！")
            except Exception as e:
                print(f"[ERROR] 重新生成大纲时发生错误: {str(e)}")
                self.show_error("错误", f"重新生成大纲时发生错误：{str(e)}")
        
        threading.Thread(target=run_regenerate, daemon=True).start()
    
    def regenerate_characters(self):
        """重新生成角色人物志"""
        novel_name = self.selected_name_var.get().strip()
        if not novel_name:
            self.show_error("错误", "请先选择或输入小说名称！")
            return
        
        # 获取角色个数
        try:
            character_count = int(self.character_count_var.get())
        except:
            character_count = 4
        
        print(f"[DEBUG] 开始重新生成角色人物志，小说名称: {novel_name}")
        print(f"[DEBUG] 角色个数: {character_count}")
        
        def run_regenerate():
            try:
                # 生成角色信息的提示词
                prompt = f"请为小说《{novel_name}》生成{character_count}个主要角色的详细设定，包括："
                prompt += "姓名、性格、背景、外貌特征、能力/特长等信息。\n"
                prompt += "请用清晰的格式输出每个角色的信息。"
                
                print(f"[DEBUG] 角色生成提示词: {prompt}")
                response = self.manager.outline_manager.model.generate(prompt)
                print(f"[DEBUG] API 返回的角色人物志: {response}")
                
                if response:
                    # 保存到 generated_data
                    self.generated_data['characters'] = response
                    print("[DEBUG] 角色人物志已保存到 generated_data")
                    # 更新角色预览
                    self.fill_character_preview()
                    print("[DEBUG] 角色预览已更新")
                    self.show_info("成功", "角色人物志已重新生成！")
                else:
                    self.show_error("失败", "角色人物志生成失败，请重试！")
            except Exception as e:
                print(f"[ERROR] 重新生成角色时发生错误: {str(e)}")
                self.show_error("错误", f"重新生成角色时发生错误：{str(e)}")
        
        threading.Thread(target=run_regenerate, daemon=True).start()
    
    def save_generated_novel(self):
        """保存生成的小说"""
        novel_name = self.selected_name_var.get().strip()
        author = self.author_var.get().strip() or "AI创作"
        genre = self.genre_var.get().strip() or ""
        
        if not novel_name:
            self.show_error("保存失败", "请输入小说名称！")
            return
        
        try:
            # 创建 data 文件夹（如果不存在）
            import os
            data_dir = os.path.join(os.getcwd(), 'data')
            os.makedirs(data_dir, exist_ok=True)
            
            # 创建小说
            self.manager.create_novel(novel_name, author, genre)
            
            # 设置大纲
            self.manager.set_outline(self.generated_data['outline'])
            
            # 保存小说
            self.manager.save_current_novel()
            
            # 保存大纲文件到 data 文件夹
            outline_path = os.path.join(data_dir, f"{novel_name}_大纲.txt")
            with open(outline_path, 'w', encoding='utf-8') as f:
                f.write(self.generated_data['outline'])
            
            # 保存角色人物志文件到 data 文件夹
            character_path = os.path.join(data_dir, f"{novel_name}_角色人物志.txt")
            with open(character_path, 'w', encoding='utf-8') as f:
                # 从 generated_data 中获取角色信息
                if 'characters' in self.generated_data and self.generated_data['characters']:
                    f.write(self.generated_data['characters'])
                else:
                    f.write("角色人物志待生成")
            
            self.show_info("保存成功", f"小说《{novel_name}》已成功保存！\n\n" 
                          f"作者：{author}\n" 
                          f"题材：{genre or '未分类'}\n\n" 
                          f"大纲和角色人物志已保存到 data 文件夹\n\n" 
                          f"接下来可以继续编写章节内容。")
            
            # 询问是否继续生成
            if messagebox.askyesno("继续创作", "是否继续生成其他小说？"):
                self.create_initial_view()
            else:
                # 打开主应用
                self.root.destroy()
                import run_desktop_app
        except Exception as e:
            self.show_error("保存失败", f"保存过程中发生错误：{str(e)}")
    
    def show_existing_novels(self):
        """显示已有小说"""
        self.root.destroy()
        import run_desktop_app
    
    def run(self):
        """运行应用"""
        self.root.mainloop()


if __name__ == "__main__":
    app = AutoGenerateApp()
    app.run()