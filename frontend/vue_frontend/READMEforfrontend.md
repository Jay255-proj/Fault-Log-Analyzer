# Fault Log Analysis System - Frontend

## Overview

This is a Vue.js frontend application for the Fault Log Analysis System. The application allows users to paste fault logs and receive AI-powered diagnosis and solutions. It also includes a chat interface for interacting with the DeepSeek-KAI AI assistant.

## Features

1. **Fault Log Analysis**
   - Text area for pasting fault logs
   - Analysis results display with formatted markdown output
   - Structured display of fault description, likely cause, and solution

2. **Chat Interface with DeepSeek-KAI**
   - User authentication (login system)
   - Multiple chat sessions management
   - Real-time messaging with the AI assistant
   - Session history persistence

## Tech Stack

- **Framework**: Vue 3 with Composition API
- **Build Tool**: Vite
- **Language**: TypeScript
- **HTTP Client**: Axios for API requests
- **Markdown Rendering**: Marked library
- **State Management**: Pinia store

## API Integration Points

### Fault Log Analysis

The frontend makes a POST request to `/api/analyze` with the following payload:

```json
{
  "log": "content of the fault log"
}
```

Expected response format:

```json
{
  "description": "Description of the fault",
  "cause": "Likely cause of the issue",
  "solution": "Recommended solution"
}
```

### Authentication

Login endpoint: `/api/login`

Payload:
```json
{
  "username": "user input",
  "password": "user input"
}
```

Expected response:
```json
{
  "api_key": "authentication token"
}
```

### Chat Functionality

1. **Send Message**: 
   - Endpoint: `/api/chat`
   - Method: POST
   - Payload: 
     ```json
     {
       "session_id": "current session ID",
       "user_input": "user message"
     }
     ```
   - Expected response:
     ```json
     {
       "reply": "AI assistant response"
     }
     ```

2. **Get Chat History**:
   - Endpoint: `/api/history`
   - Method: GET
   - Query params: `session_id`
   - Expected response: Text format with messages prefixed by "用户：" (user) or "回复：" (reply)

3. **Clear Chat History**:
   - Endpoint: `/api/history`
   - Method: DELETE
   - Query params: `session_id`

## Project Structure

- **src/components/**
  - `AnalysisForm.vue`: Main component for fault log analysis
  - `LogInput.vue`: Component for inputting fault logs
  - `ResultDisplay.vue`: Component for displaying analysis results
  - `ChatMessage.vue`: Component for displaying chat messages
  - `ChatInput.vue`: Component for sending messages
  - `SessionList.vue`: Component for managing chat sessions

- **src/views/**
  - `Login.vue`: Login page
  - `Chat.vue`: Main chat interface

- **src/services/**
  - `api.ts`: API service for fault log analysis
  
- **src/api.js**: API service for chat functionality

- **src/store.js**: Pinia store for state management

## Backend Requirements

1. The backend should run on port 8081 (the frontend proxy is configured to forward requests to this port)
2. API endpoints should follow the structure outlined in the API Integration Points section
3. Authentication should use Bearer token scheme
4. Chat history should be stored and retrievable by session ID

## Development Setup

1. Install dependencies:
   ```bash
   npm install
   ```

2. Run development server:
   ```bash
   npm run dev
   ```
   The application will be available at http://localhost:8082

3. Build for production:
   ```bash
   npm run build
   ```

## Proxy Configuration

The frontend is configured to proxy API requests to the backend:

```javascript
// vite.config.js
export default defineConfig({
  plugins: [vue()],
  server: {
    host: 'localhost',
    port: 8082,
    proxy: {
      '/api': {
        target: 'http://localhost:8081',
        changeOrigin: true,
      }
    }
  }
})
```

This means all requests to `/api/*` from the frontend will be forwarded to `http://localhost:8081/api/*` on the backend.