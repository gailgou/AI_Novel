from typing import Optional, List, Dict
from datetime import datetime
from src.utils import Chapter, Outline, Novel
from src.models import BaseModel


class ChapterManager:
    """章节管理类"""
    
    def __init__(self, model: BaseModel):
        self.model = model
    
    def generate_chapter_list(self, outline: Outline, volume_num: Optional[int] = None) -> List[Dict[str, str]]:
        """
        生成章节列表
        
        Args:
            outline: 小说大纲
            volume_num: 卷号（可选，为None则生成所有卷）
            
        Returns:
            章节列表，每个元素包含chapter_num, title, summary
        """
        prompt = self._build_chapter_list_prompt(outline, volume_num)
        response = self.model.generate(prompt)
        
        if response:
            return self._parse_chapter_list(response)
        
        return []
    
    def generate_chapter_summary(self, outline: Outline, novel: Novel, 
                               chapter_num: int, chapter_title: str) -> Optional[str]:
        """
        生成章节简介
        
        Args:
            outline: 小说大纲
            novel: 小说对象
            chapter_num: 章节号
            chapter_title: 章节标题
            
        Returns:
            章节简介，失败时返回None
        """
        prompt = self._build_chapter_summary_prompt(outline, novel, chapter_num, chapter_title)
        return self.model.generate(prompt)
    
    def modify_chapter_summary(self, original_summary: str, modification_prompt: str) -> Optional[str]:
        """
        修改章节简介
        
        Args:
            original_summary: 原始章节简介
            modification_prompt: 修改提示词
            
        Returns:
            修改后的章节简介，失败时返回None
        """
        prompt = f"请根据以下要求修改章节简介：\n"
        prompt += f"修改要求：{modification_prompt}\n\n"
        prompt += f"原始简介：{original_summary}\n\n"
        prompt += "请保持简介的完整性和连贯性，字数控制在100-200字。"
        
        return self.model.generate(prompt)
    
    def generate_chapter_content(self, outline: Outline, novel: Novel, 
                               chapter_num: int, chapter_title: str, 
                               chapter_summary: str, target_length: int = 2000) -> Optional[str]:
        """
        生成章节内容
        
        Args:
            outline: 小说大纲
            novel: 小说对象
            chapter_num: 章节号
            chapter_title: 章节标题
            chapter_summary: 章节简介
            target_length: 目标字数
            
        Returns:
            章节内容，失败时返回None
        """
        prompt = self._build_chapter_content_prompt(outline, novel, chapter_num, chapter_title, 
                                                   chapter_summary, target_length)
        return self.model.generate(prompt)
    
    def modify_chapter_content(self, original_content: str, modification_prompt: str) -> Optional[str]:
        """
        修改章节内容
        
        Args:
            original_content: 原始章节内容
            modification_prompt: 修改提示词
            
        Returns:
            修改后的章节内容，失败时返回None
        """
        prompt = f"请根据以下要求修改章节内容：\n"
        prompt += f"修改要求：{modification_prompt}\n\n"
        prompt += f"原始内容：{original_content[:2000]}...\n\n"  # 只发送前2000字
        prompt += "请保持内容的连贯性和风格一致性，不要改变原有的主要情节。"
        
        return self.model.generate(prompt)
    
    def continue_chapter(self, outline: Outline, novel: Novel, 
                        chapter_num: int, continue_prompt: str = "") -> Optional[str]:
        """
        续写章节内容
        
        Args:
            outline: 小说大纲
            novel: 小说对象
            chapter_num: 章节号
            continue_prompt: 续写提示词
            
        Returns:
            续写的内容，失败时返回None
        """
        chapter = next((c for c in novel.chapters if c.chapter_num == chapter_num), None)
        if not chapter:
            print("错误：章节不存在")
            return None
        
        prompt = f"请续写以下章节内容：\n"
        prompt += f"章节标题：{chapter.title}\n\n"
        prompt += f"已写内容：{chapter.content[-2000:]}...\n\n"  # 只发送最后2000字
        
        if continue_prompt:
            prompt += f"续写要求：{continue_prompt}\n\n"
        
        prompt += "请保持风格一致，情节连贯，字数约1000字。"
        
        continuation = self.model.generate(prompt)
        if continuation:
            return continuation
        
        return None
    
    def _build_chapter_list_prompt(self, outline: Outline, volume_num: Optional[int]) -> str:
        """构建生成章节列表的提示词"""
        prompt = "请根据以下大纲生成章节列表：\n\n"
        
        # 添加主线剧情
        prompt += "【主线剧情】\n"
        prompt += f"{outline.main_story[:500]}\n\n"  # 只使用前500字
        
        # 添加分卷信息
        prompt += "【分卷剧情】\n"
        volumes_to_use = outline.volumes
        if volume_num is not None:
            volumes_to_use = [v for v in outline.volumes if v.volume_num == volume_num]
        
        for volume in volumes_to_use[:3]:  # 最多使用3卷
            prompt += f"第{volume.volume_num}卷：{volume.title}\n"
            prompt += f"{volume.summary[:200]}\n\n"
        
        # 添加人物设定
        prompt += "【主要人物】\n"
        for character in outline.characters[:3]:  # 最多使用3个角色
            prompt += f"{character.name}：{character.description[:100]}\n"
        
        prompt += "\n请为以上内容生成章节列表，每个章节包括：\n"
        prompt += "1. 章节号（如：1.1, 1.2...）\n"
        prompt += "2. 章节标题\n"
        prompt += "3. 章节简介（约50字）\n\n"
        prompt += "格式要求：\n"
        prompt += "章节号：标题\n"
        prompt += "简介：...\n\n"
        prompt += "每卷至少5个章节。"
        
        return prompt
    
    def _build_chapter_summary_prompt(self, outline: Outline, novel: Novel, 
                                    chapter_num: int, chapter_title: str) -> str:
        """构建生成章节简介的提示词"""
        prompt = f"请为《{novel.name}》的第{chapter_num}章《{chapter_title}》生成章节简介。\n\n"
        
        # 添加大纲信息
        prompt += "【小说大纲】\n"
        prompt += f"主线剧情：{outline.main_story[:300]}\n\n"
        
        # 添加已有的章节信息（如果有）
        previous_chapters = [c for c in novel.chapters if c.chapter_num < chapter_num]
        if previous_chapters:
            prompt += "【已写章节】\n"
            for chapter in previous_chapters[-2:]:  # 只显示最近2章
                prompt += f"第{chapter.chapter_num}章《{chapter.title}》：{chapter.summary[:100]}\n"
            prompt += "\n"
        
        prompt += "请生成约100-200字的章节简介，简要描述本章的主要内容和情节发展。"
        
        return prompt
    
    def _build_chapter_content_prompt(self, outline: Outline, novel: Novel, 
                                    chapter_num: int, chapter_title: str, 
                                    chapter_summary: str, target_length: int) -> str:
        """构建生成章节内容的提示词"""
        prompt = f"请创作《{novel.name}》的第{chapter_num}章《{chapter_title}》。\n\n"
        
        # 添加章节简介
        prompt += "【本章简介】\n"
        prompt += f"{chapter_summary}\n\n"
        
        # 添加大纲信息
        prompt += "【小说大纲】\n"
        prompt += f"主线剧情：{outline.main_story[:500]}\n\n"
        
        prompt += "【人物设定】\n"
        for character in outline.characters[:5]:
            prompt += f"{character.name}：{character.personality}。{character.background[:100]}\n"
        prompt += "\n"
        
        # 添加已有的章节内容（如果有）
        previous_chapters = [c for c in novel.chapters if c.chapter_num < chapter_num]
        if previous_chapters:
            prompt += "【前文回顾】\n"
            for chapter in previous_chapters[-1:]:  # 只显示最近1章
                prompt += f"第{chapter.chapter_num}章结尾：{chapter.content[-300:]}...\n"
            prompt += "\n"
        
        prompt += f"请创作约{target_length}字的章节内容，要求：\n"
        prompt += "1. 语言生动，情节连贯\n"
        prompt += "2. 符合人物设定，不要OOC（人设崩坏）\n"
        prompt += "3. 按照章节简介的内容进行创作\n"
        prompt += "4. 保持小说的风格一致性\n"
        prompt += "5. 结尾要留有悬念，吸引读者继续阅读"
        
        return prompt
    
    def _parse_chapter_list(self, response: str) -> List[Dict[str, str]]:
        """解析章节列表响应"""
        chapters = []
        lines = response.split('\n')
        
        current_chapter = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 匹配章节号和标题
            if line.startswith("第") and "章：" in line:
                if current_chapter:
                    chapters.append(current_chapter)
                chapter_part, title = line.split("章：", 1)
                chapter_num_str = chapter_part.replace("第", "")
                try:
                    chapter_num = float(chapter_num_str)  # 支持1.1格式
                except ValueError:
                    chapter_num = len(chapters) + 1
                current_chapter = {"chapter_num": chapter_num, "title": title.strip(), "summary": ""}
            elif line.startswith("简介：") and current_chapter:
                summary = line[3:].strip()
                current_chapter["summary"] = summary
        
        if current_chapter:
            chapters.append(current_chapter)
        
        return chapters
    
    def create_chapter(self, chapter_num: int, title: str, summary: str, content: str = "") -> Chapter:
        """创建章节对象"""
        now = datetime.now().isoformat()
        return Chapter(
            chapter_num=chapter_num,
            title=title,
            summary=summary,
            content=content,
            status="draft",
            created_at=now,
            updated_at=now
        )
    
    def update_chapter(self, chapter: Chapter, **kwargs) -> Chapter:
        """更新章节对象"""
        for key, value in kwargs.items():
            if hasattr(chapter, key):
                setattr(chapter, key, value)
        chapter.updated_at = datetime.now().isoformat()
        return chapter
    
    @staticmethod
    def display_chapter(chapter: Chapter, show_content: bool = True):
        """显示章节内容"""
        print("\n" + "="*50)
        print(f"第{chapter.chapter_num}章：{chapter.title}")
        print("="*50)
        
        print("\n【章节简介】")
        print("-"*30)
        print(chapter.summary)
        
        if show_content and chapter.content:
            print("\n【章节内容】")
            print("-"*30)
            # 显示前300字作为预览
            preview = chapter.content[:600]
            print(preview)
            if len(chapter.content) > 600:
                print("\n...（内容过长，显示前600字）")
        
        print(f"\n状态：{chapter.status}")
        print(f"创建时间：{chapter.created_at[:19]}")
        print(f"更新时间：{chapter.updated_at[:19]}")
        print("\n" + "="*50)
    
    @staticmethod
    def display_chapter_list(chapters: List[Chapter]):
        """显示章节列表"""
        if not chapters:
            print("\n暂无章节")
            return
        
        print("\n" + "="*50)
        print("章节列表")
        print("="*50)
        
        for i, chapter in enumerate(chapters, 1):
            status_icon = "✓" if chapter.status == "confirmed" else "○"
            print(f"{i:2d}. {status_icon} 第{chapter.chapter_num}章：{chapter.title}")
            print(f"     {chapter.summary[:50]}..." if chapter.summary else "     无简介")
            
            if i % 3 == 0:
                input("\n按回车继续...")
        
        print("\n" + "="*50)
