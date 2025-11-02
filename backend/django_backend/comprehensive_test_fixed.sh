#!/bin/bash

API_KEY="BQixuWUTydeSo8GHfIuxsixkDiHRIYzf"

echo "🔧 故障日志分析系统全面测试（修正版）"
echo "================================"

test_cases=(
    "CPU使用率超过95%持续5分钟，内存使用率85%"
    "数据库连接池耗尽，查询响应时间超过10秒"
    "网络延迟超过500ms，丢包率15%"
    "磁盘空间不足，使用率达到98%"
    "应用程序内存泄漏，内存使用持续增长"
)

for i in "${!test_cases[@]}"; do
    echo ""
    echo "📝 测试用例 $((i+1)): ${test_cases[i]}"
    echo "--------------------------------"
    
    RESPONSE=$(curl -s -X POST http://localhost:8000/api/chat \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer $API_KEY" \
      -d "{
        \"user_input\": \"分析故障日志：${test_cases[i]}。请给出故障描述、原因分析和解决方案。\",
        \"session_id\": \"comprehensive_test_$((i+1))\"
      }")
    
    echo "响应: $RESPONSE"
    echo ""
    sleep 2  # 添加延迟避免请求过快
done

echo "🎉 全面测试完成！"
