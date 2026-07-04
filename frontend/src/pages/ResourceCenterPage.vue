<template>
  <div class="resource-page">
    <PageSkeleton v-if="pageLoading" :rows="4" />
    <template v-else>
    <div class="resource-header">
      <h3>资源中心</h3>
      <div class="header-actions">
        <el-input v-model="topicInput" placeholder="输入主题生成资源" style="width: 240px" size="default" />
        <el-select v-model="taskType" style="width: 160px" size="default">
          <el-option label="全套资源" value="full_resource" />
          <el-option label="课程文档" value="document" />
          <el-option label="思维导图" value="mindmap" />
          <el-option label="练习题目" value="quiz" />
          <el-option label="代码案例" value="code" />
          <el-option label="拓展阅读" value="reading" />
        </el-select>
        <el-switch v-model="collaborationMode" active-text="协作模式" inactive-text="" style="margin-left: 4px" />
        <el-tooltip content="协作模式：5个智能体同时生成文档/导图/练习/代码/动画，互相审核优化" placement="bottom">
          <el-icon :size="14" style="margin-left:2px;color:#909399;cursor:help"><InfoFilled /></el-icon>
        </el-tooltip>
        <el-button type="primary" @click="handleAsyncGenerate">
          <el-icon><MagicStick /></el-icon>
          生成资源
        </el-button>
        <div class="header-divider"></div>
        <el-input v-model="searchKeyword" placeholder="搜索资源标题或主题" style="width: 200px" size="default" clearable>
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="sortOrder" style="width: 140px" size="default">
          <el-option label="最新创建" value="newest" />
          <el-option label="最早创建" value="oldest" />
          <el-option label="按类型" value="byType" />
        </el-select>
      </div>
    </div>

    <div class="resource-content">
      <div v-if="resources.length > 0" class="resource-stats-bar">
        <span class="stats-total">共 <strong>{{ totalResources }}</strong> 个资源</span>
        <div class="stats-tags">
          <span v-for="stat in resourceStats" :key="stat.type" class="stats-tag" :class="stat.type">
            {{ stat.label }} {{ stat.count }}
          </span>
        </div>
        <div class="stats-sort">
          <el-select v-model="sortBy" size="small" @change="loadResources" style="width: 130px">
            <el-option label="最新创建" value="newest" />
            <el-option label="最早创建" value="oldest" />
            <el-option label="收藏优先" value="favorited" />
          </el-select>
        </div>
      </div>

      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="全部资源" name="all" />
        <el-tab-pane name="favorites">
          <template #label>
            <span><el-icon><Star /></el-icon> 我的收藏</span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="课程文档" name="document" />
        <el-tab-pane label="思维导图" name="mindmap" />
        <el-tab-pane label="练习题目" name="quiz" />
        <el-tab-pane label="代码案例" name="code" />
        <el-tab-pane label="拓展阅读" name="reading" />
      </el-tabs>

      <div v-if="resources.length === 0" class="empty-state">
        <div class="empty-guide">
          <div class="guide-icon">📚</div>
          <h4>开始创建你的学习资源</h4>
          <div class="guide-steps">
            <div class="guide-step">
              <span class="step-num">1</span>
              <span class="step-text">输入学习主题</span>
            </div>
            <div class="guide-arrow">→</div>
            <div class="guide-step">
              <span class="step-num">2</span>
              <span class="step-text">选择资源类型</span>
            </div>
            <div class="guide-arrow">→</div>
            <div class="guide-step">
              <span class="step-num">3</span>
              <span class="step-text">点击生成资源</span>
            </div>
          </div>
          <div class="recommend-topics">
            <span class="recommend-label">推荐主题：</span>
            <el-tag
              v-for="topic in recommendTopics"
              :key="topic"
              class="recommend-tag"
              effect="plain"
              @click="fillTopic(topic)"
            >
              {{ topic }}
            </el-tag>
          </div>
        </div>
      </div>

      <div v-else-if="filteredResources.length === 0 && searchKeyword" class="empty-state">
        <el-empty description="没有找到匹配的资源" />
      </div>

      <div v-else class="resource-grid" ref="resourceGridRef">
        <!-- 文档类型卡片 -->
        <div v-for="res in filteredResources" :key="res.id" class="resource-card" :class="['card-' + res.resource_type]" @click="handleViewResource(res)">
          <!-- 卡片顶部装饰条 -->
          <div class="card-accent" :class="res.resource_type"></div>

          <!-- 卡片头部：类型图标 + 类型标签 -->
          <div class="card-header">
            <div class="card-icon-wrap" :class="res.resource_type">
              <el-icon :size="22">
                <Document v-if="res.resource_type === 'document'" />
                <Share v-else-if="res.resource_type === 'mindmap'" />
                <EditPen v-else-if="res.resource_type === 'quiz'" />
                <Monitor v-else-if="res.resource_type === 'code'" />
                <Reading v-else-if="res.resource_type === 'reading'" />
                <Document v-else />
              </el-icon>
            </div>
            <div class="card-header-right">
              <el-icon
                class="card-favorite-btn"
                :class="{ 'is-favorited': favoriteIds.has(res.id) }"
                @click="handleToggleFavorite(res, $event)"
                :size="16"
              >
                <StarFilled v-if="favoriteIds.has(res.id)" />
                <Star v-else />
              </el-icon>
              <el-icon class="card-delete-btn" @click="handleDeleteResource(res, $event)" :size="14">
                <Delete />
              </el-icon>
            </div>
          </div>

          <!-- 卡片主体 -->
          <div class="card-body">
            <div class="card-title">{{ res.title }}</div>
            <div class="card-summary">{{ truncateSummary(res.content_summary) }}</div>
          </div>

          <!-- 卡片底部：差异化交互提示 -->
          <div class="card-footer" :class="res.resource_type">
            <div class="card-interaction-hint">
              <span v-if="res.resource_type === 'document'" class="hint-text">点击阅读文档</span>
              <span v-else-if="res.resource_type === 'mindmap'" class="hint-text">点击展开思维导图</span>
              <span v-else-if="res.resource_type === 'quiz'" class="hint-text">点击开始练习</span>
              <span v-else-if="res.resource_type === 'code'" class="hint-text">点击查看代码</span>
              <span v-else-if="res.resource_type === 'reading'" class="hint-text">点击开始阅读</span>
              <span v-else class="hint-text">点击查看</span>
            </div>
            <div class="card-meta-info">
              <span class="card-agent">{{ res.agent_name?.replace('_agent', '') }}</span>
              <span class="card-time">{{ formatTimeAgo(res.create_time) }}</span>
            </div>
          </div>

          <!-- 特殊类型装饰 -->
          <div v-if="res.resource_type === 'quiz'" class="card-badge quiz-badge">
            <el-icon :size="12"><EditPen /></el-icon>
            练习
          </div>
        </div>
      </div>

      <div v-if="totalResources > 0" class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="totalResources"
          layout="prev, pager, next, total"
          @current-change="handlePageChange"
        />
      </div>

    </div>

    <el-dialog v-model="detailVisible" class="resource-dialog" :title="currentResource?.title" width="700px" :fullscreen="isDetailFullscreen" destroy-on-close @close="isDetailFullscreen = false">
      <template #header="{ close }">
        <div class="detail-dialog-header">
          <span class="detail-dialog-title">{{ currentResource?.title }}</span>
          <el-button :icon="isDetailFullscreen ? FullScreen : Rank" circle size="small" @click="isDetailFullscreen = !isDetailFullscreen" :title="isDetailFullscreen ? '退出全屏' : '全屏查看'" />
        </div>
      </template>
      <div class="resource-detail" :class="{ 'detail-mindmap': currentResource?.resource_type === 'mindmap', 'detail-fullscreen': isDetailFullscreen }">
        <div v-if="currentResource?.resource_type === 'mindmap'" class="mindmap-area">
          <MindmapViewer :content="currentResource?.content" />
        </div>
        <el-scrollbar v-else height="55vh">
          <div v-if="currentResource?.resource_type === 'quiz'">
            <QuizInteraction :content="currentResource?.content" @regenerate="handleRegenerateQuiz" />
          </div>
          <div v-else-if="currentResource?.resource_type === 'code'" class="code-detail">
            <CodeExercise :content="currentResource?.content" />
          </div>
          <div v-else class="markdown-body"><MarkdownRenderer :content="currentResource?.content" /></div>
        </el-scrollbar>
        <div v-if="currentResource" class="safety-info">
          <el-tag size="small" :type="getSafetyTagType(currentResource)">
            {{ getSafetyLabel(currentResource) }}
          </el-tag>
          <el-tag size="small" type="info">
            {{ getSourceLabel(currentResource) }}
          </el-tag>
          <span class="safety-disclaimer">AI生成内容仅供参考，请注意甄别</span>
        </div>
      </div>
    </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getResources, getResourceDetail, deleteResource, generateAsync, generateSingleResource, streamTaskProgress, toggleFavorite, getFavoriteIds } from '@/api/agents'
import { useTaskStore } from '@/stores/task'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import MindmapViewer from '@/components/MindmapViewer.vue'
import QuizInteraction from '@/components/QuizInteraction.vue'
import CodeExercise from '@/components/CodeExercise.vue'
import { Delete, Search, Rank, InfoFilled, Star, StarFilled, Document, Share, EditPen, Monitor, Reading, MagicStick, FullScreen } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { formatTimeAgo, getTypeLabel } from '@/utils/format'

const userStore = useUserStore()
const taskStore = useTaskStore()

const pageLoading = ref(true)
const resources = ref([])
const topicInput = ref('')
const taskType = ref('full_resource')
const activeTab = ref('all')
const sortBy = ref('newest')
const detailVisible = ref(false)
const isDetailFullscreen = ref(false)
const currentResource = ref(null)
const currentPage = ref(1)
const pageSize = ref(15)
const totalResources = ref(0)
const searchKeyword = ref('')
const sortOrder = ref('newest')
const resourceGridRef = ref(null)
const collaborationMode = ref(false)
const favoriteIds = ref(new Set())
const showFavoritesOnly = ref(false)

const recommendTopics = ['Python入门', '数据结构', '机器学习', '计算机网络', '操作系统', '算法设计']

const truncateSummary = (summary) => {
  if (!summary) return ''
  const text = summary.replace(/[#*`\n]/g, ' ').replace(/\s+/g, ' ').trim()
  return text.length > 60 ? text.substring(0, 60) + '...' : text
}

const resourceStats = computed(() => {
  const typeMap = [
    { type: 'document', label: '文档' },
    { type: 'mindmap', label: '导图' },
    { type: 'quiz', label: '题目' },
    { type: 'code', label: '代码' },
    { type: 'reading', label: '阅读' }
  ]
  return typeMap.map(t => ({
    ...t,
    count: resources.value.filter(r => r.resource_type === t.type).length
  })).filter(t => t.count > 0)
})

const filteredResources = computed(() => {
  let list = [...resources.value]
  if (showFavoritesOnly.value) {
    list = list.filter(r => favoriteIds.value.has(r.id))
  }
  if (searchKeyword.value.trim()) {
    const kw = searchKeyword.value.trim().toLowerCase()
    list = list.filter(r =>
      (r.title || '').toLowerCase().includes(kw) ||
      (r.topic || '').toLowerCase().includes(kw)
    )
  }
  if (sortOrder.value === 'newest') {
    list.sort((a, b) => new Date(b.create_time) - new Date(a.create_time))
  } else if (sortOrder.value === 'oldest') {
    list.sort((a, b) => new Date(a.create_time) - new Date(b.create_time))
  } else if (sortOrder.value === 'byType') {
    const typeOrder = { document: 0, mindmap: 1, quiz: 2, code: 3, reading: 4 }
    list.sort((a, b) => (typeOrder[a.resource_type] ?? 5) - (typeOrder[b.resource_type] ?? 5))
  }
  return list
})

const getTypeTag = (type) => {
  const map = { document: '', mindmap: 'success', quiz: 'warning', code: 'danger', reading: 'info' }
  return map[type] || 'info'
}

const getSafetyTagType = (resource) => {
  const confidence = resource.confidence || resource.safety_score || 0.8
  if (confidence >= 0.8) return 'success'
  if (confidence >= 0.5) return 'warning'
  return 'danger'
}

const getSafetyLabel = (resource) => {
  const confidence = resource.confidence || resource.safety_score || 0.8
  if (confidence >= 0.8) return '高置信度'
  if (confidence >= 0.5) return '中置信度'
  return '低置信度'
}

const getSourceLabel = (resource) => {
  if (resource.use_rag || resource.rag_enhanced) return '基于知识库生成'
  return 'AI自主生成'
}

const loadResources = async () => {
  try {
    const params = { page: currentPage.value, page_size: pageSize.value }
    if (activeTab.value !== 'all') params.resource_type = activeTab.value
    const res = await getResources(params)
    resources.value = res.data?.resources || []
    totalResources.value = res.data?.total || 0
    // 前端排序
    applySort()
  } catch (e) {
    console.error('加载资源列表失败:', e)
    ElMessage.error('加载资源列表失败，请刷新重试')
  }
}

const loadFavoriteIds = async () => {
  try {
    const res = await getFavoriteIds()
    favoriteIds.value = new Set(res.data?.ids || [])
  } catch (e) {
    console.error('加载收藏列表失败:', e)
  }
}

// 前端排序资源列表
const applySort = () => {
  const list = [...resources.value]
  if (sortBy.value === 'newest') {
    list.sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0))
  } else if (sortBy.value === 'oldest') {
    list.sort((a, b) => new Date(a.created_at || 0) - new Date(b.created_at || 0))
  } else if (sortBy.value === 'favorited') {
    list.sort((a, b) => {
      const af = favoriteIds.value.has(a.id) ? 1 : 0
      const bf = favoriteIds.value.has(b.id) ? 1 : 0
      if (af !== bf) return bf - af
      return new Date(b.created_at || 0) - new Date(a.created_at || 0)
    })
  }
  resources.value = list
}

const handleToggleFavorite = async (res, event) => {
  event.stopPropagation()
  try {
    const result = await toggleFavorite(res.id)
    if (result.data?.favorited) {
      favoriteIds.value.add(res.id)
      ElMessage.success('已收藏')
    } else {
      favoriteIds.value.delete(res.id)
      ElMessage.info('已取消收藏')
    }
    // 触发响应式更新
    favoriteIds.value = new Set(favoriteIds.value)
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  loadResources()
}

const handleDeleteResource = async (res, event) => {
  event.stopPropagation()
  try {
    await ElMessageBox.confirm(
      `确定要删除资源「${res.title}」吗？此操作不可恢复。`,
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
    )
    await deleteResource(res.id)
    ElMessage.success('资源已删除')
    if (resources.value.length === 1 && currentPage.value > 1) {
      currentPage.value--
    }
    await loadResources()
  } catch {
  }
}

const handleTabChange = () => {
  currentPage.value = 1
  if (activeTab.value === 'favorites') {
    showFavoritesOnly.value = true
  } else {
    showFavoritesOnly.value = false
    loadResources()
  }
}

const fillTopic = (topic) => {
  topicInput.value = topic
}

const getAgentLabel = (agentName) => {
  const labels = {
    document_agent: '文档生成',
    mindmap_agent: '思维导图',
    quiz_agent: '练习题目',
    code_agent: '代码案例',
    reading_agent: '拓展阅读',
    review_agent: '质量审核',
    planner_agent: '路径规划'
  }
  return labels[agentName] || agentName.replace('_agent', '')
}

const scrollToNewResources = () => {
  nextTick(() => {
    if (resourceGridRef.value) {
      resourceGridRef.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
  })
}

const handleAsyncGenerate = async () => {
  if (!topicInput.value.trim()) {
    ElMessage.warning('请输入学习主题')
    return
  }

  // 注册全局任务
  const taskId = taskStore.addTask({
    name: `生成：${topicInput.value.trim().substring(0, 10)}`,
    source: '资源中心',
    message: '准备中...'
  })

  try {
    const params = {
      topic: topicInput.value.trim(),
      task_type: taskType.value,
      user_id: userStore.userId,
      pace: localStorage.getItem('learningPace') || 'medium'
    }
    if (collaborationMode.value) {
      params.collaboration_mode = 'planned'
    }

    const res = await generateAsync(params)

    if (res.code === 1000) {
      const eventSource = streamTaskProgress(res.data.task_id)
      eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data)
        if (data.type === 'agent_status') {
          // 同步更新全局任务进度
          taskStore.updateTask(taskId, {
            progress: data.task_progress,
            message: getAgentLabel(data.agent_name) + (data.status === 'completed' ? ' 已完成' : data.status === 'running' ? ' 生成中' : ' 等待中')
          })
        }
        if (data.type === 'task_complete') {
          eventSource.close()
          taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '生成完成' })
          ElMessage.success('资源生成完成！')
          loadResources().then(() => scrollToNewResources())
        }
      }
      eventSource.onerror = () => {
        eventSource.close()
        taskStore.updateTask(taskId, { status: 'failed', message: '连接中断' })
      }
    } else {
      taskStore.updateTask(taskId, { status: 'failed', message: res.message || '创建失败' })
      ElMessage.error(res.message || '生成任务创建失败')
    }
  } catch (e) {
    taskStore.updateTask(taskId, { status: 'failed', message: '创建失败' })
    ElMessage.error('生成任务创建失败')
  }
}

const handleViewResource = async (res) => {
  try {
    const detail = await getResourceDetail(res.id)
    currentResource.value = detail.data
    detailVisible.value = true
  } catch (e) {
    ElMessage.error('加载失败')
  }
}

const handleRegenerateQuiz = async () => {
  if (!currentResource.value) return

  const taskId = taskStore.addTask({
    name: '重新生成练习题',
    source: '资源中心',
    message: '准备中...'
  })

  try {
    taskStore.updateTask(taskId, { progress: 30, message: 'AI生成中...' })

    const res = await generateSingleResource({
      agent_name: 'quiz_agent',
      topic: currentResource.value.topic,
      user_id: userStore.userId
    })

    taskStore.updateTask(taskId, { progress: 70, message: '解析数据...' })

    if (res.code === 1000 && res.data) {
      currentResource.value = { ...currentResource.value, content: res.data.content || res.data }
      taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '生成完成' })
      await loadResources()
      ElMessage.success('练习题重新生成完成')
    } else {
      throw new Error(res.message || '生成失败')
    }
  } catch (e) {
    taskStore.updateTask(taskId, { status: 'failed', message: '生成失败' })
    ElMessage.error('重新生成失败：' + (e.message || '请稍后重试'))
  }
}

onMounted(async () => {
  pageLoading.value = true
  try {
    await Promise.all([loadResources(), loadFavoriteIds()])
  } catch (e) {
    console.error('加载资源数据失败', e)
  } finally {
    pageLoading.value = false
  }
})
</script>

<style lang="scss" scoped>
.resource-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  overflow: hidden;
}

.resource-header {
  padding: 16px 20px;
  border-bottom: 1px solid $border-lighter;
  display: flex;
  align-items: center;
  justify-content: space-between;

  h3 { font-size: 16px; font-weight: 600; }

  .header-actions { display: flex; gap: 12px; align-items: center; }

  .header-divider {
    width: 1px;
    height: 24px;
    background: $border-color;
    margin: 0 4px;
  }
}

.resource-content {
  flex: 1;
  overflow-y: auto;
  padding: 8px 24px 24px;
  position: relative;
}

.resource-stats-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 0 8px;
  font-size: 13px;
  color: $text-regular;

  .stats-total {
    strong {
      color: $theme-blue;
      font-size: 15px;
    }
  }

  .stats-tags {
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
  }

  .stats-tag {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;

    &.document {
      background: $theme-blue-light;
      color: $theme-blue;
    }

    &.mindmap {
      background: $success-light-bg;
      color: $success-color;
    }

    &.quiz {
      background: $warning-light-bg;
      color: $warning-color;
    }

    &.code {
      background: $danger-light-bg;
      color: $danger-color;
    }

    &.reading {
      background: $purple-light-bg;
      color: $purple-color;
    }
  }
}

.empty-state { padding: 60px 0; }

.empty-guide {
  text-align: center;
  padding: 40px 20px;

  .guide-icon {
    font-size: 48px;
    margin-bottom: 16px;
  }

  h4 {
    font-size: 16px;
    font-weight: 600;
    color: $text-primary;
    margin: 0 0 24px;
  }

  .guide-steps {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    margin-bottom: 28px;
  }

  .guide-step {
    display: flex;
    align-items: center;
    gap: 8px;
    background: $bg-primary;
    padding: 10px 18px;
    border-radius: 8px;
    border: 1px solid $border-color;
  }

  .step-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: $theme-blue;
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    flex-shrink: 0;
  }

  .step-text {
    font-size: 13px;
    color: $text-primary;
    font-weight: 500;
  }

  .guide-arrow {
    color: $text-placeholder;
    font-size: 18px;
    font-weight: 700;
  }

  .recommend-topics {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .recommend-label {
    font-size: 13px;
    color: $text-secondary;
  }

  .recommend-tag {
    cursor: pointer;
    transition: all 0.25s;

    &:hover {
      color: $theme-blue;
      border-color: $theme-blue;
      background: $primary-lighter-bg;
    }
  }
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 32px 0 12px;

  :deep(.el-pagination) {
    .el-pager li {
      min-width: 32px;
      height: 32px;
      line-height: 32px;
      font-size: 14px;
      border-radius: 6px;

      &.is-active {
        color: #fff;
        font-weight: 600;
      }
    }

    .btn-prev, .btn-next {
      min-width: 32px;
      height: 32px;
      line-height: 32px;
      border-radius: 6px;
    }
  }
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  padding: 8px 0;
}

.resource-card {
  border: 1px solid $border-lighter;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
  background: #fff;
  min-width: 0;

  &:hover {
    box-shadow: 0 6px 24px rgba(0,0,0,0.1);
    transform: translateY(-3px);

    .card-delete-btn {
      opacity: 1;
    }

    .card-interaction-hint .hint-text {
      color: $theme-blue;
    }

    .card-accent {
      height: 4px;
    }
  }

  // 顶部装饰条 - 不同类型不同颜色
  .card-accent {
    height: 3px;
    transition: height 0.3s;

    &.document { background: linear-gradient(90deg, #409eff, #67c8ff); }
    &.mindmap { background: linear-gradient(90deg, #67c23a, #95d475); }
    &.quiz { background: linear-gradient(90deg, #e6a23c, #f0c78a); }
    &.code { background: linear-gradient(90deg, #f56c6c, #fab6b6); }
    &.reading { background: linear-gradient(90deg, #8b5cf6, #c4b5fd); }
  }

  // 卡片头部
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 16px 8px;
  }

  .card-icon-wrap {
    width: 42px;
    height: 42px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    color: #fff;

    &.document { background: linear-gradient(135deg, #409eff, #67c8ff); }
    &.mindmap { background: linear-gradient(135deg, #67c23a, #95d475); }
    &.quiz { background: linear-gradient(135deg, #e6a23c, #f0c78a); }
    &.code { background: linear-gradient(135deg, #f56c6c, #fab6b6); }
    &.reading { background: linear-gradient(135deg, #8b5cf6, #c4b5fd); }
  }

  .card-header-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .card-delete-btn {
    color: $danger-color;
    cursor: pointer;
    opacity: 0;
    transition: opacity 0.2s;
  }

  .card-favorite-btn {
    cursor: pointer;
    color: #c0c4cc;
    transition: all 0.25s;

    &:hover {
      color: #f7ba2a;
      transform: scale(1.2);
    }

    &.is-favorited {
      color: #f7ba2a;
      opacity: 1;
    }
  }

  // 卡片主体
  .card-body {
    flex: 1;
    padding: 0 16px 10px;
    min-height: 0;
    overflow: hidden;

    .card-title {
      font-size: 14px;
      font-weight: 600;
      color: $text-primary;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      margin-bottom: 6px;
      word-break: break-all;
    }

    .card-summary {
      font-size: 12px;
      color: $text-regular;
      line-height: 1.5;
      max-height: 36px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      text-overflow: ellipsis;
      word-break: break-word;
    }
  }

  // 卡片底部 - 差异化交互提示
  .card-footer {
    padding: 10px 16px;
    border-top: 1px solid $border-lighter;
    display: flex;
    align-items: center;
    justify-content: space-between;

    .card-interaction-hint {
      .hint-text {
        font-size: 12px;
        font-weight: 500;
        transition: color 0.25s;
      }
    }

    // 不同类型的交互提示颜色
    &.document .hint-text { color: #409eff; }
    &.mindmap .hint-text { color: #67c23a; }
    &.quiz .hint-text { color: #e6a23c; }
    &.code .hint-text { color: #f56c6c; }
    &.reading .hint-text { color: #8b5cf6; }

    .card-meta-info {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      color: $text-placeholder;

      .card-agent { color: $text-secondary; }
    }
  }

  // 特殊类型角标
  .card-badge {
    position: absolute;
    top: 12px;
    right: -20px;
    padding: 2px 28px;
    font-size: 11px;
    font-weight: 600;
    transform: rotate(45deg);
    display: flex;
    align-items: center;
    gap: 2px;
    color: #fff;

    &.quiz-badge {
      background: linear-gradient(135deg, #e6a23c, #f0c78a);
    }
  }

  // 类型特化样式
  &.card-mindmap {
    border-color: #e1f3d8;
    background: linear-gradient(180deg, #f8fff5 0%, #fff 30%);

    &:hover {
      border-color: #95d475;
      box-shadow: 0 6px 24px rgba(103, 194, 58, 0.15);
    }
  }

  &.card-quiz {
    border-color: #faecd8;
    background: linear-gradient(180deg, #fffcf5 0%, #fff 30%);

    &:hover {
      border-color: #f0c78a;
      box-shadow: 0 6px 24px rgba(230, 162, 60, 0.15);
    }
  }

  &.card-code {
    border-color: #fde2e2;
    background: linear-gradient(180deg, #fff8f8 0%, #fff 30%);

    &:hover {
      border-color: #fab6b6;
      box-shadow: 0 6px 24px rgba(245, 108, 108, 0.15);
    }
  }

  &.card-document {
    border-color: #d9ecff;
    background: linear-gradient(180deg, #f5faff 0%, #fff 30%);

    &:hover {
      border-color: #b3d8ff;
      box-shadow: 0 6px 24px rgba(64, 158, 255, 0.15);
    }
  }

  &.card-reading {
    border-color: #e9d5ff;
    background: linear-gradient(180deg, #faf5ff 0%, #fff 30%);

    &:hover {
      border-color: #c4b5fd;
      box-shadow: 0 6px 24px rgba(139, 92, 246, 0.15);
    }
  }
}

.resource-detail {
  .code-detail {
    // CodeExercise 子组件自带样式
  }
}

.safety-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0 0;
  flex-shrink: 0;
}
.safety-disclaimer {
  font-size: 11px;
  color: $text-secondary;
  margin-left: auto;
}

.detail-dialog-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;

  .detail-dialog-title {
    font-size: 16px;
    font-weight: 600;
    color: $text-primary;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    flex: 1;
    min-width: 0;
  }
}

:deep(.el-dialog.is-fullscreen) {
  .resource-detail {
    display: flex;
    flex-direction: column;
    height: calc(100vh - 100px);

    .el-scrollbar {
      flex: 1;
      min-height: 0;
    }

    .mindmap-area {
      flex: 1;
      min-height: 0;
      overflow: hidden;

      .mindmap-viewer {
        display: flex;
        flex-direction: column;
        height: 100%;

        .mindmap-container {
          flex: 1;
          height: 100%;
          min-height: 0;
        }
      }
    }

    .safety-info {
      padding: 4px 8px;
      border-top: 1px solid $border-color;
      margin-top: 2px;
      flex-shrink: 0;
      background: #fafafa;
      border-radius: 0 0 4px 4px;
    }
  }
}

// 非全屏模式：scrollbar限制高度
.resource-detail:not(.detail-fullscreen) {
  display: flex;
  flex-direction: column;
  max-height: 65vh;

  .el-scrollbar {
    flex: 1;
    min-height: 0;

    > .el-scrollbar__wrap {
      overflow-x: hidden;
    }
  }
}

// el-dialog body 不限制溢出，保证 scrollbar 正常显示
:deep(.resource-dialog) {
  .el-dialog__body {
    padding: 16px 20px;
    overflow: visible;
  }
}

// 思维导图详情：导图占主要空间
.detail-mindmap {
  display: flex;
  flex-direction: column;

  .mindmap-area {
    flex: 1;
    min-height: 500px;
    overflow: hidden;

    .mindmap-viewer {
      display: flex;
      flex-direction: column;
      height: 100%;

      .mindmap-container {
        flex: 1;
        height: 100%;
        min-height: 0;
      }
    }
  }
}

@media (max-width: 768px) {
  .resource-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start !important;
    padding: 12px;
  }
  .header-actions {
    flex-wrap: wrap;
    gap: 8px;
    width: 100%;

    .el-input {
      width: 100% !important;
    }

    .el-select {
      width: 100% !important;
    }

    .header-divider {
      display: none;
    }
  }

  .resource-content {
    padding: 0 12px 12px;
  }

  .resource-card {
    .card-header {
      padding: 10px 12px 6px;
    }

    .card-icon-wrap {
      width: 36px;
      height: 36px;
    }

    .card-body {
      padding: 0 12px 8px;
    }

    .card-footer {
      padding: 8px 12px;
      flex-wrap: wrap;
      gap: 4px;
    }

    .card-badge {
      display: none;
    }
  }

  .resource-stats-bar {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }

  .empty-guide {
    .guide-steps {
      flex-direction: column;
      gap: 8px;

      .guide-arrow {
        transform: rotate(90deg);
      }
    }
  }

  .safety-info {
    flex-wrap: wrap;
    gap: 6px;

    .safety-disclaimer {
      margin-left: 0;
      width: 100%;
    }
  }
}
</style>
