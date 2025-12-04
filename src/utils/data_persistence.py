import os
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from .config import Config


@dataclass
class Character:
    """人物角色设定"""
    name: str
    description: str
    personality: str
    background: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Character':
        return cls(**data)


@dataclass
class Volume:
    """分卷信息"""
    volume_num: int
    title: str
    summary: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Volume':
        return cls(**data)


@dataclass
class Outline:
    """小说大纲"""
    main_story: str
    volumes: List[Volume]
    characters: List[Character]
    conflicts: str = ""
    endings: str = ""
    novel_name: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "main_story": self.main_story,
            "volumes": [volume.to_dict() for volume in self.volumes],
            "characters": [character.to_dict() for character in self.characters],
            "conflicts": self.conflicts,
            "endings": self.endings,
            "novel_name": self.novel_name
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Outline':
        volumes = [Volume.from_dict(v) for v in data.get("volumes", [])]
        characters = [Character.from_dict(c) for c in data.get("characters", [])]
        return cls(
            main_story=data.get("main_story", ""),
            volumes=volumes,
            characters=characters,
            conflicts=data.get("conflicts", ""),
            endings=data.get("endings", ""),
            novel_name=data.get("novel_name", "")
        )
        
    @classmethod
    def parse_from_response(cls, response: str, novel_name: str = "") -> 'Outline':
        """从AI响应中解析大纲"""
        import time
        start_time = time.time()
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始解析AI响应生成大纲")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 响应内容长度：{len(response)}字符")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 小说名称：{novel_name}")
        
        try:
            # 提取主线剧情
            main_story = ""
            if "1. 主线剧情：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到主线剧情格式：1. 主线剧情：")
                start = response.find("1. 主线剧情：") + 7
                end = min(response.find("\n\n2.", start), response.find("\n\n2 ", start), len(response))
                if end == -1:
                    end = len(response)
                main_story = response[start:end].strip()
            elif "主线剧情：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到主线剧情格式：主线剧情：")
                start = response.find("主线剧情：") + 5
                end = min(response.find("\n\n2.", start), response.find("\n\n2 ", start), len(response))
                if end == -1:
                    end = len(response)
                main_story = response[start:end].strip()
            else:
                # 尝试其他格式
                start = response.find("主线剧情")
                if start != -1:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到主线剧情格式：其他格式")
                    start += 4
                    end = response.find("分卷剧情", start)
                    if end == -1:
                        end = len(response)
                    main_story = response[start:end].strip()
                else:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 未找到主线剧情部分")
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 主线剧情解析完成，长度：{len(main_story)}字符")
            
            # 提取分卷剧情
            volumes = []
            if "2. 分卷剧情：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到分卷剧情格式：2. 分卷剧情：")
                start = response.find("2. 分卷剧情：") + 7
                end = min(response.find("\n\n3.", start), response.find("\n\n3 ", start), len(response))
                if end == -1:
                    end = len(response)
                volume_content = response[start:end].strip()
                volumes = cls._parse_volumes_from_content(volume_content)
            elif "分卷剧情：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到分卷剧情格式：分卷剧情：")
                start = response.find("分卷剧情：") + 5
                end = min(response.find("\n\n3.", start), response.find("\n\n3 ", start), len(response))
                if end == -1:
                    end = len(response)
                volume_content = response[start:end].strip()
                volumes = cls._parse_volumes_from_content(volume_content)
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 未找到分卷剧情部分")
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 分卷剧情解析完成，共{len(volumes)}卷")
            
            # 提取人物设定
            characters = []
            if "3. 人物设定：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到人物设定格式：3. 人物设定：")
                start = response.find("3. 人物设定：") + 7
                end = min(response.find("\n\n4.", start), response.find("\n\n4 ", start), len(response))
                if end == -1:
                    end = len(response)
                character_content = response[start:end].strip()
                characters = cls._parse_characters_from_content(character_content)
            elif "人物设定：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到人物设定格式：人物设定：")
                start = response.find("人物设定：") + 5
                end = min(response.find("\n\n4.", start), response.find("\n\n4 ", start), len(response))
                if end == -1:
                    end = len(response)
                character_content = response[start:end].strip()
                characters = cls._parse_characters_from_content(character_content)
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 未找到人物设定部分")
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 人物设定解析完成，共{len(characters)}人")
            
            # 提取核心冲突
            conflicts = ""
            if "4. 核心冲突：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到核心冲突格式：4. 核心冲突：")
                start = response.find("4. 核心冲突：") + 7
                end = min(response.find("\n\n5.", start), response.find("\n\n5 ", start), len(response))
                if end == -1:
                    end = len(response)
                conflicts = response[start:end].strip()
            elif "核心冲突：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到核心冲突格式：核心冲突：")
                start = response.find("核心冲突：") + 5
                end = min(response.find("\n\n5.", start), response.find("\n\n5 ", start), len(response))
                if end == -1:
                    end = len(response)
                conflicts = response[start:end].strip()
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 未找到核心冲突部分")
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 核心冲突解析完成，长度：{len(conflicts)}字符")
            
            # 提取结局展望
            endings = ""
            if "5. 结局展望：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到结局展望格式：5. 结局展望：")
                start = response.find("5. 结局展望：") + 7
                endings = response[start:].strip()
            elif "结局展望：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到结局展望格式：结局展望：")
                start = response.find("结局展望：") + 5
                endings = response[start:].strip()
            elif "结局：" in response:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 找到结局展望格式：结局：")
                start = response.find("结局：") + 3
                endings = response[start:].strip()
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 未找到结局展望部分")
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 结局展望解析完成，长度：{len(endings)}字符")
            
            outline = cls(
                main_story=main_story,
                volumes=volumes,
                characters=characters,
                conflicts=conflicts,
                endings=endings,
                novel_name=novel_name
            )
            
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 大纲解析完成，总耗时：{time.time() - start_time:.2f}秒")
            return outline
            
        except Exception as e:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 解析大纲响应失败: {e}")
            import traceback
            traceback.print_exc()
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 返回部分内容作为大纲")
            return cls(
                main_story=response[:500] if len(response) > 500 else response,  # 直接返回部分内容
                volumes=[],
                characters=[],
                conflicts="",
                endings="",
                novel_name=novel_name
            )
            
    @staticmethod
    def _parse_volumes_from_content(volume_content: str) -> List[Volume]:
        """从分卷内容中解析分卷"""
        import time
        start_time = time.time()
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始解析分卷内容，长度：{len(volume_content)}字符")
        
        volumes = []
        if not volume_content:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 分卷内容为空，返回空列表")
            return volumes
            
        # 按卷分割
        volume_blocks = volume_content.split("第")
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 分卷内容分割为{len(volume_blocks)}个块")
        
        for i, block in enumerate(volume_blocks[1:], 1):
            try:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始解析第{i}卷...")
                # 提取卷名和内容
                if "卷" in block:
                    volume_part, rest = block.split("卷", 1)
                    # 提取标题
                    title = ""
                    if "：" in rest:
                        title_part, summary_part = rest.split("：", 1)
                        title = title_part.strip()
                        # 提取摘要（直到下一卷或结束）
                        next_volume = f"第{i+1}卷"
                        if next_volume in summary_part:
                            summary = summary_part.split(next_volume)[0].strip()
                        else:
                            summary = summary_part.strip()
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 第{i}卷解析成功：{title}，摘要长度：{len(summary)}字符")
                    else:
                        # 如果没有冒号，尝试用换行分割
                        if "\n" in rest:
                            title, summary = rest.split("\n", 1)
                            title = title.strip()
                            summary = summary.strip()
                            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 第{i}卷解析成功（无冒号）：{title}，摘要长度：{len(summary)}字符")
                        else:
                            title = rest.strip()[:50]  # 截取部分作为标题
                            summary = ""
                            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 第{i}卷解析成功（简单格式）：{title}")
                            
                    if title or summary:
                        volumes.append(Volume(
                            volume_num=i,
                            title=title,
                            summary=summary
                        ))
                else:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 第{i}卷块中未找到'卷'字，跳过")
            except Exception as e:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 解析第{i}卷失败: {e}")
                continue
                
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 分卷解析完成，共{len(volumes)}卷，耗时：{time.time() - start_time:.2f}秒")
        return volumes
        
    @staticmethod
    def _parse_characters_from_content(character_content: str) -> List[Character]:
        """从人物内容中解析人物"""
        import time
        start_time = time.time()
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始解析人物内容，长度：{len(character_content)}字符")
        
        characters = []
        if not character_content:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 人物内容为空，返回空列表")
            return characters
            
        # 按人物分割（假设每个人物以数字开头）
        character_blocks = []
        lines = character_content.split("\n")
        current_block = ""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 人物内容分割为{len(lines)}行")
        
        for line in lines:
            if line.strip().startswith(tuple(str(i) for i in range(1, 10)) + ("\t")):
                if current_block:
                    character_blocks.append(current_block.strip())
                current_block = line
            else:
                current_block += "\n" + line if current_block else line
                
        if current_block:
            character_blocks.append(current_block.strip())
            
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 人物内容分割为{len(character_blocks)}个块")
        
        for i, block in enumerate(character_blocks, 1):
            try:
                if not block:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] 第{i}个人物块为空，跳过")
                    continue
                    
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 开始解析第{i}个人物...")
                # 提取姓名
                name = ""
                if "：" in block:
                    name_part = block.split("：", 1)[0].strip()
                    # 去掉可能的编号
                    if any(name_part.startswith(str(i)) for i in range(1, 10)):
                        name = name_part.split(" ", 1)[-1].strip() if " " in name_part else name_part[1:].strip()
                    else:
                        name = name_part
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 从冒号格式提取姓名：{name}")
                else:
                    # 尝试用换行分割
                    if "\n" in block:
                        name = block.split("\n", 1)[0].strip()
                        # 去掉可能的编号
                        if any(name.startswith(str(i)) for i in range(1, 10)):
                            name = name.split(" ", 1)[-1].strip() if " " in name else name[1:].strip()
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 从换行格式提取姓名：{name}")
                    else:
                        name = block.strip()[:20]  # 截取部分作为姓名
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 从简单格式提取姓名：{name}")
                
                # 提取描述
                description = block
                if name in description:
                    description = description[description.find(name) + len(name):].strip()
                    # 去掉开头的标点
                    if description.startswith(("：", "-", "—", "")):
                        description = description[1:].strip()
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 第{i}个人物描述长度：{len(description)}字符")
                
                characters.append(Character(
                    name=name,
                    description=description,
                    personality="",  # 暂时留空
                    background=""    # 暂时留空
                ))
            except Exception as e:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 解析第{i}个人物失败: {e}")
                continue
                
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 人物解析完成，共{len(characters)}人，耗时：{time.time() - start_time:.2f}秒")
        return characters


@dataclass
class Chapter:
    """章节信息"""
    chapter_num: int
    title: str
    summary: str
    content: str
    status: str  # draft, confirmed, published
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Chapter':
        return cls(**data)


@dataclass
class Novel:
    """小说信息"""
    name: str
    author: str
    genre: str
    outline: Optional[Outline]
    chapters: List[Chapter]
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "author": self.author,
            "genre": self.genre,
            "outline": self.outline.to_dict() if self.outline else None,
            "chapters": [chapter.to_dict() for chapter in self.chapters],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Novel':
        outline = Outline.from_dict(data["outline"]) if data.get("outline") else None
        chapters = [Chapter.from_dict(c) for c in data.get("chapters", [])]
        return cls(
            name=data["name"],
            author=data.get("author", ""),
            genre=data.get("genre", ""),
            outline=outline,
            chapters=chapters,
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat())
        )


class DataPersistence:
    """数据持久化类"""
    
    def __init__(self, config: Config):
        self.config = config
        self.data_dir = self.config.get_data_directory()
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def _get_novel_filename(self, novel_name: str) -> str:
        """获取小说数据文件的路径"""
        # 清理小说名称以用作文件名
        safe_name = novel_name.replace('/', '_').replace('\\', '_').replace(':', '_')
        return os.path.join(self.data_dir, f"{safe_name}.json")
    
    def save_novel(self, novel: Novel) -> bool:
        """保存小说数据"""
        try:
            filename = self._get_novel_filename(novel.name)
            data = novel.to_dict()
            data["updated_at"] = datetime.now().isoformat()
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存小说失败: {e}")
            return False
    
    def load_novel(self, novel_name: str) -> Optional[Novel]:
        """加载小说数据"""
        try:
            filename = self._get_novel_filename(novel_name)
            if not os.path.exists(filename):
                return None
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return Novel.from_dict(data)
        except Exception as e:
            print(f"加载小说失败: {e}")
            return None
    
    def delete_novel(self, novel_name: str) -> bool:
        """删除小说数据"""
        try:
            filename = self._get_novel_filename(novel_name)
            if os.path.exists(filename):
                os.remove(filename)
                return True
            return False
        except Exception as e:
            print(f"删除小说失败: {e}")
            return False
    
    def list_novels(self) -> List[str]:
        """列出所有小说名称"""
        novels = []
        try:
            for filename in os.listdir(self.data_dir):
                if filename.endswith(".json"):
                    novel_name = filename[:-5]  # 移除 .json 后缀
                    novels.append(novel_name)
        except Exception as e:
            print(f"列出小说失败: {e}")
        
        return sorted(novels)
