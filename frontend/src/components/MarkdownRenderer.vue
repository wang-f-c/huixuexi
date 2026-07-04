<template>
  <div class="markdown-body" ref="containerRef"></div>
</template>

<script setup>
import { ref, watch, onMounted, nextTick } from 'vue'
import { marked } from 'marked'
import { useCodeHighlight } from '@/composables/useCodeHighlight'
import { sanitize } from '@/utils/sanitize'

const props = defineProps({
  content: { type: String, default: '' }
})

const containerRef = ref(null)
const { highlightAll } = useCodeHighlight()

const render = async () => {
  if (!containerRef.value) return
  if (!props.content) {
    containerRef.value.innerHTML = ''
    return
  }
  const html = marked.parse(props.content)
  containerRef.value.innerHTML = sanitize(html)
  await nextTick()
  highlightAll(containerRef.value)
}

onMounted(render)
watch(() => props.content, render)
</script>
