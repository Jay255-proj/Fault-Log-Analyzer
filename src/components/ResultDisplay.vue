<template>
  <div class="result-container" v-if="result">
    <h2>Analysis Result</h2>
    <div class="result-content" v-html="formattedResult"></div>
  </div>
  <div v-else-if="loading" class="loading-container">
    <p>Analyzing your fault log...</p>
    <!-- You can add a spinner here -->
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import { marked } from 'marked';

const props = defineProps<{
  result: any | null;
  loading: boolean;
}>();

// Convert markdown to HTML for display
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
</style>