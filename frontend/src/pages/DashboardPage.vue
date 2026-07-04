<template>
  <div class="dashboard-page">
    <PageSkeleton v-if="loading" :rows="4" />
    <template v-else>
      <!-- 欢迎区域 + 今日概览 -->
      <div class="welcome-row">
        <div class="welcome-section">
          <div class="welcome-text">
            <h2>{{ greeting }}，{{ userName }}</h2>
            <p class="welcome-sub">今天想学点什么？</p>
          </div>
          <div class="quick-chat">
            <div class="search-box">
              <el-icon class="search-icon"><Search /></el-icon>
              <input
                v-model="quickQuestion"
                class="search-input"
                placeholder="输入问题，快速开始学习..."
                @keyup.enter="handleQuickChat"
              />
              <button class="search-btn" @click="handleQuickChat">开始学习</button>
            </div>
          </div>
        </div>
        <div class="today-stats">
          <div class="today-stat">
            <div class="today-num streak">{{ data.learning_stats?.streak_days || 0 }}</div>
            <div class="today-label">连续学习天</div>
          </div>
          <div class="today-divider"></div>
          <div class="today-stat">
            <div class="today-num">{{ data.learning_stats?.today_minutes || 0 }}<span class="unit">min</span></div>
            <div class="today-label">今日学习</div>
          </div>
          <div class="today-divider"></div>
          <div class="today-stat">
            <div class="today-num">{{ data.learning_stats?.today_activities || 0 }}</div>
            <div class="today-label">今日活动</div>
          </div>
          <div class="today-divider"></div>
          <div class="today-stat">
            <div class="today-num">{{ data.learning_stats?.total_learning_minutes || 0 }}<span class="unit">min</span></div>
            <div class="today-label">累计学习</div>
          </div>
        </div>
      </div>

      <!-- 快捷入口 -->
      <div class="quick-actions">
        <div class="action-item" @click="$router.push('/learning-path')">
          <div class="action-icon" style="background: linear-gradient(135deg, #667eea, #764ba2)">
            <el-icon :size="22"><Guide /></el-icon>
          </div>
          <span>生成路径</span>
        </div>
        <div class="action-item" @click="$router.push('/resources')">
          <div class="action-icon" style="background: linear-gradient(135deg, #f093fb, #f5576c)">
            <el-icon :size="22"><Collection /></el-icon>
          </div>
          <span>生成资源</span>
        </div>
        <div class="action-item" @click="$router.push('/assessment')">
          <div class="action-icon" style="background: linear-gradient(135deg, #4facfe, #00f2fe)">
            <el-icon :size="22"><EditPen /></el-icon>
          </div>
          <span>学习报告</span>
        </div>
        <div class="action-item" @click="$router.push('/')">
          <div class="action-icon" style="background: linear-gradient(135deg, #43e97b, #38f9d7)">
            <el-icon :size="22"><ChatDotRound /></el-icon>
          </div>
          <span>AI辅导</span>
        </div>
        <div class="action-item" @click="$router.push('/profile')">
          <div class="action-icon" style="background: linear-gradient(135deg, #fa709a, #fee140)">
            <el-icon :size="22"><UserFilled /></el-icon>
          </div>
          <span>我的画像</span>
        </div>
        <div class="action-item" @click="loadData" title="刷新数据">
          <div class="action-icon" style="background: linear-gradient(135deg, #a18cd1, #fbc2eb)">
            <el-icon :size="22"><Refresh /></el-icon>
          </div>
          <span>刷新</span>
        </div>
      </div>

      <!-- 画像摘要 + 学习路径 + 今日待办 -->
      <div class="main-row">
        <!-- 学习画像 -->
        <el-card class="main-card profile-card" shadow="hover" @click="$router.push('/profile')">
          <template #header>
            <div class="card-title-row">
              <span><el-icon><UserFilled /></el-icon> 学习画像</span>
              <el-icon class="card-arrow"><ArrowRight /></el-icon>
            </div>
          </template>
          <div class="profile-brief">
            <div class="profile-radar-wrap">
              <div ref="profileRadarRef" class="profile-radar"></div>
            </div>
            <div class="profile-tags">
              <div class="profile-item" v-if="data.profile_summary?.learning_goals?.length">
                <span class="label">学习目标</span>
                <div class="tag-list">
                  <el-tag v-for="g in data.profile_summary.learning_goals.slice(0,3)" :key="g" size="small" type="info">{{ g }}</el-tag>
                </div>
              </div>
              <div class="profile-item" v-if="data.profile_summary?.interests?.length">
                <span class="label">兴趣领域</span>
                <div class="tag-list">
                  <el-tag v-for="i in data.profile_summary.interests.slice(0,3)" :key="i" size="small">{{ i }}</el-tag>
                </div>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 进行中的路径（学习路线思维导图） -->
        <el-card class="main-card paths-card" shadow="hover">
          <template #header>
            <div class="card-title-row">
              <span><el-icon><Guide /></el-icon> 学习路径</span>
              <el-button type="primary" text size="small" @click="$router.push('/learning-path')">查看全部</el-button>
            </div>
          </template>
          <div v-if="!data.active_paths?.length" class="empty-hint">
            <p>还没有学习路径</p>
            <el-button type="primary" size="small" @click="$router.push('/learning-path')">创建路径</el-button>
          </div>
          <div v-else class="path-mindmap-wrap">
            <div class="path-mindmap-header">
              <span class="path-mindmap-name">{{ activePathName }}</span>
              <el-tag size="small" type="info">{{ activePathProgress }}%</el-tag>
            </div>
            <div v-if="dagNodes.length" class="path-dag-view" @click="goToLearningPath">
              <AsyncVueFlow
                :nodes="dagNodes"
                :edges="dagEdges"
                fit-view-on-init
                :prevent-cycling="false"
                :nodes-draggable="false"
                :elements-selectable="false"
                :elements-connectable="false"
                :default-zoom="0.75"
                class="path-dag-canvas"
              >
                <template #node-stageBox="props">
                  <div class="stage-group-box">
                    <div class="stage-group-title">
                      <span class="stage-group-badge">{{ (props.data?.stageIndex ?? 0) + 1 }}</span>
                      <span class="stage-group-name">{{ props.data?.label || '阶段' }}</span>
                    </div>
                  </div>
                </template>
                <AsyncBackground :gap="16" />
              </AsyncVueFlow>
            </div>
            <div v-else class="path-mindmap-loading">
              <el-icon class="loading-icon"><Loading /></el-icon>
              <span>加载路径中...</span>
            </div>
          </div>
        </el-card>

        <!-- 今日待办 -->
        <el-card class="main-card todo-card" shadow="hover">
          <template #header>
            <div class="card-title-row">
              <span><el-icon><List /></el-icon> 今日待办</span>
              <el-tag size="small" type="warning">{{ data.pending_nodes?.length || 0 }} 项</el-tag>
            </div>
          </template>
          <div v-if="!data.pending_nodes?.length" class="empty-hint">
            <p>暂无待办，太棒了！</p>
          </div>
          <div v-else class="todo-list">
            <div v-for="node in data.pending_nodes" :key="node.node_id" class="todo-item" @click="goToPathNode(node)">
              <el-tag :type="node.status === 'active' ? 'primary' : 'info'" size="small" effect="dark" round>
                {{ node.status === 'active' ? '进行中' : '待开始' }}
              </el-tag>
              <div class="todo-info">
                <div class="todo-title">{{ node.node_title || node.knowledge_point }}</div>
                <div class="todo-meta">{{ node.path_name }} · 约{{ node.estimated_minutes || '?' }}分钟</div>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 最近资源 + 推荐主题 + 最近活动 -->
      <div class="bottom-row">
        <!-- 最近资源 -->
        <el-card class="bottom-card resources-card" shadow="hover">
          <template #header>
            <div class="card-title-row">
              <span><el-icon><Collection /></el-icon> 最近资源</span>
              <el-button type="primary" text size="small" @click="$router.push('/resources')">资源中心</el-button>
            </div>
          </template>
          <div v-if="!data.recent_resources?.length" class="empty-hint">
            <p>还没有生成过资源</p>
          </div>
          <div v-else class="resource-scroll-list">
            <div v-for="res in data.recent_resources" :key="res.id" class="resource-list-item" @click="$router.push('/resources')">
              <div class="mini-icon" :class="res.resource_type">
                <el-icon :size="16">
                  <Document v-if="res.resource_type === 'document'" />
                  <Share v-else-if="res.resource_type === 'mindmap'" />
                  <EditPen v-else-if="res.resource_type === 'quiz'" />
                  <Monitor v-else-if="res.resource_type === 'code'" />
                  <VideoPlay v-else-if="res.resource_type === 'video'" />
                  <Reading v-else-if="res.resource_type === 'reading'" />
                  <Document v-else />
                </el-icon>
              </div>
              <div class="mini-info">
                <div class="mini-title">{{ res.title }}</div>
                <div class="mini-meta">{{ res.topic }} · {{ formatTimeAgo(res.create_time) }}</div>
              </div>
              <el-icon class="item-arrow"><ArrowRight /></el-icon>
            </div>
          </div>
        </el-card>

        <!-- 推荐主题 + 最近活动 -->
        <div class="right-column">
          <el-card class="bottom-card recommend-card" shadow="hover">
            <template #header>
              <div class="card-title-row">
                <span><el-icon><Reading /></el-icon> 推荐主题</span>
              </div>
            </template>
            <div class="topic-grid">
              <div
                v-for="topic in data.recommended_topics"
                :key="topic"
                class="topic-item"
                @click="handleTopicClick(topic)"
              >
                <el-icon><Reading /></el-icon>
                <span>{{ topic }}</span>
              </div>
            </div>
          </el-card>

          <el-card v-if="data.recent_activities?.length" class="bottom-card activity-card" shadow="hover">
            <template #header>
              <div class="card-title-row">
                <span><el-icon><Clock /></el-icon> 最近活动</span>
              </div>
            </template>
            <div class="activity-list">
              <div v-for="(act, idx) in data.recent_activities.slice(0, 5)" :key="idx" class="activity-item">
                <el-tag size="small" :type="getActivityTagType(act.activity_type)">{{ getActivityLabel(act.activity_type) }}</el-tag>
                <span class="activity-desc">{{ act.activity_desc }}</span>
                <span class="activity-time">{{ formatTimeAgo(act.create_time) }}</span>
              </div>
            </div>
          </el-card>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, defineAsyncComponent } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Search, UserFilled, Guide, Collection, Reading, Document, Share,
  EditPen, Monitor, VideoPlay, ArrowRight, Refresh, ChatDotRound, List, Clock, Loading
} from '@element-plus/icons-vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { getDashboardOverview, getProfileChanges } from '@/api/dashboard'
import { getLearningPathDetail } from '@/api/agents'
import { useECharts } from '@/composables/useECharts'
import { useUserStore } from '@/stores/user'
import { formatTimeAgo, getTypeLabel } from '@/utils/format'
import '@vue-flow/core/dist/style.css'
import '@vue-flow/core/dist/theme-default.css'

const AsyncVueFlow = defineAsyncComponent(() => import('@vue-flow/core').then(m => m.VueFlow))
const AsyncBackground = defineAsyncComponent(() => import('@vue-flow/background').then(m => m.Background))

let dagre = null
const loadDagre = async () => {
  if (!dagre) {
    const mod = await import('@dagrejs/dagre')
    dagre = mod.default
  }
  return dagre
}

const router = useRouter()
const userStore = useUserStore()
const loading = ref(true)
const quickQuestion = ref('')
const data = ref({
  profile_summary: {},
  learning_stats: {},
  recent_activities: [],
  recent_resources: [],
  active_paths: [],
  recommended_topics: [],
  pending_nodes: []
})

const profileRadarRef = ref(null)
const { initChart: initProfileRadar } = useECharts(profileRadarRef)

// 学习路径节点（Vue Flow 流程图数据）
const dagNodes = ref([])
const dagEdges = ref([])
const activePathName = ref('')
const activePathProgress = ref(0)

const goToLearningPath = () => {
  router.push('/learning-path')
}

// 今日待办点击跳转：携带 path_id 自动展开对应路径
const goToPathNode = (node) => {
  if (node.path_id) {
    router.push({ path: '/learning-path', query: { path_id: node.path_id } })
  } else {
    router.push('/learning-path')
  }
}

// 构建 Vue Flow 节点（TB 垂直布局，按阶段分组 + 外边框装饰）
const buildPathDag = async (pathNodes) => {
  if (!pathNodes || pathNodes.length === 0) {
    dagNodes.value = []
    dagEdges.value = []
    return
  }
  const dagreLib = await loadDagre()
  const g = new dagreLib.graphlib.Graph()
  g.setDefaultEdgeLabel(() => ({}))
  g.setGraph({ rankdir: 'TB', nodesep: 30, ranksep: 100, marginx: 30, marginy: 30 })

  // 按阶段分组
  const sorted = [...pathNodes].sort((a, b) => (a.node_order || 0) - (b.node_order || 0))
  const hasStageName = sorted.some(n => n.stage_name)
  const STAGE_SIZE = 4
  let stages
  if (hasStageName) {
    const stageMap = new Map()
    for (const node of sorted) {
      const name = node.stage_name || '未分组'
      if (!stageMap.has(name)) stageMap.set(name, [])
      stageMap.get(name).push(node)
    }
    stages = Array.from(stageMap.entries()).map(([name, nodes], i) => ({ name, nodes, index: i }))
  } else {
    stages = []
    for (let i = 0; i < sorted.length; i += STAGE_SIZE) {
      stages.push({ name: `阶段 ${Math.floor(i / STAGE_SIZE) + 1}`, nodes: sorted.slice(i, i + STAGE_SIZE), index: Math.floor(i / STAGE_SIZE) })
    }
  }

  const learningNodes = []
  const flowEdges = []
  let prevNodeId = null

  stages.forEach((stage) => {
    stage.nodes.forEach((node, idx) => {
      const status = node.status || 'pending'
      const bgColor = status === 'completed' ? '#52c41a' : status === 'in_progress' ? '#1890ff' : '#d9d9d9'
      const textColor = status === 'pending' ? '#666' : '#fff'
      const nodeId = `node-${node.id || (learningNodes.length + 1)}`
      const label = node.title || node.knowledge_point || `步骤${idx + 1}`
      const shortLabel = label.length > 10 ? label.substring(0, 10) + '…' : label
      g.setNode(nodeId, { label: shortLabel, width: 140, height: 40 })
      learningNodes.push({
        id: nodeId,
        label: shortLabel,
        style: {
          background: bgColor,
          color: textColor,
          padding: '8px 12px',
          borderRadius: '6px',
          fontSize: '12px',
          fontWeight: 500,
          width: '140px',
          textAlign: 'center',
          border: status === 'in_progress' ? '2px solid #40a9ff' : 'none'
        },
        data: node
      })
      if (prevNodeId) {
        const edgeId = `edge-${nodeId}`
        g.setEdge(prevNodeId, nodeId)
        const prevNode = idx > 0 ? stage.nodes[idx - 1] : null
        flowEdges.push({
          id: edgeId,
          source: prevNodeId,
          target: nodeId,
          animated: idx > 0 && prevNode && prevNode.status === 'completed',
          style: { stroke: '#bbb', strokeWidth: 1.8 },
          type: 'smoothstep'
        })
      }
      prevNodeId = nodeId
    })
  })

  dagreLib.layout(g)

  // 构造阶段外框装饰节点
  const groupNodes = []
  const STAGE_PADDING = 18
  const STAGE_HEADER_HEIGHT = 28

  stages.forEach((stage, stageIndex) => {
    const stageNodeIds = stage.nodes.map((_, i) => {
      const node = stage.nodes[i]
      return `node-${node.id || (learningNodes.findIndex(n => n.data === node) + 1)}`
    })
    const positions = stage.nodes.map((node) => {
      const nodeId = `node-${node.id || (learningNodes.findIndex(n => n.data === node) + 1)}`
      const pos = g.node(nodeId)
      return pos ? { x: pos.x, y: pos.y, width: pos.width, height: pos.height } : null
    }).filter(Boolean)
    if (!positions.length) return

    const minX = Math.min(...positions.map(p => p.x - p.width / 2))
    const maxX = Math.max(...positions.map(p => p.x + p.width / 2))
    const minY = Math.min(...positions.map(p => p.y - p.height / 2))
    const maxY = Math.max(...positions.map(p => p.y + p.height / 2))
    const groupX = minX - STAGE_PADDING
    const groupY = minY - STAGE_PADDING - STAGE_HEADER_HEIGHT
    const groupW = (maxX - minX) + STAGE_PADDING * 2
    const groupH = (maxY - minY) + STAGE_PADDING * 2 + STAGE_HEADER_HEIGHT

    groupNodes.push({
      id: `stage-box-${stageIndex}`,
      type: 'stageBox',
      position: { x: groupX, y: groupY },
      data: { label: stage.name, stageIndex },
      style: { width: `${groupW}px`, height: `${groupH}px` },
      draggable: false,
      selectable: false,
      connectable: false,
      zIndex: 0
    })
  })

  // 学习节点使用 dagre 绝对坐标
  learningNodes.forEach(n => {
    const pos = g.node(n.id)
    if (pos) {
      n.position = { x: pos.x - pos.width / 2, y: pos.y - pos.height / 2 }
      n.zIndex = 1
    }
  })

  dagNodes.value = [...groupNodes, ...learningNodes]
  dagEdges.value = flowEdges
}

const loadActivePathNodes = async (paths) => {
  if (!paths || paths.length === 0) {
    dagNodes.value = []
    dagEdges.value = []
    activePathName.value = ''
    activePathProgress.value = 0
    return
  }
  // 优先选择 active 状态的路径，否则取第一个
  const target = paths.find(p => p.status === 'active') || paths[0]
  activePathName.value = target.path_name || '学习路径'
  activePathProgress.value = target.progress || 0
  try {
    const res = await getLearningPathDetail(target.id)
    if (res.code === 1000) {
      const detailNodes = res.data?.nodes || []
      const mapped = detailNodes.map((n, i) => ({
        id: n.id || i + 1,
        node_order: n.node_order || i + 1,
        title: n.title || n.knowledge_point || `步骤${i + 1}`,
        knowledge_point: n.knowledge_point,
        stage_name: n.stage_name || '',
        status: n.status || 'pending'
      }))
      await buildPathDag(mapped)
    }
  } catch (e) {
    dagNodes.value = []
    dagEdges.value = []
  }
}

const userName = computed(() => userStore.userInfo?.nickname || userStore.userInfo?.username || '同学')

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 12) return '早上好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

function mapKnowledgeLevel(level) {
  if (!level) return 50
  if (level.includes('初级') || level.includes('入门')) return 30
  if (level.includes('中级') || level.includes('进阶')) return 60
  if (level.includes('高级') || level.includes('精通')) return 90
  return 50
}

function mapLearningPace(pace) {
  if (!pace) return 50
  if (pace.includes('慢')) return 30
  if (pace.includes('快')) return 90
  if (pace.includes('中')) return 60
  return 50
}

function mapCognitiveStyle(style) {
  if (!style) return 50
  if (style.includes('视觉')) return 70
  if (style.includes('听觉')) return 65
  if (style.includes('动手')) return 75
  if (style.includes('理论')) return 60
  if (style.includes('实践')) return 75
  return 50
}

function renderProfileRadar(retryCount = 0) {
  if (!profileRadarRef.value) {
    // 容器未就绪，最多重试 5 次
    if (retryCount < 5) {
      setTimeout(() => renderProfileRadar(retryCount + 1), 200)
    }
    return
  }
  const p = data.value.profile_summary || {}
  const values = [
    mapKnowledgeLevel(p.knowledge_level),
    mapLearningPace(p.learning_pace),
    mapCognitiveStyle(p.cognitive_style),
    Math.min((p.learning_goals?.length || 0) * 20 + 20, 100),
    Math.min((p.interests?.length || 0) * 15 + 30, 100),
    Math.max(100 - (p.error_patterns?.length || 0) * 20, 20)
  ]
  initProfileRadar({
    radar: {
      indicator: [
        { name: '知识水平', max: 100 },
        { name: '学习节奏', max: 100 },
        { name: '认知风格', max: 100 },
        { name: '目标专注', max: 100 },
        { name: '兴趣广度', max: 100 },
        { name: '学习稳定', max: 100 }
      ],
      shape: 'polygon',
      radius: '65%',
      axisName: { color: '#909399' },
      splitArea: { areaStyle: { color: ['rgba(64,158,255,0.02)', 'rgba(64,158,255,0.05)'] } },
      splitLine: { lineStyle: { color: '#e4e7ed' } },
      axisLine: { lineStyle: { color: '#e4e7ed' } }
    },
    series: [{
      type: 'radar',
      data: [{
        value: values,
        name: '学习画像',
        areaStyle: { opacity: 0.2, color: '#1890FF' },
        lineStyle: { color: '#1890FF' },
        itemStyle: { color: '#1890FF' }
      }]
    }]
  })
}

function getActivityTagType(type) {
  const map = { quiz: 'warning', resource_view: 'primary', path_progress: 'success', chat: 'info', qa: 'info', study: '' }
  return map[type] || 'info'
}

function getActivityLabel(type) {
  const map = { quiz: '答题', resource_view: '资源', path_progress: '路径', chat: '辅导', qa: '答疑', study: '学习' }
  return map[type] || type
}

function handleQuickChat() {
  if (!quickQuestion.value.trim()) return
  router.push({ path: '/', query: { q: quickQuestion.value.trim() } })
}

function handleTopicClick(topic) {
  router.push({ path: '/resources', query: { topic } })
}

async function loadData() {
  loading.value = true
  try {
    const res = await getDashboardOverview()
    if (res.code === 1000) {
      data.value = res.data
      lastProfileUpdateTime.value = res.data.profile_summary?.update_time || ''
      // 加载活动路径节点用于学习路线思维导图
      loadActivePathNodes(res.data.active_paths)
    }
  } catch (e) {
    console.error('加载仪表盘数据失败', e)
  } finally {
    loading.value = false
    // 必须在 loading=false 后（DOM 渲染完成）再初始化雷达图
    await nextTick()
    renderProfileRadar()
  }
}

// 画像变更轮询
const lastProfileUpdateTime = ref('')
let profilePollTimer = null

async function checkProfileChanges() {
  try {
    const res = await getProfileChanges()
    if (res.code === 1000) {
      const newTime = res.data.update_time || ''
      if (lastProfileUpdateTime.value && newTime && newTime !== lastProfileUpdateTime.value) {
        lastProfileUpdateTime.value = newTime
        await loadData()
        ElMessage.info('学习画像已自动更新')
      } else {
        lastProfileUpdateTime.value = newTime
      }
    }
  } catch (e) {
    // 静默失败
  }
}

onMounted(() => {
  loadData()
  profilePollTimer = setInterval(checkProfileChanges, 60000)
})

onUnmounted(() => {
  if (profilePollTimer) {
    clearInterval(profilePollTimer)
    profilePollTimer = null
  }
})
</script>

<style scoped>
.dashboard-page {
  padding: 20px 28px;
  max-width: 100%;
  margin: 0 auto;
  min-height: 100vh;
  overflow-y: auto;
}

/* ===== 欢迎行 ===== */
.welcome-row {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 24px;
  margin-bottom: 18px;
}

.welcome-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 28px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 14px;
  color: #fff;
}

.welcome-text h2 {
  margin: 0 0 4px;
  font-size: 24px;
}

.welcome-sub {
  margin: 0;
  opacity: 0.85;
  font-size: 15px;
}

.quick-chat {
  width: 400px;
}

.search-box {
  display: flex;
  align-items: center;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 24px;
  padding: 4px 4px 4px 16px;
  backdrop-filter: blur(4px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  transition: all 0.3s;
}

.search-box:focus-within {
  background: rgba(255, 255, 255, 0.3);
  border-color: rgba(255, 255, 255, 0.5);
  box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.15);
}

.search-icon {
  color: rgba(255, 255, 255, 0.7);
  font-size: 16px;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: #fff;
  font-size: 14px;
  padding: 8px 12px;
  min-width: 0;
}

.search-input::placeholder {
  color: rgba(255, 255, 255, 0.6);
}

.search-btn {
  background: var(--bg-secondary);
  color: #667eea;
  border: none;
  border-radius: 20px;
  padding: 8px 20px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
}

.search-btn:hover {
  background: #f0f0ff;
  transform: scale(1.02);
}

.today-stats {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 18px 32px;
  background: var(--bg-secondary);
  border-radius: 14px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.today-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 70px;
}

.today-num {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  line-height: 1.2;
}

.today-num.streak {
  color: #e6a23c;
}

.today-num .unit {
  font-size: 13px;
  font-weight: 400;
  color: #909399;
  margin-left: 2px;
}

.today-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  white-space: nowrap;
}

.today-divider {
  width: 1px;
  height: 36px;
  background: #ebeef5;
}

/* ===== 快捷入口 ===== */
.quick-actions {
  display: flex;
  gap: 14px;
  margin-bottom: 18px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--bg-secondary);
  cursor: pointer;
  transition: all 0.2s;
  flex: 1;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

.action-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.action-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.action-item span {
  font-size: 13px;
  color: #606266;
  white-space: nowrap;
}

/* ===== 主行：画像 + 路径 + 待办 ===== */
.main-row {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 16px;
  margin-bottom: 18px;
}

.main-card {
  min-height: 240px;
}

.main-card :deep(.el-card__body) {
  padding: 18px;
}

.main-card :deep(.el-card__header) {
  padding: 14px 18px;
}

.card-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title-row span {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  font-size: 15px;
}

.card-arrow {
  color: #c0c4cc;
}

/* 画像 */
.profile-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.profile-card:hover {
  transform: translateY(-2px);
}

.profile-brief {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: stretch;
}

.profile-radar-wrap {
  width: 100%;
}

.profile-radar {
  width: 100%;
  height: 260px;
}

.profile-tags {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 16px;
  width: 100%;
  justify-content: center;
}

.profile-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.profile-item .label {
  font-size: 13px;
  color: #909399;
  width: 32px;
  flex-shrink: 0;
  line-height: 26px;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

/* 路径 - 弯曲思维导图 */
.path-mindmap-wrap {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.path-mindmap-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--border-color);
}

.path-mindmap-name {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.path-dag-view {
  width: 100%;
  height: 220px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  overflow: hidden;
  background: var(--bg-primary);
  cursor: pointer;
  transition: border-color 0.2s;
}

.path-dag-view:hover {
  border-color: #409eff;
}

.path-dag-canvas {
  height: 100%;
  width: 100%;
}

/* 阶段分组外框（stageBox 自定义节点） */
.stage-group-box {
  width: 100%;
  height: 100%;
  border: 2px dashed #91caff;
  border-radius: 12px;
  background: rgba(64, 158, 255, 0.04);
  position: relative;
  box-sizing: border-box;

  .stage-group-title {
    position: absolute;
    top: -14px;
    left: 16px;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(135deg, #1890ff 0%, #40a9ff 100%);
    color: #fff;
    padding: 4px 14px;
    border-radius: 14px;
    font-size: 13px;
    font-weight: 600;
    box-shadow: 0 2px 6px rgba(24, 144, 255, 0.3);
    white-space: nowrap;

    .stage-group-badge {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.3);
      color: #fff;
      font-size: 11px;
      font-weight: 700;
    }

    .stage-group-name {
      max-width: 180px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}

.path-mindmap-loading {
  height: 220px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #909399;
  font-size: 13px;
}

.path-mindmap-loading .loading-icon {
  animation: spin 1s linear infinite;
  color: #409eff;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 待办 */
.todo-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.todo-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 8px 0;
  cursor: pointer;
  border-bottom: 1px solid var(--border-color);
}

.todo-item:last-child {
  border-bottom: none;
}

.todo-info {
  flex: 1;
  min-width: 0;
}

.todo-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.todo-meta {
  font-size: 12px;
  color: #909399;
  margin-top: 3px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* ===== 底部行 ===== */
.bottom-row {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 16px;
}

.bottom-card :deep(.el-card__body) {
  padding: 18px;
}

.bottom-card :deep(.el-card__header) {
  padding: 14px 18px;
}

.bottom-card .card-title-row span {
  font-size: 15px;
  font-weight: 600;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 资源列表 - 纵向滚动 */
.resource-scroll-list {
  max-height: 320px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-right: 4px;
}

.resource-scroll-list::-webkit-scrollbar {
  width: 4px;
}

.resource-scroll-list::-webkit-scrollbar-track {
  background: transparent;
}

.resource-scroll-list::-webkit-scrollbar-thumb {
  background: #dcdfe6;
  border-radius: 4px;
}

.resource-scroll-list::-webkit-scrollbar-thumb:hover {
  background: #c0c4cc;
}

.resource-list-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--bg-primary);
  cursor: pointer;
  transition: all 0.2s;
}

.resource-list-item:hover {
  background: #ecf5ff;
}

.item-arrow {
  color: #c0c4cc;
  font-size: 14px;
  flex-shrink: 0;
}

.mini-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.mini-icon.document { background: #409eff; }
.mini-icon.mindmap { background: #67c23a; }
.mini-icon.quiz { background: #e6a23c; }
.mini-icon.code { background: #f56c6c; }
.mini-icon.video { background: #9b59b6; }
.mini-icon.reading { background: #909399; }

.mini-info {
  flex: 1;
  min-width: 0;
}

.mini-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.mini-meta {
  font-size: 12px;
  color: #909399;
  margin-top: 3px;
}

/* 推荐主题 */
.topic-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.topic-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--bg-primary);
  cursor: pointer;
  transition: all 0.2s;
  font-size: 14px;
  color: #606266;
}

.topic-item:hover {
  background: #ecf5ff;
  color: #409eff;
}

/* 活动 */
.activity-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 0;
}

.activity-desc {
  flex: 1;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-time {
  font-size: 12px;
  color: #c0c4cc;
  white-space: nowrap;
}

.empty-hint {
  text-align: center;
  color: #909399;
  padding: 16px 0;
}

.empty-hint p {
  margin-bottom: 8px;
  font-size: 14px;
}

/* ===== 响应式 ===== */
@media (max-width: 1200px) {
  .main-row {
    grid-template-columns: 1fr 1fr;
  }
  .todo-card {
    grid-column: 1 / -1;
  }
}

@media (max-width: 900px) {
  .welcome-row {
    grid-template-columns: 1fr;
  }
  .today-stats {
    justify-content: center;
  }
  .quick-actions {
    flex-wrap: wrap;
  }
  .action-item {
    flex: 0 0 calc(33.33% - 10px);
  }
  .main-row {
    grid-template-columns: 1fr;
  }
  .bottom-row {
    grid-template-columns: 1fr;
  }
  .resource-scroll-list {
    max-height: none;
  }
}

@media (max-width: 768px) {
  .dashboard-page {
    padding: 12px;
  }
  .welcome-section {
    flex-direction: column;
    gap: 12px;
    padding: 16px;
  }
  .quick-chat {
    width: 100%;
  }
  .search-box {
    flex-wrap: wrap;
  }
  .search-input {
    width: 100%;
  }
  .action-item {
    flex: 0 0 calc(50% - 7px);
  }
  .topic-grid {
    grid-template-columns: 1fr;
  }
}
</style>
