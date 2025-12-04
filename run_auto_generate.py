#!/usr/bin/env python3
"""AI小说自动生成助手 - 启动脚本"""

import os
import sys

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    from src.auto_generate_app_complete import AutoGenerateApp
    
    if __name__ == "__main__":
        print("✨ 正在启动AI小说自动生成助手...")
        print("📖 这是一个现代化的小说创作工具，只需输入参考作品")
        print("🎭 AI将自动为您生成小说名和完整大纲")
        print("💾 确认后一键保存，开始您的创作之旅！")
        print("=" * 50)
        
        app = AutoGenerateApp()
        app.run()
        
except ImportError as e:
    print(f"❌ 导入错误: {e}")
    print("💡 请确保已安装所有依赖:")
    print("   source venv/bin/activate")
    print("   python3 -m pip install -r requirements.txt --break-system-packages")
    sys.exit(1)
except Exception as e:
    print(f"❌ 启动失败: {e}")
    sys.exit(1)