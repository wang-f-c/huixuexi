<template>
  <transition name="loading-fade">
    <div v-if="globalLoading" class="global-loading-overlay">
      <div class="global-loading-content">
        <div class="loading-spinner"></div>
        <p v-if="loadingText" class="loading-text">{{ loadingText }}</p>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { usePageLoading } from '@/composables/usePageLoading'
const { globalLoading, loadingText } = usePageLoading()
</script>

<style lang="scss" scoped>
.global-loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(2px);
}

.global-loading-content {
  text-align: center;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid $border-lighter;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin: 0 auto 12px;
}

.loading-text {
  font-size: 14px;
  color: $text-secondary;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-fade-enter-active,
.loading-fade-leave-active {
  transition: opacity 0.3s ease;
}

.loading-fade-enter-from,
.loading-fade-leave-to {
  opacity: 0;
}
</style>
