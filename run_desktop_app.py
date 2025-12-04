#!/usr/bin/env python3
"""AI小说创作助手 - 桌面应用启动脚本"""

import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from src.desktop_app import NovelApp
    
    print("正在启动AI小说创作助手桌面端应用...")
    print("如果是首次使用，请确保已经在config/config.yaml中配置了API密钥。")
    print("按 Ctrl+C 可以退出应用。")
    print("=" * 50)
    
    app = NovelApp()
    app.run()
    
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保已安装所有依赖: pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"启动应用失败: {e}")
    sys.exit(1)
