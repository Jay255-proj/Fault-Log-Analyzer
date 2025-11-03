<template>
  <div class="analysis-form">
    <LogInput v-model:logContent="logContent" ref="logInputRef" />
    
    <div class="button-container">
      <button 
        @click="analyzeLog" 
        :disabled="!logContent.trim() || loading"
        class="analyze-button"
      >
        {{ loading ? 'Analyzing...' : 'Analyze Fault Log' }}
      </button>
    </div>
    <div v-if="error" class="error-message">
      <p>{{ error }}</p>
    </div>
    
    <ResultDisplay :result="result" :loading="loading" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import LogInput from './LogInput.vue';
import ResultDisplay from './ResultDisplay.vue';
import { api } from '../services/api';

const logContent = ref('');
const result = ref(null);
const loading = ref(false);
const error = ref('');
const logInputRef = ref(null);

const analyzeLog = async () => {
    // Validate input first
  if (logInputRef.value && !logInputRef.value.validateInput()) {
    return;
  }
  if (!logContent.value.trim()) return;
  
  loading.value = true;
  error.value = '';
  result.value = null;
  
  try {
    result.value = await api.analyzeFaultLog(logContent.value);
  } catch (err: any) {
    error.value = err.message || 'An error occurred during analysis';
    console.error(error.value);
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.analysis-form {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.button-container {
  margin: 20px 0;
  text-align: center;
}

.analyze-button {
  background-color: #4CAF50;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  transition: background-color 0.3s;
}

.analyze-button:hover {
  background-color: #45a049;
}

.analyze-button:disabled {
  background-color: #95a5a6;
  cursor: not-allowed;
}

.error-message {
  margin: 15px 0;
  padding: 10px;
  background-color: #ffebee;
  border: 1px solid #ffcdd2;
  border-radius: 4px;
  color: #c62828;
}
</style>