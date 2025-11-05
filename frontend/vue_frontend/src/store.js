import { defineStore } from 'pinia';

export const useStore = defineStore('main', {
  state: () => ({
    apiKey: localStorage.getItem('apiKey') || null,
    currentSession: localStorage.getItem('currentSession') || 'default_session',
    sessions: JSON.parse(localStorage.getItem('sessions') || '["default_session"]'),
    messages: {},
    loading: false,
    error: null
  }),
  
  actions: {
    // 保存API Key
    setApiKey(key) {
      this.apiKey = key;
      localStorage.setItem('apiKey', key);
    },
    
    // 清除API Key（退出登录）
    clearApiKey() {
      this.apiKey = null;
      localStorage.removeItem('apiKey');
    },
    
    // 添加新会话
    addSession(sessionId) {
      if (!this.sessions.includes(sessionId)) {
        this.sessions.push(sessionId);
        localStorage.setItem('sessions', JSON.stringify(this.sessions));
      }
      this.setCurrentSession(sessionId);
    },
    
    // 设置当前会话
    setCurrentSession(sessionId) {
      this.currentSession = sessionId;
      localStorage.setItem('currentSession', sessionId);
    },
    
    // 删除会话
    removeSession(sessionId) {
      this.sessions = this.sessions.filter(id => id !== sessionId);
      localStorage.setItem('sessions', JSON.stringify(this.sessions));
      
      // 如果删除的是当前会话，切换到默认会话
      if (sessionId === this.currentSession) {
        const newSession = this.sessions.length > 0 ? this.sessions[0] : 'default_session';
        this.setCurrentSession(newSession);
      }
    },
    
    // 保存消息到状态
    addMessage(sessionId, isUser, content) {
      if (!this.messages[sessionId]) {
        this.messages[sessionId] = [];
      }
      
      this.messages[sessionId].push({
        id: Date.now(),
        isUser,
        content,
        timestamp: new Date()
      });
    },
    
    // 从历史记录加载消息
    loadHistory(sessionId, history) {
      console.log('loadHistory called for session:', sessionId);
      console.log('History string from backend:', history); // <--- Add 
      this.messages[sessionId] = [];
      
      if (!history) return;
      
      const lines = history.split('\n');
      let currentMessage = null;
      let currentType = null;

      lines.forEach(line => {
        if (line.startsWith('用户：')) {
          // Save previous message
          if (currentMessage !== null) {
            this.addMessage(sessionId, currentType === 'user', currentMessage.trim());
          }
          currentType = 'user';
          currentMessage = line.replace('用户：', '').trim();
        } else if (line.startsWith('回复：')) {
          if (currentMessage !== null) {
            this.addMessage(sessionId, currentType === 'user', currentMessage.trim());
          }
          currentType = 'ai';
          currentMessage = line.replace('回复：', '').trim();
        } else if (currentMessage !== null) {
          // Accumulate lines for multi-line messages
          currentMessage += '\n' + line;
        }
      });

      // Add the last message
      if (currentMessage !== null) {
        this.addMessage(sessionId, currentType === 'user', currentMessage.trim());
      }
    },
    
    // 清空会话消息
    clearSessionMessages(sessionId) {
      this.messages[sessionId] = [];
    },
    
    // 设置加载状态
    setLoading(state) {
      this.loading = state;
    },
    
    // 设置错误信息
    setError(message) {
      this.error = message;
      // 3秒后自动清除错误信息
      setTimeout(() => {
        this.error = null;
      }, 3000);
    }
  }
});
