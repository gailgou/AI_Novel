from typing import Optional, List
from src.utils import Outline, Volume, Character
from src.models import BaseModel


class OutlineManager:
    """大纲管理类"""
    
    def __init__(self, model: BaseModel):
        self.model = model
    
    def generate_outline(self, novel_name: str, reference_works: Optional[List[str]] = None, 
                       style_keywords: Optional[List[str]] = None) -> Optional[Outline]:
        """
        生成小说大纲
        
        Args:
            novel_name: 小说名称
            reference_works: 参考作品列表
            style_keywords: 风格关键词列表
            
        Returns:
            生成的大纲对象，失败时返回None
        """
        prompt = self._build_generate_prompt(novel_name, reference_works, style_keywords)
        response = self.model.generate(prompt)
        
        if response:
            return self._parse_outline_response(response)
        
        return None
    
    def modify_outline(self, original_outline: Outline, modification_prompt: str) -> Optional[Outline]:
        """
        修改现有大纲
        
        Args:
            original_outline: 原始大纲
            modification_prompt: 修改提示词
            
        Returns:
            修改后的大纲对象，失败时返回None
        """
        prompt = self._build_modify_prompt(original_outline, modification_prompt)
        response = self.model.generate(prompt)
        
        if response:
            return self._parse_outline_response(response)
        
        return None
    
    def regenerate_outline(self, novel_name: str, original_outline: Outline, 
                         reference_works: Optional[List[str]] = None, 
                         style_keywords: Optional[List[str]] = None) -> Optional[Outline]:
        """
        重新生成大纲
        
        Args:
            novel_name: 小说名称
            original_outline: 原始大纲
            reference_works: 参考作品列表
            style_keywords: 风格关键词列表
            
        Returns:
            重新生成的大纲对象，失败时返回None
        """
        prompt = self._build_regenerate_prompt(novel_name, original_outline, reference_works, style_keywords)
        response = self.model.generate(prompt)
        
        if response:
            return self._parse_outline_response(response)
        
        return None
    
    def generate_character_profiles(self, novel_name: str, character_count: int = 4, 
                                   reference_works: Optional[List[str]] = None, 
                                   style_keywords: Optional[List[str]] = None) -> Optional[List[Character]]:
        """
        生成角色人物志
        
        Args:
            novel_name: 小说名称
            character_count: 角色个数
            reference_works: 参考作品列表
            style_keywords: 风格关键词列表
            
        Returns:
            角色列表，失败时返回None
        """
        prompt = f"请为小说《{novel_name}》生成{character_count}个关键角色的详细人物志。\n"
        
        # 创新性和避免抄袭要求
        prompt += "\n\n【重要要求】："
        prompt += "1. 高度创新性：在参考基础上进行大幅度创新，避免与参考作品过于相似"
        prompt += "2. 原创性：创建全新的人物、情节设定和独特的叙事角度，避免任何形式的抄袭"
        prompt += "3. 独特性：在角色设定上体现与众不同的创意"
        
        if reference_works:
            prompt += f"\n\n【参考作品启发】：{', '.join(reference_works)}。请从这些作品中汲取灵感，但要创作出完全不同的角色。"
        
        if style_keywords:
            prompt += f"\n\n【风格要求】：{', '.join(style_keywords)}。"
        
        prompt += f"\n\n【每个角色必须包括以下详细内容】：\n"
        prompt += "1. 姓名：独特有辨识度的名字\n"
        prompt += "2. 性格特点：3-5个具体的性格描述，包括优点和缺点\n"
        prompt += "3. 背景故事：150-200字的详细背景\n"
        prompt += "4. 角色目标：该角色在故事中的主要追求\n"
        prompt += "5. 成长弧线：角色在故事中的变化和成长\n"
        
        prompt += "\n【输出格式严格要求】：\n"
        prompt += "姓名：XXX\n"
        prompt += "性格：特点1，特点2，特点3，特点4\n"
        prompt += "背景：详细背景故事...\n"
        prompt += "目标：角色的主要追求...\n"
        prompt += "成长：角色的成长变化...\n\n"
        prompt += f"（以此类推，共{character_count}个角色）"
        
        response = self.model.generate(prompt)
        
        if response:
            return self._parse_characters(response)
        
        return None
    
    def _build_generate_prompt(self, novel_name: str, reference_works: Optional[List[str]], 
                              style_keywords: Optional[List[str]]) -> str:
        """构建生成大纲的提示词"""
        prompt = f"请为小说《{novel_name}》生成一个详细、创新且完整的大纲。"
        
        # 创新性和避免抄袭要求
        prompt += "\n\n【重要要求】："
        prompt += "1. 高度创新性：在参考基础上进行大幅度创新，避免与参考作品过于相似"
        prompt += "2. 原创性：创建全新的人物、情节设定和独特的叙事角度，避免任何形式的抄袭"
        prompt += "3. 独特性：在故事结构、角色关系或主题表达上体现与众不同的创意"
        
        if reference_works:
            prompt += f"\n\n【参考作品启发】：{', '.join(reference_works)}。请从这些作品中汲取灵感，但要创作出完全不同的故事。"
        
        if style_keywords:
            prompt += f"\n\n【风格要求】：{', '.join(style_keywords)}。"
        
        prompt += "\n\n【大纲必须包括以下详细内容】：\n"
        prompt += "1. 主线剧情：300-400字，详细描述整个故事的核心冲突、主要转折点和结局方向\n"
        prompt += "2. 分卷剧情：至少6卷，每卷必须包括：卷号、吸引人的卷名、详细的卷内容（150-200字）\n"
        prompt += "   - 每卷都要有明确的主题和情节发展\n"
        prompt += "   - 分卷之间要有合理的递进关系\n"
        prompt += "3. 人物设定：至少4个主要角色，每个角色必须包括：\n"
        prompt += "   - 姓名：独特有辨识度的名字\n"
        prompt += "   - 性格特点：3-5个具体的性格描述，包括优点和缺点\n"
        prompt += "   - 背景故事：150-200字的详细背景\n"
        prompt += "   - 角色目标：该角色在故事中的主要追求\n"
        prompt += "   - 成长弧线：角色在故事中的变化和成长\n"
        prompt += "4. 核心冲突：100-150字，明确故事的主要矛盾\n"
        prompt += "5. 结局展望：100-150字，预测故事可能的发展方向\n"
        
        prompt += "\n【输出格式严格要求】：\n"
        prompt += "【主线剧情】\n300-400字的详细内容\n\n"
        prompt += "【分卷剧情】\n"
        prompt += "第1卷：卷名\n详细内容...\n\n"
        prompt += "第2卷：卷名\n详细内容...\n\n"
        prompt += "（以此类推，至少6卷）\n\n"
        prompt += "【人物设定】\n"
        prompt += "姓名：XXX\n性格：特点1，特点2，特点3，特点4\n背景：详细背景故事...\n目标：角色的主要追求...\n成长：角色的成长变化...\n\n"
        prompt += "（以此类推，至少4个角色）\n\n"
        prompt += "【核心冲突】\n详细描述...\n\n"
        prompt += "【结局展望】\n详细描述...\n"
        
        prompt += "\n【质量要求】："
        prompt += "- 内容丰富，细节详实，符合小说创作逻辑"
        prompt += "- 分卷之间要有合理的情节衔接和递进关系"
        prompt += "- 人物设定要立体，有深度，有成长空间"
        prompt += "- 整体故事要有吸引力，能引起读者兴趣"
        prompt += "- 所有部分必须按照指定格式严格输出"
        prompt += "- 语言要生动形象，富有感染力"
        
        return prompt
    
    def _build_modify_prompt(self, original_outline: Outline, modification_prompt: str) -> str:
        """构建修改大纲的提示词"""
        prompt = "请根据以下要求修改小说大纲：\n"
        prompt += f"修改要求：{modification_prompt}\n\n"
        prompt += "原始大纲：\n"
        prompt += f"【主线剧情】\n{original_outline.main_story}\n\n"
        prompt += "【分卷剧情】\n"
        for volume in original_outline.volumes:
            prompt += f"第{volume.volume_num}卷：{volume.title}\n{volume.summary}\n\n"
        prompt += "【人物设定】\n"
        for character in original_outline.characters:
            prompt += f"姓名：{character.name}\n性格：{character.personality}\n背景：{character.background}\n\n"
        prompt += "\n请保持原有的格式进行修改，内容要连贯合理。"
        
        return prompt
    
    def _build_regenerate_prompt(self, novel_name: str, original_outline: Outline, 
                               reference_works: Optional[List[str]], 
                               style_keywords: Optional[List[str]]) -> str:
        """构建重新生成大纲的提示词"""
        prompt = f"请重新为小说《{novel_name}》生成一个详细的大纲。\n"
        
        if reference_works:
            prompt += f"参考作品包括：{', '.join(reference_works)}。\n"
        
        if style_keywords:
            prompt += f"风格要求：{', '.join(style_keywords)}。\n"
        
        prompt += "\n原始大纲内容（可参考或完全创新）：\n"
        prompt += f"【主线剧情】\n{original_outline.main_story}\n\n"
        prompt += "【分卷剧情】\n"
        for volume in original_outline.volumes[:3]:  # 只显示前3卷
            prompt += f"第{volume.volume_num}卷：{volume.title}\n{volume.summary}\n\n"
        prompt += "【人物设定】\n"
        for character in original_outline.characters[:2]:  # 只显示前2个角色
            prompt += f"姓名：{character.name}\n性格：{character.personality}\n背景：{character.background}\n\n"
        prompt += "\n请按照之前的格式生成新的大纲。"
        
        return prompt
    
    def _parse_outline_response(self, response: str) -> Optional[Outline]:
        """解析AI返回的大纲响应"""
        try:
            # 提取主线剧情
            main_story_start = response.find("【主线剧情】") + 6
            main_story_end = response.find("【分卷剧情】")
            main_story = response[main_story_start:main_story_end].strip()
            
            # 提取分卷剧情
            volume_start = response.find("【分卷剧情】") + 6
            volume_end = response.find("【人物设定】")
            volume_content = response[volume_start:volume_end].strip()
            volumes = self._parse_volumes(volume_content)
            
            # 提取人物设定
            character_start = response.find("【人物设定】") + 6
            character_end = response.find("【核心冲突】")
            character_content = response[character_start:character_end].strip()
            characters = self._parse_characters(character_content)
            
            # 提取核心冲突
            conflicts = ""
            if "【核心冲突】" in response:
                conflicts_start = response.find("【核心冲突】") + 6
                conflicts_end = response.find("【结局展望】")
                if conflicts_end == -1:
                    conflicts_end = len(response)
                conflicts = response[conflicts_start:conflicts_end].strip()
            
            # 提取结局展望
            endings = ""
            if "【结局展望】" in response:
                endings_start = response.find("【结局展望】") + 6
                endings = response[endings_start:].strip()
            
            # 打印解析结果日志
            print(f"[INFO] 主线剧情解析长度: {len(main_story)}字符")
            print(f"[INFO] 分卷解析数量: {len(volumes)}卷")
            print(f"[INFO] 人物解析数量: {len(characters)}人")
            print(f"[INFO] 核心冲突解析长度: {len(conflicts)}字符")
            print(f"[INFO] 结局展望解析长度: {len(endings)}字符")
            
            return Outline(
                main_story=main_story, 
                volumes=volumes, 
                characters=characters,
                conflicts=conflicts,
                endings=endings,
                novel_name=""
            )
            
        except Exception as e:
            print(f"解析大纲失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _parse_volumes(self, volume_content: str) -> List[Volume]:
        """解析分卷剧情"""
        volumes = []
        volume_blocks = volume_content.split("第")[1:]  # 按"第"分割，忽略第一个空元素
        
        for block in volume_blocks:
            try:
                # 提取卷号
                if "卷：" in block:
                    volume_part, rest = block.split("卷：", 1)
                    volume_num = int(volume_part.strip())
                    
                    # 提取卷名和内容
                    if "\n" in rest:
                        title, summary = rest.split("\n", 1)
                        title = title.strip()
                        summary = summary.strip()
                    else:
                        title = rest.strip()
                        summary = ""
                    
                    volumes.append(Volume(volume_num=volume_num, title=title, summary=summary))
            except Exception as e:
                print(f"解析分卷失败: {e}")
                continue
        
        return volumes
    
    def _parse_characters(self, character_content: str) -> List[Character]:
        """解析人物设定"""
        characters = []
        character_blocks = character_content.split("姓名：")[1:]  # 按"姓名："分割
        
        print(f"[INFO] 开始解析人物内容，共找到{len(character_blocks)}个角色块")
        
        for i, block in enumerate(character_blocks, 1):
            try:
                print(f"[INFO] 开始解析第{i}个角色...")
                
                # 提取姓名
                if "\n" in block:
                    name, rest = block.split("\n", 1)
                    name = name.strip()
                else:
                    name = block.strip()
                    rest = ""
                
                print(f"[INFO] 角色姓名: {name}")
                
                # 提取性格
                personality = ""
                if "性格：" in rest:
                    personality_part, rest = rest.split("性格：", 1)
                    if "\n" in rest:
                        personality, rest = rest.split("\n", 1)
                        personality = personality.strip()
                    else:
                        personality = rest.strip()
                
                # 提取背景
                background = ""
                if "背景：" in rest:
                    background_part, rest = rest.split("背景：", 1)
                    if "\n" in rest:
                        background, rest = rest.split("\n", 1)
                        background = background.strip()
                    else:
                        background = rest.strip()
                
                # 提取目标
                goal = ""
                if "目标：" in rest:
                    goal_part, rest = rest.split("目标：", 1)
                    if "\n" in rest:
                        goal, rest = rest.split("\n", 1)
                        goal = goal.strip()
                    else:
                        goal = rest.strip()
                
                # 提取成长
                growth = ""
                if "成长：" in rest:
                    growth_part, rest = rest.split("成长：", 1)
                    if "\n" in rest:
                        growth, rest = rest.split("\n", 1)
                        growth = growth.strip()
                    else:
                        growth = rest.strip()
                
                # 构建描述
                description_parts = []
                if personality:
                    description_parts.append(f"性格：{personality}")
                if background:
                    description_parts.append(f"背景：{background}")
                if goal:
                    description_parts.append(f"目标：{goal}")
                if growth:
                    description_parts.append(f"成长：{growth}")
                description = "。".join(description_parts)
                
                print(f"[INFO] 第{i}个角色解析成功：")
                print(f"[INFO]   性格: {personality[:50]}..." if personality and len(personality) > 50 else f"[INFO]   性格: {personality}")
                print(f"[INFO]   背景: {background[:50]}..." if background and len(background) > 50 else f"[INFO]   背景: {background}")
                print(f"[INFO]   目标: {goal}")
                print(f"[INFO]   成长: {growth}")
                
                characters.append(Character(
                    name=name,
                    description=description,
                    personality=personality,
                    background=background
                ))
            except Exception as e:
                print(f"[ERROR] 解析第{i}个人物失败: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"[INFO] 人物解析完成，共成功解析{len(characters)}个角色")
        return characters
    
    @staticmethod
    def display_outline(outline: Outline):
        """显示大纲内容"""
        print("\n" + "="*50)
        print("【小说大纲】")
        print("="*50)
        
        print("\n【主线剧情】")
        print("-"*30)
        print(outline.main_story)
        
        print("\n【分卷剧情】")
        print("-"*30)
        for volume in outline.volumes:
            print(f"\n第{volume.volume_num}卷：{volume.title}")
            print(f"{volume.summary}")
        
        print("\n【人物设定】")
        print("-"*30)
        for character in outline.characters:
            print(f"\n姓名：{character.name}")
            print(f"性格：{character.personality}")
            print(f"背景：{character.background}")
        
        # 显示核心冲突
        if outline.conflicts:
            print("\n【核心冲突】")
            print("-"*30)
            print(outline.conflicts)
        
        # 显示结局展望
        if outline.endings:
            print("\n【结局展望】")
            print("-"*30)
            print(outline.endings)
        
        print("\n" + "="*50)
