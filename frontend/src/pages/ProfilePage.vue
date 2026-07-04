<template>
  <div class="profile-page">
    <PageSkeleton v-if="pageLoading" :rows="4" />
    <template v-else>
    <div class="profile-left">
      <div class="profile-card">
        <div class="card-header">
          <h3>学习画像</h3>
          <el-tag :type="profile.conversation_count > 0 ? 'success' : 'info'" size="small">
            {{ profile.conversation_count > 0 ? `已更新${profile.conversation_count}次` : '待构建' }}
          </el-tag>
        </div>
        <div class="completeness-section">
          <div class="completeness-header">
            <span class="completeness-label">画像完整度</span>
            <span class="completeness-percent" :style="{ color: completenessColor }">{{ completenessPercent }}%</span>
          </div>
          <div class="completeness-bar">
            <div class="completeness-fill" :style="{ width: completenessPercent + '%', background: completenessColor }"></div>
          </div>
          <div class="completeness-hint">已完善 {{ filledDimensionCount }}/6 个维度</div>
        </div>
        <div class="stats-overview">
          <div class="stat-mini">
            <div class="stat-mini-value">{{ profile.conversation_count || 0 }}</div>
            <div class="stat-mini-label">画像更新</div>
          </div>
          <div class="stat-mini">
            <div class="stat-mini-value">{{ profile.interests?.length || 0 }}</div>
            <div class="stat-mini-label">兴趣领域</div>
          </div>
          <div class="stat-mini">
            <div class="stat-mini-value">{{ profile.learning_goals?.length || 0 }}</div>
            <div class="stat-mini-label">学习目标</div>
          </div>
          <div class="stat-mini">
            <div class="stat-mini-value">{{ profile.error_patterns?.length || 0 }}</div>
            <div class="stat-mini-label">薄弱点</div>
          </div>
        </div>
        <div class="radar-chart-container">
          <div ref="radarChartRef" class="radar-chart"></div>
        </div>
        <div class="profile-dimensions">
          <div v-for="(dim, key) in dimensions" :key="key" class="dimension-item">
            <div class="dim-header">
              <span class="dim-label">{{ dim.label }}</span>
              <div class="dim-value-wrap">
                <span class="dim-value">{{ getDimensionValue(key) }}</span>
                <el-button size="small" text type="primary" @click="editDimension(key)" class="dim-edit-btn">
                  <el-icon :size="12"><EditPen /></el-icon>
                </el-button>
              </div>
            </div>
            <div class="dim-progress-bar">
              <div class="dim-progress-fill" :style="{ width: getDimensionProgress(key) + '%', background: getProgressColor(getDimensionProgress(key)) }"></div>
            </div>
            <div class="dim-progress-info">
              <span class="dim-progress-percent" :style="{ color: getProgressColor(getDimensionProgress(key)) }">{{ getDimensionProgress(key) }}%</span>
              <span class="dim-desc">{{ dim.description }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="profile-right">
      <div class="chat-card">
        <div class="card-header">
          <h3>画像对话</h3>
          <div class="card-header-actions">
            <span class="hint">通过对话构建你的学习画像</span>
            <el-button size="small" text type="primary" @click="exportProfile">
              <el-icon><DocumentCopy /></el-icon> 导出画像
            </el-button>
            <el-button size="small" text type="danger" @click="clearChat">
              <el-icon><Delete /></el-icon> 清空对话
            </el-button>
            <el-button size="small" text type="warning" @click="resetProfile">
              <el-icon><RefreshRight /></el-icon> 重置画像
            </el-button>
            <el-button size="small" type="primary" @click="regenerateProfile" :loading="chatLoading">
              <el-icon><Refresh /></el-icon> 重新生成画像
            </el-button>
          </div>
        </div>
        <div class="chat-messages" ref="chatMessagesRef">
          <div v-if="chatMessages.length === 0" class="welcome">
            <el-avatar :size="48" class="bg-theme-blue">
              <el-icon :size="24"><UserFilled /></el-icon>
            </el-avatar>
            <p class="welcome-title">你好！我是你的学习画像分析师</p>
            <p class="welcome-subtitle">通过简单的对话，我来帮你构建专属的学习画像</p>
            <div class="welcome-steps">
              <div class="step-item">
                <div class="step-num">1</div>
                <div class="step-text">告诉我你的<strong>专业和基础</strong></div>
              </div>
              <div class="step-arrow">→</div>
              <div class="step-item">
                <div class="step-num">2</div>
                <div class="step-text">描述你的<strong>学习目标</strong></div>
              </div>
              <div class="step-arrow">→</div>
              <div class="step-item">
                <div class="step-num">3</div>
                <div class="step-text">分享你的<strong>学习习惯</strong></div>
              </div>
            </div>
            <div class="quick-actions">
              <el-button size="small" round @click="quickSend('我是计算机专业的学生')">💻 计算机专业</el-button>
              <el-button size="small" round @click="quickSend('我想学习Java编程')">☕ 学Java</el-button>
              <el-button size="small" round @click="quickSend('我是零基础初学者')">🌱 零基础</el-button>
              <el-button size="small" round @click="quickSend('我更喜欢看视频和动手练习')">🎬 视频实操型</el-button>
              <el-button size="small" round @click="quickSend('我想准备期末考试')">📝 备考冲刺</el-button>
              <el-button size="small" round @click="quickSend('我对人工智能和数据分析感兴趣')">🤖 AI与数据</el-button>
            </div>
            <div v-if="emptyDimensionTips.length > 0" class="quick-actions dimension-tips">
              <span class="tip-label">快速完善画像：</span>
              <el-button v-for="tip in emptyDimensionTips" :key="tip.key" size="small" type="primary" plain round @click="quickSend(tip.question)">
                {{ tip.label }}
              </el-button>
            </div>
            <div class="welcome-hint">💡 不知道怎么说？直接告诉我你学什么、想学什么就好！</div>
          </div>
          <div v-for="(msg, idx) in chatMessages" :key="idx" class="chat-msg" :class="msg.role">
            <div class="msg-avatar">
              <el-avatar v-if="msg.role === 'user'" :size="28"><el-icon><User /></el-icon></el-avatar>
              <el-avatar v-else :size="28" class="bg-theme-blue"><el-icon><Monitor /></el-icon></el-avatar>
            </div>
            <div class="msg-body">
              <div class="msg-content" v-html="sanitize(formatMsg(msg.content))"></div>
              <div v-if="msg.role === 'assistant' && msg.suggestions && msg.suggestions.length > 0" class="msg-suggestions" :class="{ 'suggestions-deep': msg.suggestionType === 'deep' }">
                <div class="suggestions-label">{{ msg.suggestionType === 'deep' ? '深入探索：' : '你可以这样回答：' }}</div>
                <el-button
                  v-for="(suggestion, sIdx) in msg.suggestions"
                  :key="sIdx"
                  size="small"
                  @click="quickSend(suggestion)"
                  class="suggestion-btn"
                >
                  <span class="suggestion-text">{{ suggestion }}</span>
                  <el-icon class="suggestion-arrow"><ArrowRight /></el-icon>
                </el-button>
              </div>
              <div class="msg-meta">
                <span class="msg-time">{{ formatTime(msg.timestamp) }}</span>
                <span v-if="msg.role === 'assistant'" class="msg-copy-code" @click="copyAllCode(msg.content)">复制代码</span>
              </div>
            </div>
            <div v-if="msg.role === 'assistant'" class="msg-source">
              <el-tag size="small" type="info">AI辅导回复</el-tag>
            </div>
          </div>
          <div v-if="chatLoading" class="chat-msg assistant">
            <div class="msg-avatar">
              <el-avatar :size="28" class="bg-theme-blue"><el-icon><Monitor /></el-icon></el-avatar>
            </div>
            <div class="msg-body">
              <div v-if="streamingContent" class="msg-content streaming" v-html="sanitize(formatMsg(streamingContent))"></div>
              <div v-else class="msg-content">
                <div class="typing-dots"><span></span><span></span><span></span></div>
              </div>
            </div>
          </div>
        </div>
        <div class="chat-input-area">
          <el-input
            v-model="inputMsg"
            placeholder="告诉我你的学习情况... (Enter发送)"
            @keydown.enter="handleSend"
            :disabled="chatLoading"
          >
            <template #append>
              <el-button @click="handleSend" :loading="chatLoading">发送</el-button>
            </template>
          </el-input>
        </div>
      </div>
    </div>
    </template>

    <!-- 编辑维度弹窗 -->
    <el-dialog v-model="editDialogVisible" :title="`编辑${editDimLabel}`" width="420px" destroy-on-close>
      <div v-if="editDimKey === 'knowledge_level' || editDimKey === 'cognitive_style' || editDimKey === 'learning_pace'">
        <el-radio-group v-model="editDimValue" style="display:flex;flex-direction:column;gap:8px">
          <el-radio v-for="opt in dimensions[editDimKey]?.options || []" :key="opt" :value="opt">{{ opt }}</el-radio>
        </el-radio-group>
      </div>
      <div v-else-if="editDimKey === 'error_patterns' || editDimKey === 'learning_goals' || editDimKey === 'interests'">
        <el-checkbox-group v-model="editDimMultiValue" style="display:flex;flex-direction:column;gap:6px">
          <el-checkbox v-for="opt in dimensions[editDimKey]?.options || []" :key="opt" :label="opt" :value="opt" />
        </el-checkbox-group>
        <div style="margin-top:8px">
          <el-input v-model="editDimCustomValue" placeholder="自定义值（回车添加）" size="small" @keyup.enter="addCustomValue">
            <template #append>
              <el-button @click="addCustomValue">添加</el-button>
            </template>
          </el-input>
        </div>
      </div>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveDimensionEdit" :loading="editSaving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch, computed } from 'vue'
import { Delete, RefreshRight, DocumentCopy, EditPen, ArrowRight, UserFilled, User, Monitor } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { getProfile, getProfileDimensions, profileChatStream, updateProfile, deleteProfileApi } from '@/api/profile'
import { marked } from 'marked'
import { sanitize } from '@/utils/sanitize'
import { useECharts } from '@/composables/useECharts'
import { useCodeHighlight } from '@/composables/useCodeHighlight'
import { useActiveComponent } from '@/composables/useActiveComponent'
import { useUserStore } from '@/stores/user'
import { useTaskStore } from '@/stores/task'

const { isActive: isComponentActive, abortController, createAbortController, abort: abortRequest } = useActiveComponent()

const CHAT_STORAGE_KEY = 'profile_chat_messages'
const MAX_STORED_MESSAGES = 100

const userStore = useUserStore()
const taskStore = useTaskStore()

const pageLoading = ref(true)

// 编辑维度相关
const editDialogVisible = ref(false)
const editDimKey = ref('')
const editDimLabel = ref('')
const editDimValue = ref('')
const editDimMultiValue = ref([])
const editDimCustomValue = ref('')
const editSaving = ref(false)

const editDimension = (key) => {
  editDimKey.value = key
  editDimLabel.value = dimensions[key]?.label || key
  const currentVal = profile.value[key]
  if (['error_patterns', 'learning_goals', 'interests'].includes(key)) {
    editDimMultiValue.value = Array.isArray(currentVal) ? [...currentVal] : (currentVal ? [currentVal] : [])
    editDimValue.value = ''
  } else {
    editDimValue.value = currentVal || ''
    editDimMultiValue.value = []
  }
  editDimCustomValue.value = ''
  editDialogVisible.value = true
}

const addCustomValue = () => {
  const val = editDimCustomValue.value.trim()
  if (val && !editDimMultiValue.value.includes(val)) {
    editDimMultiValue.value.push(val)
    editDimCustomValue.value = ''
  }
}

const saveDimensionEdit = async () => {
  editSaving.value = true
  try {
    const key = editDimKey.value
    let value
    if (['error_patterns', 'learning_goals', 'interests'].includes(key)) {
      value = editDimMultiValue.value
    } else {
      value = editDimValue.value
    }
    const updated = { ...profile.value, [key]: value }
    await updateProfile(updated)
    profile.value = updated
    editDialogVisible.value = false
    ElMessage.success('画像已更新')
  } catch (e) {
    ElMessage.error('更新失败')
  } finally {
    editSaving.value = false
  }
}

const loadSavedMessages = () => {
  try {
    const saved = localStorage.getItem(CHAT_STORAGE_KEY)
    if (saved) {
      const parsed = JSON.parse(saved)
      if (Array.isArray(parsed)) return parsed.slice(-MAX_STORED_MESSAGES)
    }
  } catch (e) { /* ignore */ }
  return []
}

const profile = ref({ profile_data: {}, conversation_count: 0 })
const dimensions = ref({})
const chatMessages = ref(loadSavedMessages())
const inputMsg = ref('')
const chatLoading = ref(false)
const streamingContent = ref('')
const chatMessagesRef = ref(null)
const radarChartRef = ref(null)
const { initChart, chartInstance: echartsInstance, resize: resizeChart } = useECharts(radarChartRef)
const { highlightAll } = useCodeHighlight()

const levelMap = { '零基础': 1, '入门': 2, '初级': 2, '中级': 3, '高级': 4, '精通': 5 }
const styleMap = { '视觉型(偏好图表/视频)': 4, '听觉型(偏好讲解/音频)': 3, '动手型(偏好实操/练习)': 2, '阅读型(偏好文档/书籍)': 1, '视觉型': 4, '听觉型': 3, '动手型': 2, '阅读型': 1, '练习型': 2, '实践型': 2, '互动型': 3, '综合型': 2 }
const paceMap = { '慢速(深入理解每个细节)': 1, '适中(平衡深度和进度)': 2, '快速(抓住重点快速推进)': 3, '慢速': 1, '适中': 2, '快速': 3, '碎片学习型': 1, '适中节奏型': 2, '深度学习型': 3 }

const isDimensionFilled = (key) => {
  const val = profile.value.profile_data?.[key]
  if (!val) return false
  if (Array.isArray(val)) return val.length > 0
  if (typeof val === 'object') {
    if (val.level || val.type || val.style) return true
    if (val.mastered && val.mastered.length > 0) return true
    if (val.preferences && Object.keys(val.preferences).length > 0) return true
    return false
  }
  return val !== ''
}

const filledDimensionCount = computed(() => {
  const keys = ['knowledge_level', 'cognitive_style', 'learning_pace', 'error_patterns', 'learning_goals', 'interests']
  return keys.filter(k => isDimensionFilled(k)).length
})

const completenessPercent = computed(() => {
  return Math.round((filledDimensionCount.value / 6) * 100)
})

const completenessColor = computed(() => {
  return getCompletenessColor(completenessPercent.value)
})

const getProgressColor = (percent) => {
  if (percent < 30) return '#F56C6C'
  if (percent < 70) return '#E6A23C'
  return '#67C23A'
}

const getCompletenessColor = (percent) => {
  if (percent < 33) return '#F56C6C'
  if (percent < 66) return '#E6A23C'
  return '#67C23A'
}

const getDimensionProgress = (key) => {
  const data = profile.value.profile_data || {}
  const val = data[key]
  if (!val) return 0
  if (Array.isArray(val) && val.length === 0) return 0

  switch (key) {
    case 'knowledge_level': {
      const klLevel = typeof val === 'object' ? (val.level || '') : (val || '')
      const mapped = levelMap[klLevel] || 0
      return Math.round((mapped / 5) * 100)
    }
    case 'cognitive_style': {
      return isDimensionFilled(key) ? 100 : 0
    }
    case 'learning_pace': {
      return isDimensionFilled(key) ? 100 : 0
    }
    case 'error_patterns': {
      const len = Array.isArray(val) ? val.length : 0
      if (len === 0) return 0
      if (len <= 2) return 40
      if (len <= 4) return 70
      return 100
    }
    case 'learning_goals': {
      const len = Array.isArray(val) ? val.length : 0
      if (len === 0) return 0
      return Math.min(len * 20, 100)
    }
    case 'interests': {
      const len = Array.isArray(val) ? val.length : 0
      if (len === 0) return 0
      return Math.min(len * 20, 100)
    }
    default:
      return isDimensionFilled(key) ? 100 : 0
  }
}

const emptyDimensionTips = computed(() => {
  const data = profile.value.profile_data || {}
  const tips = []
  const dimensionQuestions = {
    knowledge_level: { label: '知识水平', question: '我目前是零基础/入门/中级/高级水平' },
    cognitive_style: { label: '学习风格', question: '我更喜欢看视频/听讲解/动手练习/阅读文档来学习' },
    error_patterns: { label: '易错类型', question: '我学习时经常犯概念混淆/计算粗心/逻辑遗漏的错误' },
    learning_goals: { label: '学习目标', question: '你的学习目标是什么？' },
    learning_pace: { label: '学习节奏', question: '你喜欢慢速深入/适中节奏/快速推进的学习方式' },
    interests: { label: '兴趣方向', question: '你对哪些方向感兴趣？' }
  }
  for (const [key, tip] of Object.entries(dimensionQuestions)) {
    const val = data[key]
    if (!val || (Array.isArray(val) && val.length === 0) || val === '') {
      tips.push({ key, ...tip })
    }
  }
  return tips
})

const formatMsg = (content) => {
  if (!content) return ''
  const html = marked.parse(content)
  const div = document.createElement('div')
  div.innerHTML = html
  highlightAll(div)
  return div.innerHTML
}

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const d = new Date(timestamp)
  const h = String(d.getHours()).padStart(2, '0')
  const m = String(d.getMinutes()).padStart(2, '0')
  return `${h}:${m}`
}

const copyAllCode = (content) => {
  if (!content) return
  const codeBlockRegex = /```[\s\S]*?\n([\s\S]*?)```/g
  const codeBlocks = []
  let match
  while ((match = codeBlockRegex.exec(content)) !== null) {
    codeBlocks.push(match[1].trim())
  }
  if (codeBlocks.length > 0) {
    navigator.clipboard.writeText(codeBlocks.join('\n\n')).then(() => {
      ElMessage.success('代码已复制到剪贴板')
    })
  } else {
    ElMessage.info('该消息中没有代码块')
  }
}

const getDimensionValue = (key) => {
  const val = profile.value.profile_data?.[key]
  if (!val) return '未设置'
  if (Array.isArray(val)) return val.length > 0 ? val.join('、') : '未设置'
  if (typeof val === 'object') {
    const parts = []
    if (val.level) parts.push(val.level)
    else if (val.type) parts.push(val.type)
    else if (val.style) parts.push(val.style)
    if (val.mastered && Array.isArray(val.mastered)) parts.push(`已掌握${val.mastered.length}个知识点`)
    if (val.avg_session_minutes) parts.push(`平均${val.avg_session_minutes}分钟`)
    if (val.preferences && typeof val.preferences === 'object') {
      const topPref = Object.entries(val.preferences).sort((a, b) => b[1] - a[1])
      if (topPref.length > 0) parts.push(`偏好: ${topPref[0][0]}`)
    }
    return parts.length > 0 ? parts.join(' | ') : JSON.stringify(val)
  }
  return val
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatMessagesRef.value) {
      chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
    }
  })
}

const loadProfile = async () => {
  try {
    const res = await getProfile()
    if (res.data) {
      profile.value = res.data
      renderRadarChart()
    }
  } catch (e) {
    console.error('加载学习画像失败:', e)
    ElMessage.error('加载学习画像失败，请刷新重试')
  }
}

const loadDimensions = async () => {
  try {
    const res = await getProfileDimensions()
    const rawDimensions = res.data?.dimensions || {}
    const enrichedDimensions = {
      knowledge_level: {
        label: '知识基础',
        description: '你当前的知识掌握程度，包括零基础、入门、初级、中级、高级、精通等层级，帮助AI匹配适合你水平的内容'
      },
      cognitive_style: {
        label: '认知风格',
        description: '你偏好的学习方式，如视觉型(图表/视频)、听觉型(讲解/音频)、动手型(实操/练习)、阅读型(文档/书籍)'
      },
      learning_pace: {
        label: '学习节奏',
        description: '你习惯的学习速度，如慢速深入理解每个细节、适中平衡深度与进度、快速抓住重点推进'
      },
      error_patterns: {
        label: '易错点',
        description: '你学习时常犯的错误类型，如概念混淆、计算粗心、逻辑遗漏、语法错误等，帮助AI针对性提醒'
      },
      learning_goals: {
        label: '学习目标',
        description: '你期望达成的学习成果，如通过考试、掌握某项技能、完成项目等，帮助AI规划学习路径'
      },
      interests: {
        label: '兴趣方向',
        description: '你感兴趣的领域和方向，如人工智能、Web开发、数据分析、网络安全等，帮助AI推荐相关资源'
      }
    }
    for (const key of Object.keys(rawDimensions)) {
      if (enrichedDimensions[key]) {
        enrichedDimensions[key] = { ...enrichedDimensions[key], ...rawDimensions[key] }
      } else {
        enrichedDimensions[key] = rawDimensions[key]
      }
    }
    dimensions.value = enrichedDimensions
  } catch (e) {
    console.error('加载画像维度失败:', e)
    ElMessage.error('加载画像维度失败，请刷新重试')
  }
}

const renderRadarChart = () => {
  if (!radarChartRef.value) return

  const data = profile.value.profile_data || {}
  const indicator = [
    { name: '知识基础', max: 5 },
    { name: '认知风格', max: 4 },
    { name: '学习节奏', max: 3 },
    { name: '易错点', max: 5 },
    { name: '学习目标', max: 5 },
    { name: '兴趣方向', max: 5 }
  ]

  const kl = data.knowledge_level
  const klLevel = typeof kl === 'object' ? (kl.level || '') : (kl || '')
  const cs = data.cognitive_style
  const csType = typeof cs === 'object' ? (cs.type || '') : (cs || '')
  const lp = data.learning_pace
  const lpStyle = typeof lp === 'object' ? (lp.style || '') : (lp || '')

  const values = [
    levelMap[klLevel] || 0,
    styleMap[csType] || 0,
    paceMap[lpStyle] || 0,
    Array.isArray(data.error_patterns) ? Math.min(data.error_patterns.length, 5) : 0,
    Array.isArray(data.learning_goals) ? Math.min(data.learning_goals.length, 5) : 0,
    Array.isArray(data.interests) ? Math.min(data.interests.length, 5) : 0
  ]

  initChart({
    radar: {
      indicator,
      shape: 'polygon',
      splitNumber: 5,
      axisName: { color: '#333', fontSize: 13 },
      splitArea: { areaStyle: { color: ['rgba(24,144,255,0.05)', 'rgba(24,144,255,0.1)'] } }
    },
    series: [{
      type: 'radar',
      data: [{
        value: values,
        name: '学习画像',
        areaStyle: { color: 'rgba(24,144,255,0.3)' },
        lineStyle: { color: '#1890FF', width: 2 },
        itemStyle: { color: '#1890FF' }
      }]
    }]
  })
}

const handleSend = async () => {
  const msg = inputMsg.value.trim()
  if (!msg || chatLoading.value) return

  chatMessages.value.push({ role: 'user', content: msg, timestamp: Date.now() })
  inputMsg.value = ''
  chatLoading.value = true
  streamingContent.value = ''
  scrollToBottom()

  const taskId = taskStore.addTask({
    name: `画像分析：${msg.substring(0, 12)}`,
    source: '学习画像',
    message: 'AI 正在分析你的学习画像...'
  })

  try {
    createAbortController()
    const response = await profileChatStream({
      message: msg,
      user_id: userStore.userId,
      session_messages: chatMessages.value
    }, abortController.value.signal)

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let fullContent = ''
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      if (!isComponentActive.value) {
        reader.cancel()
        break
      }
      buffer += decoder.decode(value, { stream: true })
      const parts = buffer.split('\n\n')
      buffer = parts.pop() || ''

      for (const part of parts) {
        if (!part.trim() || !part.startsWith('data:')) continue
        try {
          const data = JSON.parse(part.slice(5).trim())
          if (data.content) {
            fullContent += data.content
            // 流式阶段实时过滤JSON代码块，避免用户看到JSON
            streamingContent.value = stripJsonFromStream(fullContent)
            scrollToBottom()
          }
          if (data.done) {
            // 使用后端返回的干净内容（已去除JSON）
            if (data.replace_content && data.content) {
              fullContent = data.content
            } else {
              fullContent = stripJsonFromStream(fullContent)
            }
            const msgObj = { role: 'assistant', content: fullContent, timestamp: Date.now() }
            if (data.suggested_questions && data.suggested_questions.length > 0) {
              msgObj.suggestions = data.suggested_questions
              msgObj.suggestionType = data.suggestion_type || 'fill'
            }
            chatMessages.value.push(msgObj)
            streamingContent.value = ''
            if (data.profile_data) {
              profile.value.profile_data = data.profile_data
              renderRadarChart()
              ElMessage.success('学习画像已更新')
              taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '画像已更新' })
            } else {
              taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '对话完成' })
            }
            break
          }
        } catch (e) { /* ignore parse errors */ }
      }
    }
  } catch (e) {
    if (e.name !== 'AbortError') {
      chatMessages.value.push({ role: 'assistant', content: '抱歉，发生了错误：' + e.message, timestamp: Date.now() })
      taskStore.updateTask(taskId, { status: 'failed', message: '画像分析失败' })
    } else {
      taskStore.updateTask(taskId, { status: 'failed', message: '生成已取消' })
    }
  } finally {
    if (isComponentActive.value) {
      chatLoading.value = false
      scrollToBottom()
    }
    abortController.value = null
  }
}

const stripJsonFromStream = (content) => {
  // 去掉 ```json ... ``` 代码块
  let result = content.replace(/```json\s*[\s\S]*?```/g, '')
  // 去掉 ``` ... ``` 中以 { 开头的代码块
  result = result.replace(/```\s*\{[\s\S]*?```/g, '')
  // 去掉未闭合的 ```json 开头（流式过程中JSON还没写完）
  result = result.replace(/```json\s*[\s\S]*/g, '')
  result = result.replace(/```\s*\{[\s\S]*/g, '')
  // 清理多余空行
  result = result.replace(/\n{3,}/g, '\n\n')
  return result.trim()
}

const quickSend = (msg) => {
  inputMsg.value = msg
  handleSend()
}

const exportProfile = () => {
  const data = profile.value.profile_data || {}
  const lines = ['# 学习画像导出', '']

  lines.push(`**导出时间**：${new Date().toLocaleString('zh-CN')}`)
  lines.push(`**画像完整度**：${completenessPercent.value}%（${filledDimensionCount.value}/6 维度）`)
  lines.push('')

  const dimLabels = {
    knowledge_level: '知识基础',
    cognitive_style: '认知风格',
    learning_pace: '学习节奏',
    error_patterns: '易错点',
    learning_goals: '学习目标',
    interests: '兴趣方向'
  }

  for (const [key, label] of Object.entries(dimLabels)) {
    const val = getDimensionValue(key)
    const progress = getDimensionProgress(key)
    lines.push(`## ${label}（${progress}%）`)
    lines.push(val === '未设置' ? '> 暂未设置' : `- ${val}`)
    lines.push('')
  }

  const text = lines.join('\n')
  navigator.clipboard.writeText(text).then(() => {
    ElMessage.success('画像已复制到剪贴板')
  }).catch(() => {
    const textarea = document.createElement('textarea')
    textarea.value = text
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    ElMessage.success('画像已复制到剪贴板')
  })
}

watch(chatMessages, (val) => {
  try {
    const toStore = val.length > MAX_STORED_MESSAGES ? val.slice(-MAX_STORED_MESSAGES) : val
    localStorage.setItem(CHAT_STORAGE_KEY, JSON.stringify(toStore))
  } catch (e) { /* ignore */ }
}, { deep: true })

const clearChat = () => {
  abortRequest()
  chatLoading.value = false
  streamingContent.value = ''
  chatMessages.value = []
  localStorage.removeItem(CHAT_STORAGE_KEY)
  ElMessage.success('对话已清空')
}

const regenerateProfile = async () => {
  const messages = chatMessages.value.filter(m => m.role === 'user')
  if (messages.length === 0) {
    ElMessage.warning('请先进行至少一轮对话，再重新生成画像')
    return
  }
  const lastUserMsg = messages[messages.length - 1]
  // 发送请求让AI重新分析完整画像
  const prompt = '请根据我们到目前为止的所有对话记录，重新分析并生成一份完整的学习画像，确保6个维度（知识基础、认知风格、学习节奏、易错点、学习目标、兴趣方向）都包含在内。'
  inputMsg.value = prompt
  await handleSend()
}

const resetProfile = async () => {
  try {
    await ElMessageBox.confirm(
      '重置画像将清除所有画像数据和对话记录，是否继续？',
      '重置画像',
      { confirmButtonText: '确认重置', cancelButtonText: '取消', type: 'warning' }
    )
    abortRequest()
    chatLoading.value = false
    streamingContent.value = ''
    const res = await deleteProfileApi(userStore.userId)
    if (res.code === 1000) {
      chatMessages.value = []
      localStorage.removeItem(CHAT_STORAGE_KEY)
      profile.value = { profile_data: {}, conversation_count: 0 }
      renderRadarChart()
      ElMessage.success('画像已重置')
    } else {
      ElMessage.error(res.message || '重置失败')
    }
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('重置画像失败')
    }
  }
}

onUnmounted(() => {
  // useActiveComponent 已自动处理 isComponentActive 和 abortController
})

onMounted(async () => {
  pageLoading.value = true
  try {
    await Promise.all([loadProfile(), loadDimensions()])
  } catch (e) {
    console.error('加载画像数据失败', e)
  } finally {
    pageLoading.value = false
    await nextTick()
    renderRadarChart()
  }
})
</script>

<style lang="scss" scoped>
.profile-page {
  display: flex;
  height: 100%;
  gap: 16px;
}

.profile-left {
  width: 400px;
  display: flex;
  flex-direction: column;
}

.profile-right {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.profile-card, .chat-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
  flex: 1;
  overflow: hidden;
}

.card-header {
  padding: 16px 20px;
  border-bottom: 1px solid $border-lighter;
  display: flex;
  align-items: center;
  justify-content: space-between;

  h3 {
    font-size: 16px;
    font-weight: 600;
    color: $text-primary;
  }

  .hint {
    font-size: 12px;
    color: $text-secondary;
  }

  .card-header-actions {
    display: flex;
    align-items: center;
    gap: 4px;
  }
}

.completeness-section {
  padding: 12px 20px;
  border-bottom: 1px solid $border-lighter;

  .completeness-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;

    .completeness-label {
      font-size: 13px;
      color: $text-regular;
    }

    .completeness-percent {
      font-size: 14px;
      font-weight: 600;
    }
  }

  .completeness-bar {
    height: 6px;
    background: $border-lighter;
    border-radius: 3px;
    overflow: hidden;

    .completeness-fill {
      height: 100%;
      border-radius: 3px;
      transition: width 0.5s ease, background 0.3s ease;
    }
  }

  .completeness-hint {
    font-size: 11px;
    color: $text-secondary;
    margin-top: 4px;
  }
}

.stats-overview {
  display: flex;
  padding: 12px 20px;
  border-bottom: 1px solid $border-lighter;
  gap: 8px;

  .stat-mini {
    flex: 1;
    text-align: center;

    .stat-mini-value {
      font-size: 22px;
      font-weight: 700;
      color: $theme-blue;
      line-height: 1.2;
    }

    .stat-mini-label {
      font-size: 11px;
      color: $text-secondary;
      margin-top: 2px;
    }
  }
}

.radar-chart-container {
  padding: 16px;

  .radar-chart {
    width: 100%;
    height: 300px;
  }
}

.profile-dimensions {
  padding: 0 20px 20px;
  overflow-y: auto;
  flex: 1;

  .dimension-item {
    padding: 10px 0;
    border-bottom: 1px solid $bg-tertiary;

    &:last-child { border-bottom: none; }

    .dim-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;

      .dim-label {
        font-size: 14px;
        font-weight: 500;
        color: $text-primary;
      }

      .dim-value {
        font-size: 13px;
        color: $theme-blue;
        max-width: 200px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .dim-value-wrap {
        display: flex;
        align-items: center;
        gap: 2px;
      }

      .dim-edit-btn {
        padding: 2px;
      }
    }

    .dim-progress-bar {
      height: 6px;
      background: $border-lighter;
      border-radius: 3px;
      overflow: hidden;
      margin-bottom: 4px;

      .dim-progress-fill {
        height: 100%;
        border-radius: 3px;
        transition: width 0.5s ease, background 0.3s ease;
      }
    }

    .dim-progress-info {
      display: flex;
      align-items: baseline;
      gap: 8px;

      .dim-progress-percent {
        font-size: 11px;
        font-weight: 500;
        flex-shrink: 0;
      }

      .dim-desc {
        font-size: 12px;
        color: $text-secondary;
        line-height: 1.4;
      }
    }
  }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;

  .welcome {
    text-align: center;
    padding: 40px 20px;
    color: $text-regular;

    .welcome-title {
      font-size: 16px;
      font-weight: 600;
      color: $text-primary;
      margin: 12px 0 4px;
    }

    .welcome-subtitle {
      font-size: 14px;
      color: $text-secondary;
      margin-bottom: 20px;
    }

    .welcome-steps {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      margin-bottom: 24px;

      .step-item {
        display: flex;
        align-items: center;
        gap: 8px;
        background: $bg-primary;
        padding: 8px 14px;
        border-radius: 8px;

        .step-num {
          width: 22px;
          height: 22px;
          background: $theme-blue;
          color: #fff;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 12px;
          font-weight: 600;
          flex-shrink: 0;
        }

        .step-text {
          font-size: 13px;
          color: $text-primary;

          strong {
            color: $theme-blue;
          }
        }
      }

      .step-arrow {
        color: $text-placeholder;
        font-size: 16px;
      }
    }

    p { margin: 10px 0; }

    .quick-actions {
      margin-top: 20px;
      display: flex;
      gap: 8px;
      justify-content: center;
      flex-wrap: wrap;

      &.dimension-tips {
        margin-top: 12px;
        padding-top: 12px;
        border-top: 1px dashed $border-dashed;
        align-items: center;

        .tip-label {
          font-size: 12px;
          color: $text-secondary;
          margin-right: 4px;
        }
      }
    }

    .welcome-hint {
      margin-top: 16px;
      font-size: 12px;
      color: $text-placeholder;
    }
  }

  .chat-msg {
    display: flex;
    gap: 10px;
    margin-bottom: 16px;

    &.user { flex-direction: row-reverse; }

    .msg-body {
      max-width: 70%;
      display: flex;
      flex-direction: column;
    }

    .msg-content {
      padding: 10px 14px;
      border-radius: 12px;
      font-size: 14px;
      line-height: 1.6;
      word-break: break-word;

      :deep(pre) {
        background: $code-dark-bg;
        color: $code-dark-text;
        padding: 10px;
        border-radius: 6px;
        overflow-x: auto;
        position: relative;
      }

      :deep(code) {
        background: rgba(0,0,0,0.06);
        padding: 2px 4px;
        border-radius: 3px;
        font-family: Consolas, monospace;
      }

      :deep(pre code) { background: transparent; padding: 0; }

      &.streaming {
        &::after {
          content: '▌';
          animation: blink 1s step-end infinite;
          color: $theme-blue;
        }
      }
    }

    &.user .msg-content {
      background: $theme-blue;
      color: #fff;
      border-radius: 12px 12px 0 12px;
    }

    &.assistant .msg-content {
      background: $bg-primary;
      color: $text-primary;
      border-radius: 12px 12px 12px 0;
    }

    .msg-suggestions {
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-top: 10px;
      width: 100%;

      .suggestions-label {
        font-size: 11px;
        color: $text-secondary;
        margin-bottom: 2px;
        padding-left: 2px;
      }

      .suggestion-btn {
        font-size: 13px;
        padding: 8px 14px;
        border-radius: 10px;
        text-align: left;
        white-space: normal;
        line-height: 1.4;
        transition: all 0.2s;
        background: #f0f7ff;
        border-color: #d4e8ff;
        color: #333;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        width: 100%;

        .suggestion-text {
          flex: 1;
        }

        .suggestion-arrow {
          font-size: 12px;
          color: #bbb;
          transition: all 0.2s;
          flex-shrink: 0;
        }

        &:hover {
          background: #e1f0ff;
          border-color: #1890ff;
          color: #1890ff;

          .suggestion-arrow {
            color: #1890ff;
            transform: translateX(3px);
          }
        }
      }

      // 深入探索类按钮 - 绿色主题
      &.suggestions-deep {
        .suggestion-btn {
          background: #f0f9eb;
          border-color: #d4edda;

          .suggestion-arrow {
            color: #bbb;
          }

          &:hover {
            background: #e1f3d8;
            border-color: #67c23a;
            color: #529b2e;

            .suggestion-arrow {
              color: #67c23a;
              transform: translateX(3px);
            }
          }
        }
      }
    }

    .msg-meta {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 2px;
      padding: 0 4px;

      .msg-time {
        font-size: 11px;
        color: $text-placeholder;
      }

      .msg-copy-code {
        font-size: 11px;
        color: $theme-blue;
        cursor: pointer;
        opacity: 0;
        transition: opacity 0.2s;

        &:hover {
          text-decoration: underline;
        }
      }
    }

    &:hover .msg-meta .msg-copy-code {
      opacity: 1;
    }
  }
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.typing-dots {
  display: flex;
  gap: 4px;
  padding: 8px 0;

  span {
    width: 6px;
    height: 6px;
    background: $theme-blue;
    border-radius: 50%;
    animation: typing 1.4s infinite ease-in-out;

    &:nth-child(1) { animation-delay: -0.32s; }
    &:nth-child(2) { animation-delay: -0.16s; }
  }
}

@keyframes typing {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

.chat-input-area {
  padding: 16px;
  border-top: 1px solid $border-lighter;
}

.msg-source {
  margin-top: 4px;
  opacity: 0.7;
}

@media (max-width: 768px) {
  .profile-page {
    flex-direction: column !important;
    overflow-y: auto;
  }
  .profile-left, .profile-right {
    width: 100% !important;
    min-width: auto !important;
  }

  .profile-left {
    max-height: none;
  }

  .radar-chart-container {
    .radar-chart {
      height: 250px;
    }
  }

  .card-header {
    flex-wrap: wrap;
    gap: 8px;

    .card-header-actions {
      width: 100%;
      flex-wrap: wrap;
      gap: 4px;

      .hint {
        width: 100%;
      }
    }
  }

  .welcome-steps {
    flex-direction: column !important;

    .step-arrow {
      transform: rotate(90deg);
    }
  }

  .chat-messages {
    .chat-msg {
      .msg-body {
        max-width: 85%;
      }
    }
  }

  .profile-dimensions {
    .dimension-item {
      .dim-header {
        flex-direction: column;
        align-items: flex-start;
        gap: 4px;

        .dim-value {
          max-width: 100%;
        }
      }
    }
  }
}
</style>
