<template>
  <div class="log-input-container">
    <h2>Paste Fault Log</h2>
    <textarea
      v-model="logContent"
      placeholder="Paste your fault log here..."
      rows="10"
      class="log-textarea"
    ></textarea>
  </div>
</template>

<script setup lang="ts">
import { ref, defineEmits, watch } from 'vue';

const emit = defineEmits(['update:logContent']);
const logContent = ref('');

// Watch for changes to emit the updated content to parent
watch(logContent, (newValue) => {
  emit('update:logContent', newValue);
});
</script>

<style scoped>
.log-input-container {
  margin-bottom: 20px;
}

.log-textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-family: monospace;
  resize: vertical;
}
</style>