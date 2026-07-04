<template>
  <div class="card-skeleton">
    <div class="skeleton-icon skeleton-animate"></div>
    <div class="skeleton-body">
      <div class="skeleton-line skeleton-animate" style="width: 70%; height: 16px; margin-bottom: 8px;"></div>
      <div class="skeleton-line skeleton-animate" style="width: 100%; height: 12px; margin-bottom: 6px;"></div>
      <div class="skeleton-line skeleton-animate" style="width: 50%; height: 12px;"></div>
    </div>
  </div>
</template>

<style lang="scss" scoped>
.card-skeleton {
  display: flex;
  gap: 14px;
  padding: 16px;
  border: 1px solid $border-lighter;
  border-radius: $radius-base;
}

.skeleton-icon {
  width: 48px;
  height: 48px;
  border-radius: $radius-base;
  background: $border-lighter;
  flex-shrink: 0;
}

.skeleton-body {
  flex: 1;
  min-width: 0;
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
