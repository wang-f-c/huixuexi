<template>
  <el-config-provider :locale="zhCn">
    <MainLayout v-if="showLayout">
      <ErrorBoundary>
        <router-view />
      </ErrorBoundary>
    </MainLayout>
    <ErrorBoundary v-else>
      <router-view />
    </ErrorBoundary>
    <GlobalLoading />
  </el-config-provider>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import MainLayout from '@/components/MainLayout.vue'
import GlobalLoading from '@/components/GlobalLoading.vue'
import ErrorBoundary from '@/components/ErrorBoundary.vue'

const route = useRoute()
const showLayout = computed(() => route.name !== 'Login')
</script>
