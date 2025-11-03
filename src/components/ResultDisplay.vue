<template>
  <div class="result-container" v-if="result">
    <h2>Analysis Result</h2>
        
    <div class="result-tabs">
      <button 
        v-for="tab in tabs" 
        :key="tab.id"
        @click="activeTab = tab.id"
        :class="{ active: activeTab === tab.id }"
        class="tab-button"
      >
        {{ tab.label }}
      </button>
    </div>
    
    <div class="result-content">
      <!-- Description Tab -->
      <div v-if="activeTab === 'description'" class="tab-content">
        <div v-html="formattedDescription"></div>
      </div>
      
      <!-- Cause Tab -->
      <div v-if="activeTab === 'cause'" class="tab-content">
        <div v-html="formattedCause"></div>
      </div>
      
      <!-- Solution Tab -->
      <div v-if="activeTab === 'solution'" class="tab-content">
        <div v-html="formattedSolution"></div>
      </div>
      
      <!-- Raw Tab (for debugging or advanced users) -->
      <div v-if="activeTab === 'raw'" class="tab-content">
        <pre>{{ JSON.stringify(result, null, 2) }}</pre>
      </div>
    </div>
  </div>
  <div v-else-if="loading" class="loading-container">
    <p>Analyzing your fault log...</p>
    <!-- You can add a spinner here -->
     <div class = "spinner"></div>
     </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import { marked } from 'marked';

const props = defineProps<{
  result: any | null;
  loading: boolean;
}>();

// Set up tabs for the result display
const tabs = [
  { id: 'description', label: 'Description' },
  { id: 'cause', label: 'Cause' },
  { id: 'solution', label: 'Solution' },
  { id: 'raw', label: 'Raw Data' }
];

const activeTab = ref('description');

// Format individual sections with markdown
const formattedDescription = computed(() => {
  if (!props.result || !props.result.description) return '';
  return marked(props.result.description);
});

const formattedCause = computed(() => {
  if (!props.result || !props.result.cause) return '';
  return marked(props.result.cause);
});

const formattedSolution = computed(() => {
  if (!props.result || !props.result.solution) return '';
  return marked(props.result.solution);
});

// Legacy formatter for backward compatibility
const formattedResult = computed(() => {
  if (!props.result) return '';
  
  // If the result has specific fields, format them accordingly
  if (props.result.description && props.result.cause && props.result.solution) {
    const markdown = `
## Fault Description
${props.result.description}

## Likely Cause
${props.result.cause}

## Solution
${props.result.solution}
    `;
    return marked(markdown);
  }
  
  // If it's just a string, render it directly
  return marked(typeof props.result === 'string' ? props.result : JSON.stringify(props.result, null, 2));
});
</script>

<style scoped>
.loading-container {
  text-align: center;
  margin-top: 20px;
  padding: 20px;
}

.spinner {
  border: 4px solid rgba(0, 0, 0, 0.1);
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border-left-color: #2c3e50;
  animation: spin 1s linear infinite;
  margin: 10px auto;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.result-container {
  margin-top: 20px;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background-color: #f9f9f9;
}

.result-content {
  font-family: 'Arial', sans-serif;
}

.result-content :deep(pre) {
  background-color: #f0f0f0;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}

.result-content :deep(code) {
  font-family: monospace;
}

.result-content :deep(ul), .result-content :deep(ol) {
  padding-left: 20px;
}

.loading-container {
  margin-top: 20px;
  text-align: center;
  color: #666;
}

.result-tabs {
  display: flex;
  border-bottom: 1px solid #ddd;
  margin-bottom: 15px;
}

.tab-button {
  padding: 10px 15px;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  color: #7f8c8d;
  border-bottom: 2px solid transparent;
  transition: all 0.3s ease;
}

.tab-button:hover {
  color: #2c3e50;
}

.tab-button.active {
  color: #2c3e50;
  border-bottom: 2px solid #2c3e50;
}

.tab-content {
  padding: 10px 0;
}

.tab-content :deep(h1),
.tab-content :deep(h2),
.tab-content :deep(h3) {
  margin-top: 0;
}

.tab-content :deep(pre) {
  background-color: #f8f8f8;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}

.tab-content :deep(code) {
  background-color: #f1f1f1;
  padding: 2px 4px;
  border-radius: 3px;
  font-family: monospace;
}

</style>