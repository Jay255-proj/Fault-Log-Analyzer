#!/usr/bin/env python3
"""
故障日志分析系统环境验证脚本
"""
import os
import sys
import django

def check_environment():
    print("🔧 故障日志分析系统环境验证")
    print("=" * 50)
    
    # 1. 检查 Python 环境
    print("1. Python 环境检查:")
    print(f"   Python 版本: {sys.version}")
    print(f"   当前目录: {os.getcwd()}")
    
    # 2. 检查关键目录和文件
    print("\n2. 项目结构检查:")
    required_files = [
        'manage.py',
        'deepseek_api/__init__.py',
        'deepseek_api/api.py', 
        'deepseek_api/services.py',
        'deepseek_project/settings.py',
        '.env'
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} - 文件缺失")
    
    # 3. 检查环境变量
    print("\n3. 环境变量检查:")
    try:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'deepseek_project.settings')
        django.setup()
        from django.conf import settings
        
        deepseek_loaded = bool(getattr(settings, 'DEEPSEEK_API_KEY', ''))
        gaode_loaded = bool(getattr(settings, 'GAODE_API_KEY', ''))
        
        print(f"   ✅ DeepSeek Key Loaded: {deepseek_loaded}")
        print(f"   ✅ Gaode Key Loaded: {gaode_loaded}")
        print(f"   ✅ DEBUG Mode: {settings.DEBUG}")
        
    except Exception as e:
        print(f"   ❌ Django 配置错误: {e}")
        return False
    
    # 4. 检查核心包导入
    print("\n4. 核心包导入检查:")
    core_packages = [
        ('Django', 'django'),
        ('Django Ninja', 'ninja'),
        ('Pandas', 'pandas'),
        ('LangChain', 'langchain'),
        ('Ollama', 'ollama'),
        ('Pydantic', 'pydantic'),
        ('ChromaDB', 'chromadb'),
        ('LlamaIndex', 'llama_index.core')
    ]
    
    all_imports_ok = True
    for name, package in core_packages:
        try:
            __import__(package)
            print(f"   ✅ {name}")
        except ImportError as e:
            print(f"   ❌ {name}: {e}")
            all_imports_ok = False
    
    # 5. 检查数据库连接
    print("\n5. 数据库检查:")
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        print("   ✅ 数据库连接正常")
    except Exception as e:
        print(f"   ❌ 数据库连接失败: {e}")
        all_imports_ok = False
    
    # 6. 检查 API 模块
    print("\n6. API 模块检查:")
    try:
        from deepseek_api import services, models, api
        print("   ✅ DeepSeek API 模块导入成功")
    except Exception as e:
        print(f"   ❌ API 模块导入失败: {e}")
        all_imports_ok = False
    
    print("\n" + "=" * 50)
    if all_imports_ok:
        print("🎉 环境验证通过！可以启动服务了。")
        return True
    else:
        print("❌ 环境验证失败，请检查上述问题。")
        return False

if __name__ == "__main__":
    success = check_environment()
    sys.exit(0 if success else 1)
