<template>
  <div class="home-page">
    <PageSkeleton v-if="pageLoading" :rows="4" />
    <template v-else>
    <div class="left-panel" :class="{ 'panel-hidden': !leftPanelVisible }">
      <div class="panel-header">
        <h3>历史对话</h3>
        <el-button type="primary" size="small" @click="createNewSession">
          <el-icon><Plus /></el-icon>
          新对话
        </el-button>
      </div>
      <div class="session-search" v-if="sessions.length > 5">
        <el-input v-model="sessionSearchQuery" placeholder="搜索会话..." size="small" clearable prefix-icon="Search" />
      </div>
      <div class="panel-content session-list">
        <div v-if="sessions.length === 0" class="empty-sessions">
          <el-icon :size="40" color="#c0c4cc"><ChatDotRound /></el-icon>
          <p class="text-secondary" style="margin:12px 0">暂无历史对话</p>
          <el-button type="primary" size="small" @click="createNewSession">开始新对话</el-button>
          <div class="quick-topics" style="margin-top:12px">
            <span class="text-sm text-placeholder">试试问我：</span>
            <el-tag v-for="topic in ['Python入门', '数据结构', '机器学习']" :key="topic"
              size="small" style="margin:2px;cursor:pointer" @click="inputMessage = topic">
              {{ topic }}
            </el-tag>
          </div>
        </div>
        <div
          v-for="session in filteredSessions"
          :key="session.session_id"
          class="session-item"
          :class="{ active: currentSessionId === session.session_id }"
          @click="loadSession(session.session_id)"
        >
          <div class="session-info">
            <div class="session-title">{{ session.title || '新对话' }}</div>
            <div class="session-time">{{ formatTime(session.update_time) }}</div>
          </div>
          <el-button 
            type="danger" 
            size="small" 
            text 
            @click.stop="handleDeleteSession(session.session_id)"
          >
            <el-icon><Delete /></el-icon>
          </el-button>
        </div>
      </div>
      
      <div class="panel-header" style="margin-top: 1px;">
        <h3>知识库</h3>
        <el-button type="primary" size="small" @click="handleReload">
          <el-icon><Refresh /></el-icon>
        </el-button>
      </div>
      <div class="panel-content">
        <div class="stats-card">
          <div class="stat-item">
            <span class="stat-value">{{ stats.total_chunks }}</span>
            <br>
            <span class="stat-label">文本块</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ rawFiles.length }}</span>
            <br>
            <span class="stat-label">文件数</span>
          </div>
        </div>
        <div class="file-list">
          <div 
            v-for="file in rawFiles" 
            :key="file.name"
            class="file-item"
            @click="handleViewFile(file.name)"
          >
            <el-icon><Document /></el-icon>
            <span class="file-name">{{ file.name }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="center-panel">
      <div class="chat-header">
        <div class="chat-header-left">
          <el-button class="panel-toggle-btn" text @click="leftPanelVisible = !leftPanelVisible" title="切换会话列表">
            <el-icon :size="18"><ChatDotRound /></el-icon>
          </el-button>
          <h3>智能对话</h3>
        </div>
        <div class="header-actions">
          <el-tag size="small" type="info" effect="plain">
            {{ getModelLabel(currentModel) }}
          </el-tag>
          <el-switch v-model="useRag" active-text="RAG" inactive-text="直问" />
          <el-switch v-model="useTutor" active-text="辅导" inactive-text="普通" style="margin-left:8px" />
          <el-button class="panel-toggle-btn" text @click="rightPanelVisible = !rightPanelVisible" title="切换相关内容">
            <el-icon :size="18"><Document /></el-icon>
          </el-button>
        </div>
      </div>
      
      <div class="chat-messages" ref="messagesRef">
        <div v-if="messages.length === 0" class="welcome-message">
          <div class="welcome-avatar">
            <el-avatar :size="64" class="bg-theme-blue">
              <el-icon :size="32"><Monitor /></el-icon>
            </el-avatar>
          </div>
          <div class="welcome-content" v-html="sanitize(formatMessage(welcomeMessage))"></div>
        </div>
        
        <div 
          v-for="(msg, index) in messages" 
          :key="index"
          class="message-item"
          :class="msg.role"
        >
          <div class="message-avatar">
            <el-avatar v-if="msg.role === 'user'" :size="32">
              <el-icon><User /></el-icon>
            </el-avatar>
            <el-avatar v-else :size="32" class="bg-theme-blue">
              <el-icon><Monitor /></el-icon>
            </el-avatar>
          </div>
          <div class="message-content">
            <div v-if="msg.fileInfo" class="message-file-card" @click="handleDownloadFile(msg.fileInfo)">
              <div class="file-card-header">
                <el-icon class="file-icon"><Document /></el-icon>
                <span class="file-name">{{ msg.fileInfo.name || msg.fileInfo.file_name }}</span>
              </div>
              <div class="file-card-meta">
                <span class="file-type">{{ getFileTypeLabel(msg.fileInfo.type || msg.fileInfo.file_type) }}</span>
                <span v-if="msg.fileInfo.size || msg.fileInfo.file_size" class="file-size">{{ formatSize(msg.fileInfo.size || msg.fileInfo.file_size) }}</span>
              </div>
            </div>
            <div class="message-text" :class="{ 'error-text': msg.error }" v-html="sanitize(formatMessage(msg.content))"></div>
            <div v-if="msg.model" class="message-meta">
              <el-tag size="small" type="info">{{ msg.model }}</el-tag>
              <el-tag v-if="msg.fallback" size="small" type="warning">降级</el-tag>
            </div>
            <div v-if="msg.role === 'assistant'" class="message-actions">
              <el-button v-if="!msg.error" type="primary" size="small" text @click="copyMessage(msg.content)">
                <el-icon><CopyDocument /></el-icon>
                复制
              </el-button>
              <el-button type="primary" size="small" text @click="regenerateMessage(msg)">
                <el-icon><RefreshRight /></el-icon>
                重新生成
              </el-button>
            </div>
          </div>
        </div>
        
        <div v-if="loading" class="message-item assistant">
          <div class="message-avatar">
            <el-avatar :size="32" class="bg-theme-blue">
              <el-icon><Monitor /></el-icon>
            </el-avatar>
          </div>
          <div class="message-content">
            <div class="message-text" v-html="sanitize(formatMessage(streamingContent))"></div>
            <div v-if="!streamingContent" class="typing-indicator">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="chat-input">
        <div v-if="uploadedFile" class="uploaded-file-card">
          <div class="file-card-header">
            <el-icon class="file-icon"><Document /></el-icon>
            <span class="file-name">{{ uploadedFile.name }}</span>
            <el-button type="danger" size="small" text @click="clearUploadedFile" class="close-btn">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>
          <div class="file-card-meta">
            <span class="file-type">{{ getFileTypeLabel(uploadedFile.type) }}</span>
            <span v-if="uploadedFile.size" class="file-size">{{ formatSize(uploadedFile.size) }}</span>
          </div>
        </div>
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          :placeholder="uploadedFile ? '文件已上传，请输入您的问题...' : '请上传文件或输入问题... (Ctrl+Enter 发送)'"
          @keydown.enter.ctrl="handleSend"
        />
        <div class="input-actions">
          <div class="left-actions">
            <el-upload
              :show-file-list="false"
              :before-upload="handleFileUpload"
              accept=".txt,.docx,.pdf,.png,.jpg,.jpeg,.bmp,.mp4,.avi,.mov"
            >
              <el-button type="default" size="small" title="上传文件">
                <el-icon><Paperclip /></el-icon>
              </el-button>
            </el-upload>
            <el-button 
              type="default" 
              size="small" 
              :type="isRecording ? 'danger' : 'default'"
              @click="toggleRecording"
              title="语音输入"
            >
              <el-icon><Microphone /></el-icon>
              {{ isRecording ? '停止' : '' }}
            </el-button>
            <span class="tip">Ctrl+Enter 发送</span>
          </div>
          <el-button type="primary" @click="handleSend" :loading="loading">
            <el-icon><Position /></el-icon>
            发送
          </el-button>
        </div>
      </div>
    </div>
    
    <div class="right-panel" :class="{ 'panel-hidden': !rightPanelVisible }">
      <div class="panel-header">
        <h3>相关内容</h3>
      </div>
      <div class="panel-content">
        <div v-if="ragResults.length === 0" class="empty-tip-small">
          <p>开启RAG后，相关知识会显示在这里</p>
        </div>
        <div v-else class="rag-results">
          <div 
            v-for="(item, index) in ragResults" 
            :key="index"
            class="rag-item clickable"
            @click="handleViewRagItem(item)"
          >
            <div class="rag-source">
              <el-icon><Document /></el-icon>
              {{ item.source }}
            </div>
            <div class="rag-content">{{ item.content.slice(0, 200) }}...</div>
            <div class="rag-score">相关度: {{ formatRelevance(item.score) }}</div>
          </div>
        </div>
      </div>
    </div>
    
    <el-dialog 
      v-model="fileDialogVisible" 
      :title="currentFileName"
      width="700px"
      destroy-on-close
    >
      <div class="file-content-viewer">
        <el-scrollbar max-height="500px">
          <pre>{{ fileContent }}</pre>
        </el-scrollbar>
      </div>
    </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import PageSkeleton from '@/components/PageSkeleton.vue'
import {
  sendStreamMessage, getWelcome, getSessions,
  deleteSession, getHistory, getLatestSession, uploadFile, createSession
} from '@/api/chat'
import { tutorAskStream, getMultimodalNotifications } from '@/api/agents'
import { getKnowledgeStats, getRawFiles, searchKnowledge, getKnowledgeFileContent } from '@/api/knowledge'
import { useAppStore } from '@/stores/app'
import { useUserStore } from '@/stores/user'
import { useTaskStore } from '@/stores/task'
import { useActiveComponent } from '@/composables/useActiveComponent'
import { marked } from 'marked'
import { sanitize } from '@/utils/sanitize'
import { formatRelevance, formatTime, formatSize } from '@/utils/format'

const appStore = useAppStore()
const userStore = useUserStore()
const taskStore = useTaskStore()
const route = useRoute()
const { isActive: isComponentActive, abortController, createAbortController, abort: abortRequest } = useActiveComponent()

const pageLoading = ref(true)
const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const messagesRef = ref(null)
const currentSessionId = ref('')
const currentModel = computed(() => appStore.modelStatus.current_model || 'qwen')
const useRag = ref(true)
const useTutor = ref(true)
const stats = ref({ total_chunks: 0 })
const rawFiles = ref([])
const ragResults = ref([])
const sessions = ref([])
const welcomeMessage = ref('你好！我是你的AI学习辅导助手。遇到任何学习问题都可以问我，我会用引导式教学帮你理解知识，而不是直接给答案。试试问我一个学习问题吧！')
const streamingContent = ref('')
const fileDialogVisible = ref(false)
const currentFileName = ref('')
const fileContent = ref('')
const uploadedFile = ref(null)
const uploadedFileContent = ref('')
const isRecording = ref(false)
const recognition = ref(null)
const leftPanelVisible = ref(true)
const rightPanelVisible = ref(true)
const isMobile = ref(false)
const sessionSearchQuery = ref('')
let multimodalTimer = null

// 会话搜索过滤
const filteredSessions = computed(() => {
  if (!sessionSearchQuery.value) return sessions.value
  const q = sessionSearchQuery.value.toLowerCase()
  return sessions.value.filter(s =>
    (s.title || '').toLowerCase().includes(q)
  )
})

// 多模态资源通知轮询
const checkMultimodalNotifications = async () => {
  try {
    const res = await getMultimodalNotifications()
    if (res.code === 1000 && res.data?.notifications?.length) {
      for (const notif of res.data.notifications) {
        const iconMap = { mindmap: '🗺️', video: '🎬', code: '💻' }
        const icon = iconMap[notif.type] || '📄'
        ElMessage({
          message: `${icon} 配套资源已生成：${notif.title}，前往资源中心查看`,
          type: 'success',
          duration: 6000,
          showClose: true
        })
      }
    }
  } catch {
    // 静默失败
  }
}

const checkMobile = () => {
  isMobile.value = window.innerWidth <= 768
  if (isMobile.value) {
    leftPanelVisible.value = false
    rightPanelVisible.value = false
  } else {
    leftPanelVisible.value = true
    rightPanelVisible.value = true
  }
}

const modelStatus = computed(() => appStore.modelStatus)

const getModelLabel = (model) => {
  const labels = { qwen: '千问', ollama: 'Ollama', doubao: '豆包', deepseek: 'DeepSeek', spark: '星火' }
  return labels[model] || model
}

const formatMessage = (content) => {
  if (!content) return ''
  return marked.parse(content)
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

const loadWelcome = async () => {
  try {
    const res = await getWelcome()
    welcomeMessage.value = res.data.welcome_message
  } catch (e) {
    welcomeMessage.value = '同学你好！我是你的AI学习辅导助手，遇到任何学习问题都可以问我，我会用引导式教学帮你理解知识。试试问我一个学习问题吧！'
  }
}

const loadSessions = async () => {
  try {
    const res = await getSessions()
    sessions.value = res.data.sessions || []
  } catch (e) {
    console.error('加载会话列表失败', e)
  }
}

const restoreLastSession = async () => {
  try {
    const res = await getLatestSession()
    if (res.data.session) {
      currentSessionId.value = res.data.session.session_id
      await loadSession(currentSessionId.value)
    } else {
      await createNewSession()
    }
  } catch (e) {
    currentSessionId.value = 'session_' + Date.now()
  }
}

const createNewSession = async () => {
  messages.value = []
  streamingContent.value = ''
  ragResults.value = []
  uploadedFile.value = null
  uploadedFileContent.value = ''
  localStorage.removeItem('ragResults')
  try {
    const res = await createSession()
    currentSessionId.value = res.data.session_id
    await loadSessions()
  } catch (e) {
    currentSessionId.value = 'session_' + Date.now()
  }
}

const loadSession = async (sessionId) => {
  try {
    currentSessionId.value = sessionId
    const res = await getHistory(sessionId)
    messages.value = (res.data.messages || []).map(msg => ({
      role: msg.role,
      content: msg.content,
      model: msg.model,
      fileInfo: msg.fileInfo || (msg.file_name ? {
        name: msg.file_name,
        type: msg.file_type,
        size: msg.file_size,
        savedFilename: msg.file_id
      } : null)
    }))
    streamingContent.value = ''
    uploadedFile.value = null
    uploadedFileContent.value = ''
    
    const savedRag = localStorage.getItem('ragResults_' + sessionId)
    if (savedRag) {
      try {
        ragResults.value = JSON.parse(savedRag)
      } catch {
        ragResults.value = []
      }
    } else {
      ragResults.value = []
    }
    
    scrollToBottom()
  } catch (e) {
    console.error('加载历史对话失败', e)
  }
}

const handleDeleteSession = async (sessionId) => {
  try {
    await ElMessageBox.confirm('确定要删除这个对话吗？', '提示', {
      type: 'warning'
    })
    await deleteSession(sessionId)
    sessions.value = sessions.value.filter(s => s.session_id !== sessionId)
    localStorage.removeItem('ragResults_' + sessionId)
    if (currentSessionId.value === sessionId) {
      await createNewSession()
    }
    ElMessage.success('删除成功')
  } catch (e) {
    if (e !== 'cancel') {
      console.error('删除对话失败', e)
    }
  }
}

const handleFileUpload = async (file) => {
  const loadingMsg = ElMessage({
    message: '正在解析文件，请稍候...',
    type: 'info',
    duration: 0,
    showClose: true
  })
  
  try {
    const res = await uploadFile(file)
    loadingMsg.close()
    
    if (res.code === 1000) {
      uploadedFile.value = { 
        name: file.name, 
        type: res.data.file_type,
        size: res.data.file_size,
        savedFilename: res.data.saved_filename
      }
      uploadedFileContent.value = res.data.content
      
      ElMessage({
        message: `文件 "${file.name}" 解析成功！可以开始提问了`,
        type: 'success',
        duration: 3000,
        showClose: true
      })
    } else {
      ElMessage({
        message: `❌ 文件解析失败: ${res.message || '未知错误'}`,
        type: 'error',
        duration: 5000,
        showClose: true
      })
    }
  } catch (e) {
    loadingMsg.close()
    ElMessage({
      message: `❌ 文件上传失败: ${e.message}`,
      type: 'error',
      duration: 5000,
      showClose: true
    })
  }
  return false
}

const handleDownloadFile = (fileInfo) => {
  const savedFilename = fileInfo.savedFilename || fileInfo.file_id
  if (savedFilename) {
    const url = `/api/chat/file/${savedFilename}`
    window.open(url, '_blank')
  } else {
    ElMessage.warning('文件链接不可用')
  }
}

const getFileTypeLabel = (type) => {
  if (!type) return '文件'
  const typeMap = {
    'txt': '文本文件',
    'docx': 'Word文档',
    'pdf': 'PDF文档',
    'png': 'PNG图片',
    'jpg': 'JPG图片',
    'jpeg': 'JPEG图片',
    'bmp': 'BMP图片',
    'mp4': 'MP4视频',
    'avi': 'AVI视频',
    'mov': 'MOV视频'
  }
  return typeMap[type.toLowerCase()] || type
}

const clearUploadedFile = () => {
  uploadedFile.value = null
  uploadedFileContent.value = ''
}

const toggleRecording = () => {
  if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
    ElMessage.warning('您的浏览器不支持语音识别，请使用Chrome浏览器')
    return
  }
  
  if (isRecording.value) {
    stopRecording()
  } else {
    startRecording()
  }
}

const startRecording = () => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
  recognition.value = new SpeechRecognition()
  recognition.value.lang = 'zh-CN'
  recognition.value.continuous = true
  recognition.value.interimResults = true
  
  recognition.value.onstart = () => {
    isRecording.value = true
    ElMessage.info('开始录音，请说话... 点击停止按钮结束')
  }
  
  recognition.value.onresult = (event) => {
    let interimTranscript = ''
    let finalTranscript = ''
    
    for (let i = event.resultIndex; i < event.results.length; ++i) {
      const transcript = event.results[i][0].transcript
      if (event.results[i].isFinal) {
        finalTranscript += transcript
      } else {
        interimTranscript += transcript
      }
    }
    
    if (finalTranscript) {
      inputMessage.value += finalTranscript
    }
  }
  
  recognition.value.onerror = (event) => {
    console.error('语音识别错误:', event.error)
    if (event.error !== 'no-speech') {
      ElMessage.error('语音识别错误: ' + event.error)
    }
  }
  
  recognition.value.onend = () => {
    if (isRecording.value) {
      try {
        recognition.value.start()
      } catch (e) {
        isRecording.value = false
      }
    }
  }
  
  recognition.value.start()
}

const stopRecording = () => {
  isRecording.value = false
  if (recognition.value) {
    recognition.value.stop()
  }
  ElMessage.success('录音结束')
}

const copyMessage = async (content) => {
  try {
    await navigator.clipboard.writeText(content)
    ElMessage.success('已复制到剪贴板')
  } catch (e) {
    ElMessage.error('复制失败')
  }
}

const regenerateMessage = (msg) => {
  const msgIndex = messages.value.indexOf(msg)
  if (msgIndex <= 0) {
    ElMessage.warning('无法重新生成：找不到对应的问题')
    return
  }

  // 找到该AI回复对应的用户消息（向前查找最近的一条 user 消息）
  let userMsgIndex = -1
  let userMsg = null
  for (let i = msgIndex - 1; i >= 0; i--) {
    if (messages.value[i].role === 'user') {
      userMsgIndex = i
      userMsg = messages.value[i]
      break
    }
  }

  if (!userMsg) {
    ElMessage.warning('无法重新生成：找不到对应的问题')
    return
  }

  // 删除当前AI回复（包括错误消息）
  messages.value.splice(msgIndex, 1)
  // 删除用户消息（handleSend会重新添加）
  messages.value.splice(userMsgIndex, 1)
  // 用原问题重新发送
  inputMessage.value = userMsg.content
  // 自动发送
  nextTick(() => handleSend())
}

const handleSend = async () => {
  if (!inputMessage.value.trim() && !uploadedFileContent.value) {
    ElMessage.warning('请输入内容或上传文件')
    return
  }
  
  const userMessage = inputMessage.value.trim()
  const displayMessage = userMessage || '请帮我分析这个文件'
  const fileInfo = uploadedFile.value ? { 
    file_id: uploadedFile.value.savedFilename || '',
    file_name: uploadedFile.value.name,
    file_type: uploadedFile.value.type,
    file_size: uploadedFile.value.size
  } : null
  const fileContext = uploadedFileContent.value
  
  messages.value.push({ 
    role: 'user', 
    content: displayMessage,
    fileInfo
  })
  
  inputMessage.value = ''
  uploadedFile.value = null
  uploadedFileContent.value = ''
  createAbortController()
  loading.value = true
  streamingContent.value = ''
  ragResults.value = []
  scrollToBottom()

  const taskId = taskStore.addTask({
    name: `AI对话：${displayMessage.substring(0, 12)}`,
    source: '智能辅导',
    message: 'AI 正在思考中...'
  })
  
  try {
    if (useRag.value && (displayMessage || fileContext)) {
      const searchText = fileContext || displayMessage
      const searchRes = await searchKnowledge(searchText)
      const rawResults = searchRes.data.results || []
      // 按文件名去重，同一文件只保留相关度最高的一条
      const seen = new Map()
      for (const item of rawResults) {
        const fileName = item.file_name || item.source.replace(/ \(chunk \d+\/\d+\)$/, '')
        if (!seen.has(fileName) || item.score > seen.get(fileName).score) {
          seen.set(fileName, item)
        }
      }
      ragResults.value = Array.from(seen.values())
      localStorage.setItem('ragResults_' + currentSessionId.value, JSON.stringify(ragResults.value))
    }
    
    const response = useTutor.value
      ? await tutorAskStream({
          user_id: userStore.userId,
          question: displayMessage,
          use_rag: useRag.value,
          model: currentModel.value,
          session_id: currentSessionId.value
        }, abortController.value.signal)
      : await sendStreamMessage({
          message: displayMessage,
          session_id: currentSessionId.value,
          use_rag: useRag.value,
          model: currentModel.value,
          file_context: fileContext,
          file_info: fileInfo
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
        if (!part.trim()) continue
        
        if (part.startsWith('event: error')) {
          const dataLine = part.split('\n').find(l => l.startsWith('data:'))
          if (dataLine) {
            try {
              const data = JSON.parse(dataLine.slice(5).trim())
              messages.value.push({
                role: 'assistant',
                content: '⚠️ ' + (data.error || '模型调用失败，请稍后重试'),
                error: true,
                model: currentModel.value
              })
              streamingContent.value = ''
            } catch (e) {
              console.error('解析错误事件失败:', e)
            }
          }
          continue
        }
        
        if (part.startsWith('data:')) {
          try {
            const dataStr = part.slice(5).trim()
            if (!dataStr || dataStr === '[DONE]') continue
            
            const data = JSON.parse(dataStr)
            
            if (data.content) {
              fullContent += data.content
              streamingContent.value = fullContent
              scrollToBottom()
            }
            
            if (data.done) {
              currentSessionId.value = data.session_id
              messages.value.push({
                role: 'assistant',
                content: fullContent,
                model: data.model
              })
              streamingContent.value = ''
              loadSessions()
              taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: 'AI回复完成' })
              break
            }
            
            if (data.error) {
              messages.value.push({
                role: 'assistant',
                content: '⚠️ ' + data.error,
                error: true,
                model: currentModel.value
              })
              taskStore.updateTask(taskId, { status: 'failed', message: '生成失败' })
            }
          } catch (e) {
            console.error('解析SSE数据失败:', e, part)
          }
        }
      }
    }
    
    uploadedFile.value = null
    uploadedFileContent.value = ''
  } catch (e) {
    // 用户主动取消或组件已不活跃，不显示错误消息
    if (e.name === 'AbortError' || !isComponentActive.value) {
      streamingContent.value = ''
      taskStore.updateTask(taskId, { status: 'failed', message: '对话已取消' })
    } else if (streamingContent.value) {
      // 流式传输中断，保留已生成的部分内容并添加错误提示
      messages.value.push({
        role: 'assistant',
        content: streamingContent.value + '\n\n⚠️ 回复中断，请点击"重新生成"重试',
        error: true,
        model: currentModel.value
      })
      streamingContent.value = ''
    } else {
      // 回复生成失败，标记为可重新生成
      messages.value.push({
        role: 'assistant',
        content: '⚠️ 回复生成失败，请点击"重新生成"重试',
        error: true,
        model: currentModel.value
      })
      ElMessage.error('回复生成失败，请重试')
    }
    taskStore.updateTask(taskId, { status: 'failed', message: 'AI回复失败' })
  } finally {
    if (isComponentActive.value) {
      loading.value = false
      scrollToBottom()
    }
    abortController.value = null
  }
}

const handleReload = async () => {
  await loadData()
  ElMessage.success('数据已刷新')
}

const loadData = async () => {
  try {
    const [statsRes, filesRes] = await Promise.all([
      getKnowledgeStats(),
      getRawFiles()
    ])
    stats.value = statsRes.data
    rawFiles.value = filesRes.data.files || []
  } catch (e) {
    console.error('加载数据失败', e)
  }
}

const handleViewFile = async (filename) => {
  try {
    currentFileName.value = filename
    fileContent.value = '加载中...'
    fileDialogVisible.value = true
    
    const res = await getKnowledgeFileContent(filename)
    fileContent.value = res.data.content || '文件内容为空'
  } catch (e) {
    fileContent.value = '加载失败: ' + e.message
  }
}

const handleViewRagItem = async (item) => {
  const fileName = item.file_name || item.source.replace(/ \(chunk \d+\/\d+\)$/, '')
  await handleViewFile(fileName)
}

onMounted(async () => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  pageLoading.value = true
  try {
    await Promise.all([loadWelcome(), loadSessions(), loadData(), restoreLastSession()])
  } catch (e) {
    console.error('加载辅导数据失败', e)
  } finally {
    pageLoading.value = false
  }
  // 从仪表盘快速提问跳转
  if (route.query.q) {
    inputMessage.value = route.query.q
    nextTick(() => handleSend())
  }
  // 多模态资源通知轮询
  multimodalTimer = setInterval(checkMultimodalNotifications, 15000)
})

onUnmounted(() => {
  // useActiveComponent 已自动处理 isComponentActive 和 abortController
  if (recognition.value) {
    recognition.value.stop()
  }
  window.removeEventListener('resize', checkMobile)
  if (multimodalTimer) {
    clearInterval(multimodalTimer)
    multimodalTimer = null
  }
})
</script>

<style lang="scss" scoped>
.home-page {
  display: flex;
  height: 100%;
  gap: 1px;
  background: $border-color;
}

.left-panel, .right-panel {
  width: 280px;
  background: #fff;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease, opacity 0.3s ease;
  overflow: hidden;

  &.panel-hidden {
    width: 0;
    opacity: 0;
    pointer-events: none;
  }
}

.center-panel {
  flex: 1;
  background: #fff;
  display: flex;
  flex-direction: column;
  min-width: 600px;
}

.panel-header {
  height: 50px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid $border-color;
  
  h3 {
    font-size: 16px;
    font-weight: 500;
    color: $text-primary;
  }
}

.panel-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.session-list {
  max-height: 200px;
  border-bottom: 1px solid $border-color;
}

.session-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  border-radius: 6px;
  cursor: pointer;
  margin-bottom: 4px;
  
  &:hover {
    background: $bg-primary;
  }
  
  &.active {
    background: rgba(24, 144, 255, 0.1);
    
    .session-title {
      color: $primary-color;
    }
  }
  
  .session-info {
    flex: 1;
    overflow: hidden;
    
    .session-title {
      font-size: 14px;
      color: $text-primary;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    
    .session-time {
      font-size: 12px;
      color: $text-secondary;
      margin-top: 2px;
    }
  }
}

.stats-card {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
  
  .stat-item {
    flex: 1;
    background: $bg-primary;
    border-radius: 8px;
    padding: 12px;
    text-align: center;
    
    .stat-value {
      font-size: 24px;
      font-weight: 600;
      color: $primary-color;
    }
    
    .stat-label {
      font-size: 12px;
      color: $text-secondary;
    }
  }
}

.file-list {
  .file-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 12px;
    border-radius: 6px;
    cursor: pointer;
    margin-bottom: 4px;
    
    &:hover {
      background: $bg-primary;
      color: $primary-color;
    }
    
    .file-name {
      font-size: 13px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}

.chat-header {
  height: 50px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid $border-color;

  .chat-header-left {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  h3 {
    font-size: 16px;
    font-weight: 500;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .panel-toggle-btn {
    display: none;
  }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  
  .welcome-message {
    text-align: center;
    padding: 40px 20px;
    
    .welcome-avatar {
      margin-bottom: 20px;
    }
    
    .welcome-content {
      text-align: left;
      max-width: 600px;
      margin: 0 auto;
      background: $bg-primary;
      border-radius: 12px;
      padding: 20px;
      line-height: 1.8;
      
      :deep(p) {
        margin: 8px 0;
      }
      
      :deep(ul) {
        margin: 12px 0;
        padding-left: 20px;
      }
      
      :deep(li) {
        margin: 6px 0;
      }
    }
  }
  
  .message-item {
    display: flex;
    gap: 12px;
    margin-bottom: 20px;
    
    &.user {
      flex-direction: row-reverse;
      
      .message-content {
        background: $primary-color;
        color: #fff;
        border-radius: 12px 12px 0 12px;
      }
    }
    
    &.assistant {
      .message-content {
        background: $bg-primary;
        border-radius: 12px 12px 12px 0;
      }
    }
    
    .message-content {
      max-width: 70%;
      padding: 12px 16px;
      
      .message-file-card {
        background: rgba(255, 255, 255, 0.15);
        border-radius: 8px;
        padding: 10px 12px;
        margin-bottom: 10px;
        cursor: pointer;
        transition: all 0.2s ease;
        border: 1px solid rgba(255, 255, 255, 0.2);
        
        &:hover {
          background: rgba(255, 255, 255, 0.25);
          transform: translateY(-1px);
        }
        
        .file-card-header {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 6px;
          
          .file-icon {
            font-size: 18px;
            color: rgba(255, 255, 255, 0.9);
          }
          
          .file-name {
            font-size: 14px;
            font-weight: 500;
            color: #fff;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            max-width: 300px;
          }
        }
        
        .file-card-meta {
          display: flex;
          align-items: center;
          gap: 12px;
          font-size: 12px;
          color: rgba(255, 255, 255, 0.7);
          
          .file-type {
            padding: 2px 6px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 4px;
          }
        }
      }
      
      .message-file {
        margin-bottom: 8px;
      }
      
      .message-text {
        line-height: 1.6;
        word-break: break-word;

        &.error-text {
          color: #f56c6c;
        }

        :deep(pre) {
          background: $code-dark-bg;
          color: $code-dark-text;
          padding: 12px;
          border-radius: 6px;
          overflow-x: auto;
          margin: 8px 0;
        }

        :deep(code) {
          background: rgba(0,0,0,0.1);
          padding: 2px 6px;
          border-radius: 4px;
          font-family: 'Consolas', monospace;
        }

        :deep(pre code) {
          background: transparent;
          padding: 0;
        }

        /* 多模态资源链接卡片 */
        :deep(hr) {
          border: none;
          border-top: 1px dashed #d9ecff;
          margin: 12px 0;
        }

        :deep(a[href*="/resources"]) {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          padding: 8px 14px;
          margin: 4px 2px;
          background: linear-gradient(135deg, #ecf5ff, #f0f9ff);
          border: 1px solid #d9ecff;
          border-radius: 8px;
          color: #409eff;
          text-decoration: none;
          font-weight: 500;
          font-size: 13px;
          transition: all 0.25s;

          &:hover {
            background: linear-gradient(135deg, #d9ecff, #e1f0ff);
            border-color: #b3d8ff;
            transform: translateY(-1px);
            box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
          }
        }

        :deep(blockquote) {
          margin: 8px 0;
          padding: 6px 12px;
          border-left: 3px solid #409eff;
          background: #f4f7ff;
          border-radius: 0 6px 6px 0;
          color: #606266;
          font-size: 13px;
        }
      }
      
      .message-meta {
        margin-top: 8px;
        display: flex;
        gap: 4px;
      }
      
      .message-actions {
        margin-top: 8px;
        text-align: right;
      }
    }
  }
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 0;
  
  span {
    width: 8px;
    height: 8px;
    background: $primary-color;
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

.chat-input {
  padding: 16px;
  border-top: 1px solid $border-color;
  
  .uploaded-file-card {
    background: linear-gradient(135deg, #f0f7ff 0%, #e6f4ff 100%);
    border: 1px solid #91caff;
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 12px;
    
    .file-card-header {
      display: flex;
      align-items: center;
      gap: 8px;
      
      .file-icon {
        font-size: 18px;
        color: $primary-color;
      }
      
      .file-name {
        flex: 1;
        font-size: 14px;
        font-weight: 500;
        color: $text-primary;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      
      .close-btn {
        padding: 4px;
      }
    }
    
    .file-card-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-top: 6px;
      margin-left: 26px;
      font-size: 12px;
      color: $text-secondary;
      
      .file-type {
        padding: 2px 8px;
        background: rgba(24, 144, 255, 0.1);
        color: $primary-color;
        border-radius: 4px;
      }
    }
  }
  
  .input-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 8px;
    
    .left-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    
    .tip {
      font-size: 12px;
      color: $text-secondary;
    }
  }
}

.empty-sessions {
  text-align: center;
  padding: 20px 12px;
}

.empty-tip-small {
  text-align: center;
  color: $text-secondary;
  font-size: 13px;
  padding: 20px;
}

.rag-results {
  .rag-item {
    background: $bg-primary;
    border-radius: 8px;
    padding: 12px;
    margin-bottom: 12px;
    
    &.clickable {
      cursor: pointer;
      transition: all 0.2s;
      
      &:hover {
        background: rgba(24, 144, 255, 0.1);
        transform: translateY(-1px);
      }
    }
    
    .rag-source {
      font-size: 12px;
      color: $primary-color;
      margin-bottom: 4px;
      display: flex;
      align-items: center;
      gap: 4px;
      font-weight: 500;
    }
    
    .rag-content {
      font-size: 13px;
      color: $text-secondary;
      line-height: 1.5;
    }
    
    .rag-score {
      font-size: 11px;
      color: $text-secondary;
      margin-top: 6px;
      text-align: right;
    }
  }
}

.file-content-viewer {
  background: $bg-primary;
  border-radius: 8px;
  padding: 16px;

  pre {
    margin: 0;
    white-space: pre-wrap;
    word-wrap: break-word;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 13px;
    line-height: 1.6;
    color: $text-primary;
  }
}

@media (max-width: 768px) {
  .home-page {
    flex-direction: column;
  }

  .left-panel, .right-panel {
    width: 100%;
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    z-index: 500;
    box-shadow: 4px 0 16px rgba(0,0,0,0.15);

    &.panel-hidden {
      transform: translateX(-100%);
      width: 280px;
      opacity: 0;
      pointer-events: none;
    }
  }

  .right-panel {
    left: auto;
    right: 0;

    &.panel-hidden {
      transform: translateX(100%);
    }
  }

  .center-panel {
    min-width: auto;
    width: 100%;
  }

  .chat-header {
    .panel-toggle-btn {
      display: inline-flex;
    }

    .header-actions {
      gap: 6px;

      .el-select {
        width: 100px !important;
      }

      .el-switch {
        :deep(.el-switch__label) {
          display: none;
        }
      }
    }
  }

  .chat-messages {
    .message-item {
      .message-content {
        max-width: 85%;
      }
    }
  }

  .chat-input {
    .input-actions {
      flex-wrap: wrap;
      gap: 8px;

      .left-actions {
        .tip {
          display: none;
        }
      }
    }
  }
}
</style>
