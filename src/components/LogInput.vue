<template>
  <div class="log-input-container">
    <h2>Paste Fault Log</h2>
    <textarea
      v-model="logContent"
      placeholder="Paste your fault log here..."
      rows="10"
      class="log-textarea"
      :class="{ 'error-border': showValidationError }"

    ></textarea>
    <div v-if="showValidationError" class="validation-error">
      Please enter a valid fault log before analysis.
    </div>
    <div class="input-controls">
      <button @click="clearInput" class="clear-button">Clear</button>
      <span class="char-count" :class="{ 'char-count-warning': isContentTooLong }">
        {{ logContent.length }}/5000 characters
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, defineEmits, watch, computed } from 'vue';
const emit = defineEmits(['update:logContent']);
const logContent = ref('');
const showValidationError = ref(false);

// Maximum allowed characters
const MAX_CHARS = 5000;

// Computed property to check if content is too long
const isContentTooLong = computed(() => {
  return logContent.value.length > MAX_CHARS;
});
// Watch for changes to emit the updated content to parent
watch(logContent, (newValue) => {
    // Only emit if not too long
  if (!isContentTooLong.value) {
    emit('update:logContent', newValue);
    // Clear validation error when user starts typing
    if (newValue.trim() && showValidationError.value) {
      showValidationError.value = false;
    }
  }
});

// Function to clear the input
const clearInput = () => {
  logContent.value = '';
  showValidationError.value = false;
  emit('update:logContent', '');
};

// Function to validate input (can be called from parent)
const validateInput = () => {
  if (!logContent.value.trim()) {
    showValidationError.value = true;
    return false;
  }
  return true;
};

// Expose methods to parent component
defineExpose({ validateInput });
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


.error-border {
  border-color: #e74c3c;
}

.validation-error {
  color: #e74c3c;
  font-size: 14px;
  margin-top: 5px;
}

.input-controls {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
}

.clear-button {
  background-color: #95a5a6;
  color: white;
  border: none;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
}

.clear-button:hover {
  background-color: #7f8c8d;
}

.char-count {
  font-size: 14px;
  color: #7f8c8d;
}

.char-count-warning {
  color: #e74c3c;
}
</style>