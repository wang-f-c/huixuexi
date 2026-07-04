<template>
  <div class="page-skeleton">
    <div class="skeleton-header">
      <div class="skeleton-line skeleton-animate" style="width: 200px; height: 24px;"></div>
      <div class="skeleton-line skeleton-animate" style="width: 120px; height: 32px;"></div>
    </div>
    <div class="skeleton-cards">
      <div v-for="i in rows" :key="i" class="skeleton-card">
        <div class="skeleton-line skeleton-animate" style="width: 60%; height: 18px; margin-bottom: 12px;"></div>
        <div class="skeleton-line skeleton-animate" style="width: 90%; height: 14px; margin-bottom: 8px;"></div>
        <div class="skeleton-line skeleton-animate" style="width: 75%; height: 14px;"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  rows: { type: Number, default: 3 }
})
</script>

<style lang="scss" scoped>
.page-skeleton {
  padding: 20px;
}

.skeleton-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.skeleton-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.skeleton-card {
  background: $bg-secondary;
  border-radius: $radius-base;
  padding: 20px;
  box-shadow: $shadow-sm;
}

.skeleton-line {
  background: $border-lighter;
  border-radius: 4px;
}

.skeleton-animate {
  animation: skeleton-pulse 1.5s ease-in-out infinite;
}

@keyframes skeleton-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}
</style>
