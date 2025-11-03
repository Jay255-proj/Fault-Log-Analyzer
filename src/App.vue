<template>
  <div class="app-container">
    <header class="app-header">
      <h1>Fault Log Analysis System</h1>
      <p>Paste your fault log to get an AI-powered diagnosis and solution</p>
    </header>
    
    <main>
      <AnalysisForm />
    </main>
    
    <footer class="app-footer">
      <p>© 2025 Fault Log Analysis System</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import AnalysisForm from './components/AnalysisForm.vue';
</script>

<style>
body {
  margin: 0;
  font-family: Arial, sans-serif;
  background-color: #f5f5f5;
  color: #333;
}

.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background-color: #2c3e50;
  color: white;
  padding: 20px;
  text-align: center;
}

.app-header h1 {
  margin: 0;
  font-size: 28px;
}

.app-header p {
  margin: 10px 0 0;
  font-size: 16px;
  opacity: 0.8;
}

main {
  flex: 1;
  padding: 20px;
}

.app-footer {
  background-color: #2c3e50;
  color: white;
  text-align: center;
  padding: 10px;
  font-size: 14px;
}
</style>