<template>
  <div v-if="error" class="error-boundary">
    <div class="error-content">
      <div class="error-icon">⚠️</div>
      <h3>页面渲染出错</h3>
      <p class="error-message">{{ error.message }}</p>
      <el-button type="primary" @click="handleReset">重新加载</el-button>
    </div>
  </div>
  <slot v-else />
</template>

<script setup>
import { ref, onErrorCaptured } from 'vue'

const error = ref(null)

onErrorCaptured((err) => {
  error.value = err
  console.error('ErrorBoundary caught:', err)
  return false
})

const handleReset = () => {
  error.value = null
}
</script>

<style lang="scss" scoped>
.error-boundary {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 300px;
  padding: 40px;
}

.error-content {
  text-align: center;

  .error-icon {
    font-size: 48px;
    margin-bottom: 16px;
  }

  h3 {
    font-size: 18px;
    color: $text-primary;
    margin-bottom: 8px;
  }

  .error-message {
    font-size: 14px;
    color: $text-secondary;
    margin-bottom: 20px;
  }
}
</style>
