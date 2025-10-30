import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'deepseek_project.settings')
django.setup()

from deepseek_api.models import APIKey, ConversationSession
from deepseek_api import services

print("=== 模型诊断 ===")

# 检查 APIKey 实例
print("1. 检查 APIKey 实例:")
if APIKey.objects.exists():
    api_key = APIKey.objects.first()
    print(f"   APIKey: key={api_key.key}, user={api_key.user}")
    print(f"   APIKey 类型: {type(api_key)}")
    print(f"   user 字段类型: {type(api_key.user)}")
else:
    print("   ❌ 没有 APIKey 实例")

print("\n2. 测试 validate_api_key:")
if APIKey.objects.exists():
    test_key = APIKey.objects.first().key
    result = services.validate_api_key(test_key)
    print(f"   验证结果: {result is not None}")
    if result:
        print(f"   返回的 APIKey 类型: {type(result)}")

print("\n3. 测试 get_or_create_session:")
if APIKey.objects.exists():
    api_key_obj = APIKey.objects.first()
    try:
        session = services.get_or_create_session("test_session", api_key_obj)
        print(f"   ✅ 会话创建成功: {session}")
    except Exception as e:
        print(f"   ❌ 会话创建失败: {e}")
        import traceback
        traceback.print_exc()
