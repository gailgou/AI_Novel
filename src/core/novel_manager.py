from typing import Optional, List, Dict
from datetime import datetime
from src.utils import Novel, Outline, Chapter, DataPersistence
from src.core.outline_manager import OutlineManager
from src.core.chapter_manager import ChapterManager
from src.models import BaseModel, DoubaoModel, DeepSeekModel
from src.utils import Config


class NovelManager:
    """小说管理类，整合所有小说创作功能"""
    
    def __init__(self, config: Config):
        self.config = config
        self.data_persistence = DataPersistence(config)
        self.current_novel: Optional[Novel] = None
        self.current_model: Optional[BaseModel] = None
        self.outline_manager: Optional[OutlineManager] = None
        self.chapter_manager: Optional[ChapterManager] = None
    
    def initialize_model(self, model_name: str) -> bool:
        """
        初始化AI模型
        
        Args:
            model_name: 模型名称（doubao 或 deepseek）
            
        Returns:
            初始化成功返回True，失败返回False
        """
        api_key = self.config.get_api_key(model_name)
        base_url = self.config.get_api_base_url(model_name)
        
        if not api_key:
            print(f"错误：{model_name} API密钥未配置")
            return False
        
        try:
            if model_name == "doubao":
                self.current_model = DoubaoModel(api_key, base_url)
            elif model_name == "deepseek":
                self.current_model = DeepSeekModel(api_key, base_url)
            else:
                print(f"错误：不支持的模型 {model_name}")
                return False
            
            self.outline_manager = OutlineManager(self.current_model)
            self.chapter_manager = ChapterManager(self.current_model)
            
            print(f"已切换到{self.current_model.get_name()}模型")
            return True
        
        except Exception as e:
            print(f"初始化模型失败: {e}")
            return False
    
    def create_novel(self, name: str, author: str = "", genre: str = "") -> Optional[Novel]:
        """
        创建新小说
        
        Args:
            name: 小说名称
            author: 作者名
            genre: 题材
            
        Returns:
            创建的小说对象，失败时返回None
        """
        # 检查小说是否已存在
        existing_novel = self.data_persistence.load_novel(name)
        if existing_novel:
            print(f"错误：小说《{name}》已存在")
            return None
        
        try:
            now = datetime.now().isoformat()
            novel = Novel(
                name=name,
                author=author,
                genre=genre,
                outline=None,
                chapters=[],
                created_at=now,
                updated_at=now
            )
            
            if self.data_persistence.save_novel(novel):
                self.current_novel = novel
                print(f"已创建小说《{name}》")
                return novel
            else:
                print("创建小说失败")
                return None
        
        except Exception as e:
            print(f"创建小说失败: {e}")
            return None
    
    def load_novel(self, name: str) -> Optional[Novel]:
        """
        加载小说
        
        Args:
            name: 小说名称
            
        Returns:
            加载的小说对象，失败时返回None
        """
        try:
            novel = self.data_persistence.load_novel(name)
            if novel:
                self.current_novel = novel
                print(f"已加载小说《{name}》")
                return novel
            else:
                print(f"错误：小说《{name}》不存在")
                return None
        
        except Exception as e:
            print(f"加载小说失败: {e}")
            return None
    
    def save_current_novel(self) -> bool:
        """保存当前小说"""
        if not self.current_novel:
            print("错误：没有当前小说")
            return False
        
        try:
            success = self.data_persistence.save_novel(self.current_novel)
            if success:
                print("小说已保存")
            else:
                print("保存小说失败")
            return success
        
        except Exception as e:
            print(f"保存小说失败: {e}")
            return False
    
    def list_novels(self) -> List[str]:
        """列出所有小说"""
        return self.data_persistence.list_novels()
    
    def set_outline(self, outline: Outline) -> bool:
        """设置小说大纲"""
        if not self.current_novel:
            print("错误：没有当前小说")
            return False
        
        self.current_novel.outline = outline
        self.current_novel.updated_at = datetime.now().isoformat()
        return self.save_current_novel()
    
    def add_chapter(self, chapter: Chapter) -> bool:
        """添加章节"""
        if not self.current_novel:
            print("错误：没有当前小说")
            return False
        
        # 检查章节是否已存在
        existing_chapter = next((c for c in self.current_novel.chapters if c.chapter_num == chapter.chapter_num), None)
        if existing_chapter:
            print(f"错误：第{chapter.chapter_num}章已存在")
            return False
        
        self.current_novel.chapters.append(chapter)
        # 按章节号排序
        self.current_novel.chapters.sort(key=lambda x: x.chapter_num)
        self.current_novel.updated_at = datetime.now().isoformat()
        return self.save_current_novel()
    
    def update_chapter(self, chapter_num: int, **kwargs) -> Optional[Chapter]:
        """更新章节"""
        if not self.current_novel:
            print("错误：没有当前小说")
            return None
        
        chapter = next((c for c in self.current_novel.chapters if c.chapter_num == chapter_num), None)
        if not chapter:
            print(f"错误：第{chapter_num}章不存在")
            return None
        
        for key, value in kwargs.items():
            if hasattr(chapter, key):
                setattr(chapter, key, value)
        
        chapter.updated_at = datetime.now().isoformat()
        self.current_novel.updated_at = datetime.now().isoformat()
        
        if self.save_current_novel():
            return chapter
        else:
            return None
    
    def get_chapter(self, chapter_num: int) -> Optional[Chapter]:
        """获取章节"""
        if not self.current_novel:
            return None
        
        return next((c for c in self.current_novel.chapters if c.chapter_num == chapter_num), None)
    
    def get_latest_chapter(self) -> Optional[Chapter]:
        """获取最新章节"""
        if not self.current_novel or not self.current_novel.chapters:
            return None
        
        return max(self.current_novel.chapters, key=lambda x: x.chapter_num)
    
    def has_outline(self) -> bool:
        """检查是否有大纲"""
        return self.current_novel is not None and self.current_novel.outline is not None
    
    def get_model_name(self) -> str:
        """获取当前模型名称"""
        if self.current_model:
            return self.current_model.get_name()
        return "未选择"
    
    def clear_current(self):
        """清除当前小说选择"""
        self.current_novel = None
    
    def validate_current_state(self, require_novel: bool = True, require_outline: bool = False) -> bool:
        """验证当前状态"""
        if require_novel and not self.current_novel:
            print("错误：请先选择或创建一部小说")
            return False
        
        if require_outline and not self.has_outline():
            print("错误：请先创建小说大纲")
            return False
        
        if not self.current_model:
            print("错误：请先选择AI模型")
            return False
        
        return True
    
    def get_current_novel_info(self) -> Dict[str, str]:
        """获取当前小说信息"""
        if not self.current_novel:
            return {}
        
        return {
            "name": self.current_novel.name,
            "author": self.current_novel.author,
            "genre": self.current_novel.genre,
            "chapters_count": str(len(self.current_novel.chapters)),
            "has_outline": "是" if self.current_novel.outline else "否",
            "created_at": self.current_novel.created_at[:10],
            "updated_at": self.current_novel.updated_at[:10]
        }
