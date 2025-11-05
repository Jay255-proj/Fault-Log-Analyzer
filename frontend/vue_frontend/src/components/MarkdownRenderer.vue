<template>
  <div v-html="renderedMarkdown"></div>
</template>

<script setup>
import { computed } from 'vue';
import MarkdownIt from 'markdown-it';

const props = defineProps({
  source: {
    type: String,
    default: ''
  }
});

const md = new MarkdownIt();

const renderedMarkdown = computed(() => md.render(props.source));
</script>