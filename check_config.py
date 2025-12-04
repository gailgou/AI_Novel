#!/usr/bin/env python3
"""配置检查工具 - 验证API密钥配置"""

import os
import sys
import yaml

def check_config():
    """检查配置文件"""
    config_path = os.path.join("config", "config.yaml")
    
    print("=" * 50)
    print("📋 AI小说创作助手 - 配置检查工具")
    print("=" * 50)
    print()
    
    # 检查配置文件是否存在
    if not os.path.exists(config_path):
        print("❌ 错误: 配置文件不存在!")
        print(f"请创建配置文件: {config_path}")
        print("可以使用模板文件创建: cp config/config.yaml.template config/config.yaml")
        return False
    
    print("✅ 配置文件存在")
    
    # 读取配置文件
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"❌ 错误: 无法读取配置文件: {e}")
        return False
    
    print("✅ 配置文件格式正确")
    
    # 检查豆包配置
    print("\n📦 豆包(Doubao)配置检查:")
    if 'doubao' not in config:
        print("❌ 缺少 doubao 配置")
    else:
        doubao = config['doubao']
        if 'api_key' in doubao and doubao['api_key'] and not doubao['api_key'].startswith('your-'):
            print("✅ API密钥已配置")
        else:
            print("❌ API密钥未配置 (请替换 your-doubao-api-key)")
        
        if 'endpoint' in doubao:
            print(f"✅ API端点: {doubao['endpoint']}")
        else:
            print("❌ 缺少 endpoint 配置")
        
        if 'model' in doubao:
            print(f"✅ 模型版本: {doubao['model']}")
        else:
            print("❌ 缺少 model 配置")
    
    # 检查DeepSeek配置
    print("\n🌊 DeepSeek配置检查:")
    if 'deepseek' not in config:
        print("❌ 缺少 deepseek 配置")
    else:
        deepseek = config['deepseek']
        if 'api_key' in deepseek and deepseek['api_key'] and not deepseek['api_key'].startswith('your-'):
            print("✅ API密钥已配置")
        else:
            print("❌ API密钥未配置 (请替换 your-deepseek-api-key)")
        
        if 'endpoint' in deepseek:
            print(f"✅ API端点: {deepseek['endpoint']}")
        else:
            print("❌ 缺少 endpoint 配置")
        
        if 'model' in deepseek:
            print(f"✅ 模型版本: {deepseek['model']}")
        else:
            print("❌ 缺少 model 配置")
    
    # 检查默认模型
    print("\n⚙️ 默认模型配置:")
    if 'default_model' in config:
        default_model = config['default_model']
        print(f"✅ 默认模型: {default_model}")
        if default_model not in ['doubao', 'deepseek']:
            print("⚠️ 警告: 默认模型只能是 'doubao' 或 'deepseek'")
    else:
        print("❌ 缺少 default_model 配置")
    
    # 检查数据目录
    print("\n📁 数据目录检查:")
    data_dir = "data"
    if os.path.exists(data_dir):
        print("✅ 数据目录存在")
        if os.access(data_dir, os.W_OK):
            print("✅ 数据目录可写")
        else:
            print("❌ 数据目录不可写")
    else:
        print(f"⚠️ 数据目录不存在: {data_dir}")
        print("程序运行时会自动创建")
    
    print("\n" + "=" * 50)
    print("检查完成!")
    print("=" * 50)
    
    # 检查是否所有必要配置都已完成
    all_configured = True
    if 'doubao' in config and ('api_key' not in config['doubao'] or 
                             config['doubao']['api_key'] is None or 
                             config['doubao']['api_key'].startswith('your-')):
        all_configured = False
    
    if 'deepseek' in config and ('api_key' not in config['deepseek'] or 
                               config['deepseek']['api_key'] is None or 
                               config['deepseek']['api_key'].startswith('your-')):
        all_configured = False
    
    if not all_configured:
        print("\n⚠️ 注意: 请先配置至少一个AI模型的API密钥！")
        print("编辑配置文件: config/config.yaml")
        print("替换 your-doubao-api-key 或 your-deepseek-api-key 为实际的API密钥")
    else:
        print("\n✅ 所有API密钥已配置完成！")
        print("现在可以运行应用了: python3 run_desktop_app.py")
    
    return all_configured

if __name__ == "__main__":
    success = check_config()
    sys.exit(0 if success else 1)
