from django.db import models
from django.db.models import F
import string
import random
import time
import logging

logger = logging.getLogger(__name__)


class APIKey(models.Model):
    key = models.CharField(max_length=100, unique=True)
    user = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    expiry_time = models.IntegerField(default=0)
    
    class Meta:
        # 确保每个用户只有一个有效的 APIKey
        constraints = [
            models.UniqueConstraint(fields=['user'], name='unique_user_apikey')
        ]
    
    @classmethod
    def generate_key(cls, length=32):
        """生成随机 API Key"""
        characters = string.ascii_letters + string.digits
        return ''.join(random.choice(characters) for _ in range(length))
    
    def is_valid(self):
        """检查 API Key 是否未过期"""
        return time.time() < self.expiry_time
    
    def __str__(self):
        return f"{self.user} - {self.key}"


class RateLimit(models.Model):
    api_key = models.ForeignKey(
        APIKey, 
        on_delete=models.CASCADE,
        db_index=True, 
        related_name='rate_limits'
    )
    count = models.IntegerField(default=0)
    reset_time = models.IntegerField(default=0)

    class Meta:
        indexes = [
            models.Index(fields=['api_key', 'reset_time'])
        ]
    
    def should_limit(self, max_requests, interval):
        """检查是否应该限制请求"""
        current_time = time.time()
        if current_time > self.reset_time:
            self.count = 0
            self.reset_time = current_time + interval
            self.save()
            return False
        return self.count >= max_requests
    
    def __str__(self):
        return f"{self.api_key.user} - {self.count} requests"


class ConversationSession(models.Model):
    session_id = models.CharField(max_length=100)
    user = models.ForeignKey(
        APIKey, 
        on_delete=models.CASCADE, 
        related_name='sessions'
    )
    context = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('session_id', 'user')
    
    def update_context(self, user_input, bot_reply):
        """原子更新上下文"""
        new_entry = f"用户：{user_input}\n回复：{bot_reply}\n"
        ConversationSession.objects.filter(pk=self.pk).update(
            context=F('context') + new_entry,
            updated_at=models.DateTimeField(auto_now=True)
        )
        self.refresh_from_db()
        logger.info(f"更新会话 {self.session_id}（用户：{self.user.user}）：{new_entry}")
    
    def clear_context(self):
        """清空对话上下文"""
        self.context = ""
        self.save()
        logger.info(f"清空会话 {self.session_id} 的上下文")
    
    def __str__(self):
        return f"{self.session_id} ({self.user.user})"
