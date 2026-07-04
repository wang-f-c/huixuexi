<template>
  <div class="main-layout">
    <aside class="sidebar" :class="{ 'sidebar-mobile': isMobile, 'sidebar-collapsed': isMobile && !sidebarVisible, 'sidebar-narrow': !isMobile && appStore.sidebarCollapsed }">
      <router-link to="/" class="logo">
        <img src="/study.svg" alt="惠学习" style="height: 36px; width: 36px; object-fit: contain;" />
        <span class="logo-text" v-show="!appStore.sidebarCollapsed">惠学习</span>
      </router-link>
      <el-menu
        :default-active="currentRoute"
        router
        class="sidebar-menu"
        :collapse="!isMobile && appStore.sidebarCollapsed"
      >
        <el-menu-item index="/">
          <el-icon><DataBoard /></el-icon>
          <span class="menu-text">学习仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span class="menu-text">智能辅导</span>
        </el-menu-item>
        <el-menu-item index="/profile">
          <el-icon><UserFilled /></el-icon>
          <span class="menu-text">学习画像</span>
        </el-menu-item>
        <el-menu-item index="/resources">
          <el-icon><Collection /></el-icon>
          <span class="menu-text">资源中心</span>
        </el-menu-item>
        <el-menu-item index="/learning-path">
          <el-icon><Guide /></el-icon>
          <span class="menu-text">学习路径</span>
        </el-menu-item>
        <el-menu-item index="/assessment">
          <el-icon><DataAnalysis /></el-icon>
          <span class="menu-text">学习报告</span>
        </el-menu-item>
        <el-menu-item index="/knowledge">
          <el-icon><FolderOpened /></el-icon>
          <span class="menu-text">知识库管理</span>
        </el-menu-item>

        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span class="menu-text">系统设置</span>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <!-- AI任务进度区域（展开状态） -->
        <div v-if="taskStore.hasActiveTasks && !appStore.sidebarCollapsed" class="sidebar-tasks">
          <div class="tasks-header">
            <el-icon :size="14" class="tasks-header-icon"><Loading /></el-icon>
            <span>AI任务 ({{ taskStore.activeTasks.length }})</span>
          </div>
          <div v-for="task in taskStore.activeTasks" :key="task.id" class="sidebar-task-item">
            <div class="task-item-header">
              <span class="task-item-name">{{ task.name }}</span>
              <el-tag size="small" :type="task.status === 'running' ? 'primary' : task.status === 'failed' ? 'danger' : 'info'" effect="dark" round>
                {{ task.status === 'running' ? '进行中' : task.status === 'failed' ? '失败' : '等待' }}
              </el-tag>
            </div>
            <el-progress :percentage="task.progress" :stroke-width="4" :show-text="false" :color="task.progress === 100 ? '#52c41a' : '#1890FF'" :striped="task.status === 'running'" :striped-flow="task.status === 'running'" />
            <span class="task-item-msg">{{ task.message }}</span>
          </div>
        </div>
        <!-- AI任务进度指示器（折叠状态）：圆形进度 + 任务数 badge -->
        <div v-if="taskStore.hasActiveTasks && appStore.sidebarCollapsed" class="sidebar-tasks-collapsed" @click="appStore.toggleSidebar" title="点击展开查看AI任务进度">
          <el-progress type="circle" :percentage="taskStore.activeTasks[0]?.progress || 0" :width="36" :stroke-width="4" :show-text="false" :color="taskStore.activeTasks[0]?.progress === 100 ? '#52c41a' : '#1890FF'" />
          <span class="collapsed-task-count">{{ taskStore.activeTasks.length }}</span>
        </div>
        <div class="user-info" :class="{ 'user-info-collapsed': appStore.sidebarCollapsed }" v-if="userStore.isLoggedIn">
          <div class="user-avatar">
            <el-avatar :size="36" :src="userStore.userInfo?.avatar || ''">
              {{ (userStore.userInfo?.nickname || userStore.userInfo?.username || '?')[0] }}
            </el-avatar>
          </div>
          <div class="user-detail">
            <span class="user-name">{{ userStore.userInfo?.nickname || userStore.userInfo?.username || '用户' }}</span>
            <el-button type="danger" text size="small" @click="handleLogout">
              <el-icon><SwitchButton /></el-icon>
              退出
            </el-button>
          </div>
        </div>
        <div class="model-status">
          <el-tag type="success" size="small">
            {{ currentModelLabel }}
          </el-tag>
        </div>
      </div>
    </aside>
    <div v-if="isMobile && sidebarVisible" class="sidebar-overlay" @click="sidebarVisible = false"></div>
    <header v-if="isMobile" class="mobile-header">
      <el-button text @click="sidebarVisible = !sidebarVisible">
        <el-icon :size="24"><Menu /></el-icon>
      </el-button>
      <span class="mobile-title">惠学习</span>
      <div style="width:40px"></div>
    </header>
    <main class="main-content">
      <slot></slot>
    </main>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { useUserStore } from '@/stores/user'
import { useTaskStore } from '@/stores/task'
import { UserFilled, ChatDotRound, Collection, Guide, DataAnalysis, FolderOpened, Setting, Menu, SwitchButton, DataBoard, Loading } from '@element-plus/icons-vue'

const route = useRoute()
const appStore = useAppStore()
const userStore = useUserStore()
const taskStore = useTaskStore()

const currentRoute = computed(() => route.path)
const modelStatus = computed(() => appStore.modelStatus)

const MODEL_LABELS = { qwen: '千问API', ollama: 'Ollama', doubao: '豆包API', deepseek: 'DeepSeek' }
const currentModelLabel = computed(() => MODEL_LABELS[modelStatus.value.current_model] || modelStatus.value.current_model)

const sidebarVisible = ref(false)
const isMobile = ref(false)

const checkMobile = () => {
  isMobile.value = window.innerWidth <= 768
  if (!isMobile.value) sidebarVisible.value = false
}

const handleLogout = () => {
  userStore.logout()
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  appStore.fetchModelStatus()
  userStore.fetchUserInfo()
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style lang="scss" scoped>
.main-layout {
  display: flex;
  height: 100vh;
  width: 100vw;
  background: $bg-primary;
}

.sidebar {
  width: 220px;
  background: $bg-secondary;
  border-right: 1px solid $border-light;
  display: flex;
  flex-direction: column;
  box-shadow: $shadow-sm;
  z-index: 100;
  transition: width 0.3s ease, transform 0.3s ease;

  .logo {
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    font-size: 18px;
    font-weight: 600;
    color: $primary-color;
    border-bottom: 1px solid $border-light;
    text-decoration: none;
    cursor: pointer;
    transition: $transition-base;
    overflow: hidden;

    .logo-text {
      white-space: nowrap;
      transition: opacity 0.3s ease, width 0.3s ease;
    }

    &:hover {
      background: $bg-hover;
    }

    img {
      transition: $transition-base;
    }

    &:hover img {
      transform: scale(1.1);
    }
  }
  
  .sidebar-menu {
    flex: 1;
    border-right: none;
    padding: 12px 8px;
    
    .el-menu-item {
      height: 48px;
      line-height: 48px;
      margin: 4px 0;
      border-radius: $radius-base;
      transition: $transition-base;

      .menu-text {
        white-space: nowrap;
        overflow: hidden;
        transition: opacity 0.3s ease, width 0.3s ease;
      }
      
      &:hover {
        background-color: $bg-hover;
        transform: translateX(4px);
      }
      
      &.is-active {
        background-color: $primary-lighter;
        color: $primary-color;
        font-weight: 500;
        
        .el-icon {
          color: $primary-color;
        }
      }
      
      .el-icon {
        transition: $transition-fast;
      }
      
      &:hover .el-icon {
        transform: scale(1.1);
      }
    }
  }
  
  .sidebar-footer {
    padding: 16px;
    border-top: 1px solid $border-light;
    background: $bg-primary;
    
    .user-info {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 12px;
      padding-bottom: 12px;
      border-bottom: 1px solid $border-light;
      
      .user-avatar {
        flex-shrink: 0;
      }
      
      .user-detail {
        flex: 1;
        min-width: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        
        .user-name {
          font-size: 13px;
          font-weight: 500;
          color: $text-primary;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }
    
    .model-status {
      display: flex;
      gap: 8px;
      justify-content: center;
      flex-wrap: wrap;
      
      .el-tag {
        transition: $transition-fast;
        
        &:hover {
          transform: scale(1.05);
        }
      }
    }
  }

  .sidebar-tasks {
    padding: 8px 12px;
    border-top: 1px solid $border-light;
    background: #f8faff;
    max-height: 200px;
    overflow-y: auto;

    .tasks-header {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      font-weight: 600;
      color: $text-secondary;
      margin-bottom: 6px;

      .tasks-header-icon {
        color: $theme-blue;
        animation: spin 1s linear infinite;
      }
    }

    .sidebar-task-item {
      padding: 4px 0;

      .task-item-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 3px;

        .task-item-name {
          font-size: 11px;
          color: $text-primary;
          font-weight: 500;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          max-width: 120px;
        }
      }

      .task-item-msg {
        font-size: 10px;
        color: $text-placeholder;
        display: block;
        margin-top: 2px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }
  }

  .sidebar-tasks-collapsed {
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    padding: 8px 0;
    border-top: 1px solid $border-light;
    cursor: pointer;
    transition: background 0.2s;

    &:hover {
      background: rgba(24, 144, 255, 0.08);
    }

    .collapsed-task-count {
      position: absolute;
      top: 2px;
      right: 8px;
      min-width: 16px;
      height: 16px;
      line-height: 16px;
      text-align: center;
      font-size: 10px;
      font-weight: 700;
      color: #fff;
      background: #ff4d4f;
      border-radius: 8px;
      padding: 0 4px;
    }
  }
}

@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.sidebar-narrow {
  width: 64px;

  .logo {
    justify-content: center;
    padding: 0;
  }

  .sidebar-menu {
    padding: 12px 4px;

    .el-menu-item {
      justify-content: center;
      padding: 0 !important;
    }
  }

  .sidebar-footer {
    padding: 8px 4px;

    .user-info-collapsed {
      flex-direction: column;
      gap: 4px;
      padding-bottom: 8px;

      .user-detail {
        display: none;
      }
    }

    .model-status {
      .el-tag {
        font-size: 10px;
        padding: 0 4px;
      }
    }
  }
}

.main-content {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  background: $bg-primary;
  padding: 16px;
}

.mobile-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 50px;
  padding: 0 12px;
  background: #fff;
  border-bottom: 1px solid $border-color;
  position: sticky;
  top: 0;
  z-index: 200;

  .mobile-title {
    font-size: 18px;
    font-weight: 600;
    color: $theme-blue;
  }
}

.sidebar-mobile {
  position: fixed;
  left: 0;
  top: 0;
  height: 100vh;
  z-index: 300;
  box-shadow: 4px 0 16px rgba(0,0,0,0.15);
  transform: translateX(0);
  transition: transform 0.3s ease;

  &.sidebar-collapsed {
    transform: translateX(-100%);
  }
}

.sidebar-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.4);
  z-index: 250;
  transition: opacity 0.3s ease;
}

@media (max-width: 768px) {
  .main-content {
    padding: 8px;
  }

  .main-layout {
    flex-direction: column;
  }

  .mobile-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 50px;
    padding: 0 12px;
    background: #fff;
    border-bottom: 1px solid $border-color;
    position: sticky;
    top: 0;
    z-index: 200;
  }

  .sidebar {
    width: 220px;
  }
}
</style>
