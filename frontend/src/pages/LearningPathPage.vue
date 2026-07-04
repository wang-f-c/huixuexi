<template>
  <div class="path-page">
    <PageSkeleton v-if="pageLoading" :rows="4" />
    <template v-else>
    <div class="path-header">
      <h3>学习路径</h3>
      <div class="header-actions">
        <el-input v-model="topicInput" placeholder="输入课程主题，如：Java基础" style="width: 240px" size="default" />
        <el-button type="primary" @click="handleGeneratePath" :loading="generating">
          <el-icon><MagicStick /></el-icon>
          生成学习路径
        </el-button>
      </div>
    </div>

    <div class="path-content">
      <div v-if="paths.length === 0 && !generating" class="empty-state">
        <el-empty description="还没有学习路径，输入课程主题生成一条吧">
          <template #image>
            <el-icon :size="64" color="#d9d9d9"><Guide /></el-icon>
          </template>
        </el-empty>
      </div>

      <div v-else class="paths-container">
        <div v-for="path in paths" :key="path.id" class="path-card">
          <div class="path-info">
            <div class="path-title">
              <el-icon><Flag /></el-icon>
              {{ path.path_name }}
              <el-button size="small" :type="expandedPath === path.id ? 'info' : 'primary'" plain @click="togglePath(path.id)" class="path-toggle-btn">
                {{ expandedPath === path.id ? '收起' : '查看详情' }}
              </el-button>
            </div>
            <div class="path-meta">
              <el-tag size="small" type="info">{{ path.total_nodes }} 个步骤</el-tag>
              <el-tag size="small" :type="path.status === 'completed' ? 'success' : path.status === 'active' ? 'primary' : 'warning'">
                {{ path.status === 'completed' ? '已完成' : path.status === 'active' ? '进行中' : '已暂停' }}
              </el-tag>
              <span class="path-time">{{ formatTime(path.create_time) }}</span>
            </div>
            <div v-if="path.description" class="path-desc">{{ path.description }}</div>
            <div class="path-progress">
              <el-progress
                :percentage="getPathProgress(path)"
                :stroke-width="8"
                :format="() => getPathProgressLabel(path)"
              />
            </div>
            <div v-if="expandedPath !== path.id && path.previewNodes && path.previewNodes.length > 0" class="path-preview-nodes">
              <div v-for="(node, i) in path.previewNodes.slice(0, 3)" :key="i" class="preview-node-item">
                <div class="preview-node-dot" :class="node.status"></div>
                <span class="preview-node-name">{{ node.title }}</span>
              </div>
              <span v-if="path.total_nodes > 3" class="preview-more">+{{ path.total_nodes - 3 }}更多</span>
            </div>
          </div>

          <div v-if="expandedPath === path.id" class="path-nodes">
            <div v-if="nodes.length === 0" class="loading-nodes">
              <el-skeleton :rows="3" animated />
            </div>
            <div v-else>
              <div class="nodes-toolbar">
                <div class="view-switcher">
                  <el-button :type="!showDagView ? 'primary' : ''" size="small" round @click="showDagView = false">
                    <el-icon><List /></el-icon>
                    时间线
                  </el-button>
                  <el-button :type="showDagView ? 'primary' : ''" size="small" round @click="showDagView = true">
                    <el-icon><Share /></el-icon>
                    流程图
                  </el-button>
                </div>
                <span class="total-duration">预计总时长：{{ totalEstimatedMinutes }} 分钟</span>
              </div>

              <div v-if="!showDagView" class="timeline-view">
                <div class="stages-container">
                  <div v-for="stage in nodeStages" :key="stage.key" class="stage-group">
                    <div class="stage-header">
                      <div class="stage-title">
                        <span class="stage-badge">{{ stage.key.replace('stage-', '') }}</span>
                        {{ stage.title }}
                      </div>
                      <div class="stage-meta">
                        <span class="stage-range">{{ stage.range }}</span>
                        <el-tag size="small" :type="stage.completed === stage.total ? 'success' : 'info'">
                          {{ stage.completed }}/{{ stage.total }}
                        </el-tag>
                      </div>
                    </div>
                    <div class="stage-body">
                      <div v-for="node in stage.nodes" :key="node.id" class="node-item" :class="node.status">
                        <div class="node-dot"></div>
                        <div class="node-content">
                          <div class="node-header">
                            <span class="node-order">步骤 {{ node.node_order }}</span>
                            <span class="node-title">{{ node.title }}</span>
                            <el-tag size="small" :type="getStatusType(node.status)">
                              {{ getStatusLabel(node.status) }}
                            </el-tag>
                          </div>
                          <div v-if="node.knowledge_point" class="node-kp">
                            <el-icon><Collection /></el-icon>
                            {{ node.knowledge_point }}
                          </div>
                          <div class="node-meta">
                            <span><el-icon><Clock /></el-icon> 预计{{ node.estimated_minutes }}分钟</span>
                            <span v-if="node.mastery_level > 0">掌握度: {{ Math.round(node.mastery_level * 100) }}%</span>
                          </div>
                          <div class="node-actions">
                            <el-button v-if="node.status === 'pending'" type="primary" size="small" @click="startNode(node)">
                              开始学习
                            </el-button>
                            <el-button v-if="node.status === 'in_progress'" type="warning" size="small" @click="startNode(node)">
                              继续学习
                            </el-button>
                            <el-button v-if="node.status === 'in_progress'" type="success" size="small" @click="completeNode(node)">
                              完成学习
                            </el-button>
                            <el-button v-if="node.resource_ids && safeParseIds(node.resource_ids).length > 0"
                                       size="small" type="primary" link
                                       @click="viewNodeResources(node)">
                              查看资源 ({{ safeParseIds(node.resource_ids).length }})
                            </el-button>
                            <el-button size="small" link @click="openEditNodeDialog(node)">
                              <el-icon><Edit /></el-icon>
                              编辑
                            </el-button>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div v-else class="dag-view">
                <AsyncVueFlow
                  :nodes="dagNodes"
                  :edges="dagEdges"
                  fit-view-on-init
                  class="dag-canvas"
                  :default-zoom="0.85"
                  :nodes-draggable="false"
                  :elements-selectable="false"
                  :elements-connectable="false"
                  :nodes-connectable="false"
                  :elevate-edges-on-zoom="true"
                >
                  <template #node-stageBox="props">
                    <div class="stage-group-box">
                      <div class="stage-group-title">
                        <span class="stage-group-badge">{{ (props.data?.stageIndex ?? 0) + 1 }}</span>
                        <span class="stage-group-name">{{ props.data?.label || '阶段' }}</span>
                        <span v-if="props.data?.range" class="stage-group-range">{{ props.data.range }}</span>
                      </div>
                    </div>
                  </template>
                  <AsyncBackground />
                  <AsyncControls />
                </AsyncVueFlow>
              </div>
            </div>
          </div>

          <div class="path-actions">
            <el-button v-if="path.status === 'active'" size="small" type="warning" @click="handlePausePath(path)">
              <el-icon><VideoPause /></el-icon>
              暂停路径
            </el-button>
            <el-button v-if="path.status === 'paused'" size="small" type="success" @click="handleResumePath(path)">
              <el-icon><VideoPlay /></el-icon>
              恢复路径
            </el-button>
            <el-button size="small" type="danger" @click="handleDeletePath(path)">
              删除路径
            </el-button>
          </div>
        </div>
      </div>

      <div v-if="generating" class="generating-hint">
        <el-icon class="generating-icon"><Loading /></el-icon>
        <span>正在为你规划学习路径，可在左侧查看进度...</span>
      </div>
    </div>

    <el-dialog v-model="nodeResourceDialogVisible" width="70%" :fullscreen="isNodeResourceFullscreen" destroy-on-close @close="isNodeResourceFullscreen = false">
      <template #header="{ close }">
        <div class="study-dialog-header">
          <span class="study-dialog-title">节点学习资源</span>
          <el-button :icon="isNodeResourceFullscreen ? FullScreen : Rank" circle size="small" @click="isNodeResourceFullscreen = !isNodeResourceFullscreen" :title="isNodeResourceFullscreen ? '退出全屏' : '全屏查看'" />
        </div>
      </template>
      <div class="node-resource-body" :class="{ 'node-resource-fullscreen': isNodeResourceFullscreen }">
        <div v-for="res in nodeResources" :key="res.id" style="margin-bottom:16px">
          <h4>{{ res.title }}</h4>
          <el-tag size="small">{{ res.resource_type }}</el-tag>
          <QuizInteraction v-if="res.resource_type === 'quiz'" :content="res.content" :quiz-data="res.quiz_data" style="margin-top:8px" />
          <MarkdownRenderer v-else :content="res.content" style="margin-top:8px;max-height:400px;overflow:auto" />
        </div>
      </div>
    </el-dialog>

    <el-dialog v-model="studyDialogVisible" :title="'学习: ' + (studyingNode?.title || '')" width="800px" :fullscreen="isStudyFullscreen" destroy-on-close @close="isStudyFullscreen = false">
      <template #header="{ close }">
        <div class="study-dialog-header">
          <span class="study-dialog-title">学习: {{ studyingNode?.title || '' }}</span>
          <el-button :icon="isStudyFullscreen ? FullScreen : Rank" circle size="small" @click="isStudyFullscreen = !isStudyFullscreen" :title="isStudyFullscreen ? '退出全屏' : '全屏查看'" />
        </div>
      </template>
      <div class="study-dialog-body" :class="{ 'study-fullscreen': isStudyFullscreen }">
        <div class="study-info-bar">
          <div class="study-info-item">
            <el-icon><Collection /></el-icon>
            <span>知识点: {{ studyingNode?.knowledge_point || studyingNode?.title }}</span>
          </div>
          <div class="study-info-item">
            <el-icon><Clock /></el-icon>
            <span>预计{{ studyingNode?.estimated_minutes || 30 }}分钟</span>
          </div>
        </div>

        <div v-if="studyLoading" class="study-loading">
          <el-skeleton :rows="5" animated />
        </div>
        <template v-else>
          <div v-if="studyResources.length > 0" class="study-resources-section">
            <div class="study-section-title">📚 学习资料</div>
            <el-tabs v-model="studyActiveTab">
              <el-tab-pane v-for="(res, idx) in studyResources" :key="res.id" :label="getTypeLabel(res.resource_type)" :name="String(idx)">
                <div class="study-resource-content">
                  <h4>{{ res.title }}</h4>
                  <QuizInteraction v-if="res.resource_type === 'quiz'" :content="res.content" :quiz-data="res.quiz_data" />
                  <MarkdownRenderer v-else :content="res.content" />
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>
          <div v-else class="study-empty">
            <el-empty description="暂无关联学习资源">
              <el-button type="primary" size="small" :loading="generatingResource" @click="generateStudyResource">生成学习资料</el-button>
            </el-empty>
          </div>

          <div class="study-tips">
            <div class="study-section-title">💡 学习建议</div>
            <ul class="study-tips-list">
              <li>先阅读课程文档，理解{{ studyingNode?.knowledge_point || '本节' }}的核心概念</li>
              <li>查看思维导图，建立知识框架和整体认知</li>
              <li>完成练习题，检验对知识点的掌握程度</li>
              <li>阅读代码案例，将理论知识与实践结合</li>
              <li>学习完成后，点击下方"完成学习"按钮并自评掌握度</li>
            </ul>
          </div>
        </template>
      </div>
      <template #footer>
        <el-button @click="studyDialogVisible = false">稍后继续</el-button>
        <el-button type="success" @click="completeFromStudy">完成学习</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="masteryDialogVisible" title="学习完成 - 自评掌握度" width="420px" :close-on-click-modal="false">
      <div class="mastery-dialog-body">
        <p class="mastery-hint">请评估你对「{{ completingNode?.title }}」的掌握程度</p>
        <el-slider
          v-model="masteryValue"
          :min="0"
          :max="1"
          :step="0.1"
          :show-tooltip="true"
          :format-tooltip="(val) => Math.round(val * 100) + '%'"
          :marks="masteryMarks"
        />
        <div class="mastery-display">掌握度: {{ Math.round(masteryValue * 100) }}%</div>
      </div>
      <template #footer>
        <el-button @click="masteryDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmCompleteNode">确认完成</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="editNodeDialogVisible" title="编辑学习节点" width="480px" :close-on-click-modal="false">
      <el-form label-width="100px" label-position="top">
        <el-form-item label="节点标题">
          <el-input v-model="editNodeForm.title" placeholder="请输入节点标题" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="知识点">
          <el-input v-model="editNodeForm.knowledge_point" placeholder="请输入知识点" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="预计学习时长（分钟）">
          <el-input-number v-model="editNodeForm.estimated_minutes" :min="5" :max="300" :step="5" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editNodeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveNodeEdit" :loading="editNodeSaving">保存</el-button>
      </template>
    </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineAsyncComponent } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
import { generateLearningPath, getLearningPaths, getLearningPathDetail, updateNodeStatus, getResourceDetail, deletePath, generateSingleResource, updatePathStatus, updateNodeInfo } from '@/api/agents'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import QuizInteraction from '@/components/QuizInteraction.vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useErrorHandler } from '@/composables/useErrorHandler'
import { useTaskStore } from '@/stores/task'
import { getTypeLabel, formatTime } from '@/utils/format'
import { Rank, FullScreen, List, Share } from '@element-plus/icons-vue'
import '@vue-flow/core/dist/style.css'
import '@vue-flow/core/dist/theme-default.css'
import '@vue-flow/controls/dist/style.css'

const { handleError } = useErrorHandler()
const taskStore = useTaskStore()

const AsyncVueFlow = defineAsyncComponent(() => import('@vue-flow/core').then(m => m.VueFlow))
const AsyncBackground = defineAsyncComponent(() => import('@vue-flow/background').then(m => m.Background))
const AsyncControls = defineAsyncComponent(() => import('@vue-flow/controls').then(m => m.Controls))

let dagre = null
const loadDagre = async () => {
  if (!dagre) {
    const mod = await import('@dagrejs/dagre')
    dagre = mod.default
  }
  return dagre
}

const paths = ref([])
const nodes = ref([])
const expandedPath = ref(null)
const topicInput = ref('')
const generating = ref(false)
const pageLoading = ref(true)

const safeParseIds = (str) => {
  try { return JSON.parse(str || '[]') } catch { return [] }
}
const nodeResources = ref([])
const nodeResourceDialogVisible = ref(false)
// 默认显示流程图视图
const showDagView = ref(true)
const dagNodes = ref([])
const dagEdges = ref([])

const masteryDialogVisible = ref(false)
const masteryValue = ref(0.8)
const completingNode = ref(null)
const masteryMarks = {
  0: '0%',
  0.5: '50%',
  1: '100%'
}

const studyDialogVisible = ref(false)
const studyingNode = ref(null)
const studyResources = ref([])
const studyLoading = ref(false)
const studyActiveTab = ref('0')
const isStudyFullscreen = ref(false)
const isNodeResourceFullscreen = ref(false)

const editNodeDialogVisible = ref(false)
const editNodeForm = ref({ id: null, title: '', knowledge_point: '', estimated_minutes: 30 })
const editNodeSaving = ref(false)

// Vue Flow + dagre 布局：TB（上下）方向；按阶段分组，使用外边框（group 节点）框起一组节点
const buildDagData = async (nodesList) => {
  if (!nodesList || nodesList.length === 0) {
    dagNodes.value = []
    dagEdges.value = []
    return
  }

  const dagreLib = await loadDagre()
  const g = new dagreLib.graphlib.Graph()
  g.setDefaultEdgeLabel(() => ({}))
  g.setGraph({ rankdir: 'TB', nodesep: 50, ranksep: 120, marginx: 60, marginy: 60 })

  // learningNodes: 参与dagre布局的学习节点；groupNodes: 阶段外框
  const learningNodes = []
  const flowEdges = []
  const stageNodeIdsMap = new Map() // stageIndex -> [nodeId...]

  // 按阶段分组（复用 nodeStages 逻辑，但直接操作 nodesList）
  const sorted = [...nodesList].sort((a, b) => (a.node_order || 0) - (b.node_order || 0))
  const hasStageName = sorted.some(n => n.stage_name)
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

  let prevNodeId = null
  stages.forEach((stage) => {
    const stageNodeIds = []
    stage.nodes.forEach((node, idx) => {
      const status = node.status || 'pending'
      const bgColor = status === 'completed' ? '#52c41a' : status === 'in_progress' ? '#1890ff' : '#d9d9d9'
      const textColor = status === 'pending' ? '#666' : '#fff'
      const nodeId = `node-${node.id || (learningNodes.length + 1)}`
      const label = node.title || node.knowledge_point || `步骤${node.node_order || idx + 1}`
      g.setNode(nodeId, { label, width: 180, height: 50 })
      learningNodes.push({
        id: nodeId,
        label,
        style: {
          background: bgColor,
          color: textColor,
          padding: '12px 20px',
          borderRadius: '8px',
          fontSize: '13px',
          fontWeight: 500,
          width: '180px',
          textAlign: 'center',
          border: status === 'in_progress' ? '2px solid #40a9ff' : 'none'
        },
        data: node
      })
      stageNodeIds.push(nodeId)

      // 节点间顺序连接（跨阶段也连接）
      if (prevNodeId) {
        const edgeId = `edge-${nodeId}`
        g.setEdge(prevNodeId, nodeId)
        const prevStageNode = idx > 0 ? stage.nodes[idx - 1] : null
        flowEdges.push({
          id: edgeId,
          source: prevNodeId,
          target: nodeId,
          animated: idx > 0 && prevStageNode && prevStageNode.status === 'completed',
          style: { stroke: '#bbb', strokeWidth: 2 },
          type: 'smoothstep'
        })
      }
      prevNodeId = nodeId
    })
    stageNodeIdsMap.set(stage.index, { name: stage.name, nodeIds: stageNodeIds, nodes: stage.nodes })
  })

  dagreLib.layout(g)

  // 收集每个阶段节点的 dagre 坐标，构造外框装饰节点（纯视觉，不作为父节点）
  const groupNodes = []
  const STAGE_PADDING = 24
  const STAGE_HEADER_HEIGHT = 32

  stageNodeIdsMap.forEach((stageInfo, stageIndex) => {
    if (!stageInfo.nodeIds.length) return
    const positions = stageInfo.nodeIds.map(id => {
      const pos = g.node(id)
      return { id, x: pos.x, y: pos.y, width: pos.width, height: pos.height }
    })
    const minX = Math.min(...positions.map(p => p.x - p.width / 2))
    const maxX = Math.max(...positions.map(p => p.x + p.width / 2))
    const minY = Math.min(...positions.map(p => p.y - p.height / 2))
    const maxY = Math.max(...positions.map(p => p.y + p.height / 2))
    const groupX = minX - STAGE_PADDING
    const groupY = minY - STAGE_PADDING - STAGE_HEADER_HEIGHT
    const groupW = (maxX - minX) + STAGE_PADDING * 2
    const groupH = (maxY - minY) + STAGE_PADDING * 2 + STAGE_HEADER_HEIGHT
    const groupId = `stage-box-${stageIndex}`

    const startOrder = stageInfo.nodes[0]?.node_order || 1
    const endOrder = stageInfo.nodes[stageInfo.nodes.length - 1]?.node_order || stageInfo.nodes.length
    const completedCount = stageInfo.nodes.filter(n => n.status === 'completed').length

    // 外框装饰节点：自定义 type 'stageBox'，不作为父节点，仅做视觉分组
    groupNodes.push({
      id: groupId,
      type: 'stageBox',
      position: { x: groupX, y: groupY },
      data: {
        label: stageInfo.name,
        stageIndex,
        range: `步骤 ${startOrder}-${endOrder} · ${completedCount}/${stageInfo.nodes.length}`
      },
      style: {
        width: `${groupW}px`,
        height: `${groupH}px`
      },
      draggable: false,
      selectable: false,
      connectable: false,
      zIndex: 0
    })
  })

  // 学习节点使用 dagre 绝对坐标（不绑定 parentId，避免 Vue Flow group 机制的位置约束问题）
  learningNodes.forEach(n => {
    const pos = g.node(n.id)
    if (pos) {
      n.position = { x: pos.x - pos.width / 2, y: pos.y - pos.height / 2 }
      n.zIndex = 1
    }
  })

  // group 装饰节点在前（底层），学习节点在后（上层）
  dagNodes.value = [...groupNodes, ...learningNodes]
  dagEdges.value = flowEdges
}

const getStatusType = (s) => s === 'completed' ? 'success' : s === 'in_progress' ? 'primary' : 'info'
const getStatusLabel = (s) => s === 'completed' ? '已完成' : s === 'in_progress' ? '学习中' : '待学习'

// 预计总时长（分钟）
const totalEstimatedMinutes = computed(() => {
  return nodes.value.reduce((sum, n) => sum + (n.estimated_minutes || 0), 0)
})

// 按阶段分组节点：优先使用 node.stage_name 分组，无 stage_name 时降级为每 4 个一组
const STAGE_SIZE = 4
const nodeStages = computed(() => {
  const sorted = [...nodes.value].sort((a, b) => (a.node_order || 0) - (b.node_order || 0))
  const hasStageName = sorted.some(n => n.stage_name)

  if (hasStageName) {
    // 按 stage_name 分组，保持顺序
    const stageMap = new Map()
    for (const node of sorted) {
      const name = node.stage_name || '未分组'
      if (!stageMap.has(name)) {
        stageMap.set(name, [])
      }
      stageMap.get(name).push(node)
    }
    let stageNum = 0
    return Array.from(stageMap.entries()).map(([name, stageNodes]) => {
      stageNum++
      const startOrder = stageNodes[0]?.node_order || 1
      const endOrder = stageNodes[stageNodes.length - 1]?.node_order || stageNodes.length
      const completedCount = stageNodes.filter(n => n.status === 'completed').length
      return {
        key: `stage-${stageNum}`,
        title: name,
        range: `步骤 ${startOrder} - ${endOrder}`,
        completed: completedCount,
        total: stageNodes.length,
        nodes: stageNodes
      }
    })
  }

  // 降级：每 STAGE_SIZE 个节点为一组
  const stages = []
  for (let i = 0; i < sorted.length; i += STAGE_SIZE) {
    const stageNodes = sorted.slice(i, i + STAGE_SIZE)
    const stageNum = Math.floor(i / STAGE_SIZE) + 1
    const startOrder = stageNodes[0]?.node_order || (i + 1)
    const endOrder = stageNodes[stageNodes.length - 1]?.node_order || (i + stageNodes.length)
    const completedCount = stageNodes.filter(n => n.status === 'completed').length
    stages.push({
      key: `stage-${stageNum}`,
      title: `阶段 ${stageNum}`,
      range: `步骤 ${startOrder} - ${endOrder}`,
      completed: completedCount,
      total: stageNodes.length,
      nodes: stageNodes
    })
  }
  return stages
})

const getPathProgress = (path) => {
  if (!path.total_nodes || path.total_nodes === 0) return 0
  const completed = path.completed_nodes || 0
  return Math.round((completed / path.total_nodes) * 100)
}

const getPathProgressLabel = (path) => {
  const completed = path.completed_nodes || 0
  const total = path.total_nodes || 0
  return `${completed}/${total}`
}

const buildPreviewNodes = (nodesList) => {
  return (nodesList || []).slice(0, 3).map(n => ({
    title: n.title || n.knowledge_point || '',
    status: n.status || 'pending'
  }))
}

const loadPaths = async () => {
  try {
    const res = await getLearningPaths()
    paths.value = res.data?.paths || []
    const results = await Promise.allSettled(
      paths.value.map(p => getLearningPathDetail(p.id))
    )
    paths.value.forEach((path, idx) => {
      const result = results[idx]
      if (result.status === 'fulfilled') {
        const detailNodes = result.value?.data?.nodes || []
        path.previewNodes = buildPreviewNodes(detailNodes)
      } else {
        path.previewNodes = []
      }
    })
  } catch (e) { handleError(e, { silent: true }) }
}

const togglePath = async (pathId) => {
  if (expandedPath.value === pathId) {
    expandedPath.value = null
    nodes.value = []
    showDagView.value = true
    return
  }
  expandedPath.value = pathId
  nodes.value = []
  showDagView.value = true
  try {
    const res = await getLearningPathDetail(pathId)
    const rawNodes = res.data?.nodes || []
    // 去重：按 id 去重，保留首次出现的节点
    const seen = new Set()
    nodes.value = rawNodes.filter(n => {
      const id = n.id ?? n.node_order
      if (seen.has(id)) return false
      seen.add(id)
      return true
    })
    buildDagData(nodes.value)
  } catch (e) { handleError(e, { silent: true }) }
}

const handleGeneratePath = async () => {
  if (!topicInput.value.trim()) {
    ElMessage.warning('请输入课程主题')
    return
  }
  generating.value = true
  const taskId = taskStore.addTask({
    name: `生成路径：${topicInput.value.trim().substring(0, 10)}`,
    source: '学习路径',
    message: 'AI规划中...'
  })
  try {
    const res = await generateLearningPath({ topic: topicInput.value.trim() })
    if (res.data) {
      ElMessage.success('学习路径生成成功')
      taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '路径生成完成' })
      await loadPaths()
      if (res.data.path_id) {
        expandedPath.value = res.data.path_id
        const rawNodes = (res.data.nodes || []).map((n, i) => ({
          ...n, id: i + 1, node_order: i + 1, status: 'pending', mastery_level: 0
        }))
        // 去重：按 id 去重
        const seen = new Set()
        nodes.value = rawNodes.filter(n => {
          if (seen.has(n.id)) return false
          seen.add(n.id)
          return true
        })
        buildDagData(nodes.value)
      }
      topicInput.value = ''
    }
  } catch (e) {
    taskStore.updateTask(taskId, { status: 'failed', message: '生成失败' })
    handleError(e, { title: '生成学习路径' })
  } finally {
    generating.value = false
  }
}

const startNode = async (node) => {
  try {
    await updateNodeStatus({ node_id: node.id, status: 'in_progress' })
    node.status = 'in_progress'
    studyingNode.value = node
    studyDialogVisible.value = true
    studyLoading.value = true
    studyResources.value = []
    studyActiveTab.value = '0'

    const ids = (() => { try { return JSON.parse(node.resource_ids || '[]') } catch { return [] } })()
    if (ids.length > 0) {
      try {
        const results = await Promise.all(
          ids.map(rid => getResourceDetail(rid).then(res => {
            if (res.code === 1000) return res.data
            return null
          }).catch(() => null))
        )
        studyResources.value = results.filter(Boolean)
      } catch (e) { handleError(e, { silent: true }) }
    }
    studyLoading.value = false
  } catch (e) { handleError(e, { title: '开始学习' }) }
}

const completeFromStudy = () => {
  studyDialogVisible.value = false
  completeNode(studyingNode.value)
}

const generatingResource = ref(false)
const generateStudyResource = async () => {
  if (!studyingNode.value) return
  const topic = studyingNode.value.knowledge_point || studyingNode.value.title
  generatingResource.value = true
  const taskId = taskStore.addTask({
    name: `生成资料：${topic.substring(0, 10)}`,
    source: '学习路径',
    message: 'AI 生成中（练习题 + 学习文档）...'
  })
  try {
    // 并行生成 quiz 和 document 两种资源
    const agents = [
      { name: 'quiz_agent', label: '练习题', requirements: `针对学习路径节点「${topic}」生成 3-5 道练习题（含题目、选项、答案、解析）` },
      { name: 'document_agent', label: '学习文档', requirements: `针对学习路径节点「${topic}」生成学习文档` }
    ]
    taskStore.updateTask(taskId, { progress: 10, message: 'AI 生成中（练习题 + 学习文档）...' })
    const results = await Promise.allSettled(
      agents.map(a => generateSingleResource({
        agent_name: a.name,
        topic: topic,
        requirements: a.requirements
      }))
    )
    const resources = []
    let successCount = 0
    let firstError = ''
    results.forEach((r, i) => {
      if (r.status === 'fulfilled' && r.value?.code === 1000 && r.value?.data) {
        const data = r.value.data
        const type = data.resource_type || (agents[i].name === 'quiz_agent' ? 'quiz' : 'document')
        resources.push({
          id: data.resource_id,
          title: `${topic} - ${agents[i].label}`,
          resource_type: type,
          content: data.content,
          quiz_data: data.quiz_data || null
        })
        successCount++
      } else if (r.status === 'rejected') {
        firstError = firstError || (r.reason?.message || '生成失败')
      } else if (r.status === 'fulfilled' && r.value?.message) {
        firstError = firstError || r.value.message
      }
    })

    if (resources.length > 0) {
      studyResources.value = resources
      studyActiveTab.value = '0'
      ElMessage.success(`生成成功（${successCount}/${agents.length}）`)
      taskStore.updateTask(taskId, {
        status: 'completed',
        progress: 100,
        message: `生成完成（${successCount}/${agents.length}）`
      })
      // 同步更新节点的 resource_ids（合并已有 + 新生成）
      const newIds = resources.map(r => r.id).filter(Boolean)
      if (newIds.length > 0 && studyingNode.value) {
        const existingIds = (() => { try { return JSON.parse(studyingNode.value.resource_ids || '[]') } catch { return [] } })()
        const allIds = [...new Set([...existingIds, ...newIds])]
        studyingNode.value.resource_ids = JSON.stringify(allIds)
        const nodeInList = nodes.value.find(n => n.id === studyingNode.value.id)
        if (nodeInList) nodeInList.resource_ids = studyingNode.value.resource_ids
        // 持久化 resource_ids 到后端，避免再次展开路径时丢失
        try {
          await updateNodeInfo({ node_id: studyingNode.value.id, resource_ids: JSON.stringify(allIds) })
        } catch (e) { console.warn('保存 resource_ids 失败', e) }
      }
    } else {
      ElMessage.error(firstError || '生成失败，请重试')
      taskStore.updateTask(taskId, { status: 'failed', message: firstError || '生成失败' })
    }
  } catch (e) {
    taskStore.updateTask(taskId, { status: 'failed', message: '生成失败' })
    handleError(e, { title: '生成学习资料' })
  } finally {
    generatingResource.value = false
  }
}

const completeNode = (node) => {
  completingNode.value = node
  masteryValue.value = 0.8
  masteryDialogVisible.value = true
}

const confirmCompleteNode = async () => {
  const node = completingNode.value
  if (!node) return
  try {
    await updateNodeStatus({ node_id: node.id, status: 'completed', mastery_level: masteryValue.value })
    node.status = 'completed'
    node.mastery_level = masteryValue.value
    masteryDialogVisible.value = false
    ElMessage.success('学习完成')
    await buildDagData(nodes.value)
  } catch (e) { handleError(e, { title: '完成学习' }) }
}

const viewNodeResources = async (node) => {
  const ids = JSON.parse(node.resource_ids || '[]')
  if (!ids.length) return
  nodeResources.value = []
  nodeResourceDialogVisible.value = true
  try {
    const results = await Promise.all(
      ids.map(rid => getResourceDetail(rid).then(res => {
        if (res.code === 1000) return res.data
        return null
      }).catch(() => null))
    )
    nodeResources.value = results.filter(Boolean)
  } catch (e) { handleError(e, { silent: true }) }
}

const handleDeletePath = async (path) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除学习路径「${path.path_name}」吗？此操作不可恢复。`,
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
    )
    await deletePath(path.id)
    ElMessage.success('路径已删除')
    if (expandedPath.value === path.id) {
      expandedPath.value = null
      nodes.value = []
    }
    await loadPaths()
  } catch (e) {
    if (e !== 'cancel') {
      handleError(e, { title: '删除路径' })
    }
  }
}

const handlePausePath = async (path) => {
  try {
    await updatePathStatus({ path_id: path.id, status: 'paused' })
    path.status = 'paused'
    ElMessage.success('路径已暂停')
  } catch (e) {
    handleError(e, { title: '暂停路径' })
  }
}

const handleResumePath = async (path) => {
  try {
    await updatePathStatus({ path_id: path.id, status: 'active' })
    path.status = 'active'
    ElMessage.success('路径已恢复')
  } catch (e) {
    handleError(e, { title: '恢复路径' })
  }
}

const openEditNodeDialog = (node) => {
  editNodeForm.value = {
    id: node.id,
    title: node.title || '',
    knowledge_point: node.knowledge_point || '',
    estimated_minutes: node.estimated_minutes || 30
  }
  editNodeDialogVisible.value = true
}

const saveNodeEdit = async () => {
  const form = editNodeForm.value
  if (!form.title.trim()) {
    ElMessage.warning('节点标题不能为空')
    return
  }
  editNodeSaving.value = true
  try {
    await updateNodeInfo({
      node_id: form.id,
      title: form.title.trim(),
      knowledge_point: form.knowledge_point.trim(),
      estimated_minutes: form.estimated_minutes
    })
    // 更新本地节点数据
    const node = nodes.value.find(n => n.id === form.id)
    if (node) {
      node.title = form.title.trim()
      node.knowledge_point = form.knowledge_point.trim()
      node.estimated_minutes = form.estimated_minutes
    }
    editNodeDialogVisible.value = false
    ElMessage.success('节点信息已更新')
    buildDagData(nodes.value)
  } catch (e) {
    handleError(e, { title: '编辑节点' })
  } finally {
    editNodeSaving.value = false
  }
}

onMounted(async () => {
  pageLoading.value = true
  try {
    await loadPaths()
    // 如果 URL 携带 path_id 参数，自动展开对应路径
    const queryPathId = route.query.path_id
    const targetId = queryPathId ? Number(queryPathId) : (paths.value.length > 0 ? paths.value[0].id : null)
    if (targetId) {
      await togglePath(targetId)
    }
  } catch (e) {
    console.error('加载学习路径失败', e)
  } finally {
    pageLoading.value = false
  }
})
</script>

<style lang="scss" scoped>
.path-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  overflow: hidden;
}

.path-header {
  padding: 16px 20px;
  border-bottom: 1px solid $border-lighter;
  display: flex;
  align-items: center;
  justify-content: space-between;

  h3 { font-size: 16px; font-weight: 600; }

  .header-actions { display: flex; gap: 12px; }
}

.path-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  position: relative;
}

.empty-state { padding: 60px 0; }

.path-card {
  border: 1px solid $border-lighter;
  border-radius: 10px;
  margin-bottom: 16px;
  overflow: hidden;
  transition: box-shadow 0.3s;

  &:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.08); }

  .path-info {
    padding: 16px 20px;

    .path-title {
      font-size: 16px;
      font-weight: 600;
      color: $text-primary;
      display: flex;
      align-items: center;
      gap: 8px;

      .path-toggle-btn {
        margin-left: auto;
      }
    }

    .path-meta {
      margin-top: 8px;
      display: flex;
      align-items: center;
      gap: 8px;

      .path-time { font-size: 12px; color: $text-secondary; }
    }

    .path-desc { margin-top: 8px; font-size: 13px; color: $text-regular; }

    .path-progress {
      margin-top: 10px;
      :deep(.el-progress) {
        .el-progress-bar {
          padding-right: 50px;
        }
      }
    }

    .path-preview-nodes {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-top: 10px;
      padding: 8px 12px;
      background: rgba(64, 158, 255, 0.04);
      border-radius: 8px;
      flex-wrap: wrap;

      .preview-node-item {
        display: flex;
        align-items: center;
        gap: 6px;

        .preview-node-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #dcdfe6;
          flex-shrink: 0;

          &.completed { background: $success-color; }
          &.in_progress { background: $primary-color; }
          &.pending { background: $warning-color; }
        }

        .preview-node-name {
          font-size: 12px;
          color: $text-regular;
          max-width: 120px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }

      .preview-more {
        font-size: 12px;
        color: $text-secondary;
      }
    }
  }

  .path-nodes {
    padding: 0 20px 16px;
    border-top: 1px solid $bg-tertiary;
  }

  .path-actions {
    padding: 8px 20px;
    border-top: 1px solid $bg-tertiary;
    background: $bg-tertiary;
    display: flex;
    gap: 8px;
  }
}

.stages-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stage-group {
  border: 1px solid var(--border-color, #e4e7ed);
  border-radius: 10px;
  overflow: hidden;
  background: var(--bg-primary, #fff);

  .stage-header {
    padding: 10px 16px;
    background: rgba(64, 158, 255, 0.04);
    border-bottom: 1px solid var(--border-color, #e4e7ed);
    display: flex;
    align-items: center;
    justify-content: space-between;

    .stage-title {
      font-size: 14px;
      font-weight: 600;
      color: $text-primary;
      display: flex;
      align-items: center;
      gap: 8px;

      .stage-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 22px;
        height: 22px;
        border-radius: 50%;
        background: $theme-blue;
        color: #fff;
        font-size: 12px;
        font-weight: 600;
      }
    }

    .stage-meta {
      display: flex;
      align-items: center;
      gap: 10px;

      .stage-range {
        font-size: 12px;
        color: $text-secondary;
      }
    }
  }

  .stage-body {
    padding: 16px 0 4px 24px;
    position: relative;

    &::before {
      content: '';
      position: absolute;
      left: 7px;
      top: 20px;
      bottom: 20px;
      width: 2px;
      background: $border-extra-light;
    }

    .node-item {
      display: flex;
      gap: 16px;
      margin-bottom: 20px;
      position: relative;

      .node-dot {
        width: 16px;
        height: 16px;
        border-radius: 50%;
        background: $border-extra-light;
        border: 3px solid #fff;
        box-shadow: 0 0 0 2px $border-extra-light;
        flex-shrink: 0;
        position: relative;
        z-index: 1;
      }

      &.in_progress .node-dot {
        background: $theme-blue;
        box-shadow: 0 0 0 2px $theme-blue;
      }

      &.completed .node-dot {
        background: $success-color;
        box-shadow: 0 0 0 2px $success-color;
      }

      .node-content {
        flex: 1;

        .node-header {
          display: flex;
          align-items: center;
          gap: 8px;

          .node-order { font-size: 12px; color: $text-secondary; }
          .node-title { font-size: 14px; font-weight: 500; color: $text-primary; }
        }

        .node-kp {
          margin-top: 4px;
          font-size: 13px;
          color: $theme-blue;
          display: flex;
          align-items: center;
          gap: 4px;
        }

        .node-meta {
          margin-top: 6px;
          font-size: 12px;
          color: $text-secondary;
          display: flex;
          gap: 16px;

          span { display: flex; align-items: center; gap: 4px; }
        }

        .node-actions { margin-top: 8px; }
      }
    }
  }
}

.generating-hint {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  margin-top: 12px;
  background: rgba(24, 144, 255, 0.06);
  border-radius: 8px;
  color: $theme-blue;
  font-size: 13px;

  .generating-icon { animation: spin 1s linear infinite; }
}

.mastery-dialog-body {
  padding: 8px 0;

  .mastery-hint {
    font-size: 14px;
    color: $text-primary;
    margin-bottom: 20px;
  }

  .mastery-display {
    text-align: center;
    font-size: 16px;
    font-weight: 600;
    color: $theme-blue;
    margin-top: 16px;
  }
}

@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

@media (max-width: 768px) {
  .path-container {
    padding: 8px !important;
  }
  .path-content {
    padding: 8px !important;
  }
  .path-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start !important;
    padding: 12px;
  }
  .header-actions {
    flex-wrap: wrap;
    width: 100%;
    gap: 8px;

    .el-input {
      width: 100% !important;
    }
  }

  .path-card {
    .path-info {
      padding: 12px;
    }

    .path-meta {
      flex-wrap: wrap;
    }

    .path-nodes {
      padding: 0 12px 12px;
    }

    .path-actions {
      padding: 8px 12px;
      flex-wrap: wrap;
    }
  }

  .stage-group {
    .stage-header {
      padding: 8px 12px;

      .stage-title {
        font-size: 13px;
      }

      .stage-meta {
        .stage-range {
          display: none;
        }
      }
    }

    .stage-body {
      padding-left: 16px;

      .node-item {
        .node-content {
          .node-header {
            flex-wrap: wrap;
            gap: 4px;
          }

          .node-meta {
            flex-direction: column;
            gap: 4px;
          }

          .node-actions {
            .el-button {
              margin-bottom: 4px;
            }
          }
        }
      }
    }
  }

  .dag-view {
    height: 360px;
  }

  .study-dialog-body {
    .study-info-bar {
      flex-direction: column;
      gap: 8px;
    }

    .study-resource-content {
      max-height: 300px;
    }
  }
}

.dag-view {
  height: 480px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  overflow: hidden;
  background: var(--bg-secondary);
}
.dag-canvas {
  height: 100%;
}

/* 阶段外框 group 节点 */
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

    .stage-group-range {
      font-size: 11px;
      font-weight: 500;
      opacity: 0.9;
      padding-left: 6px;
      border-left: 1px solid rgba(255, 255, 255, 0.4);
    }
  }
}

.nodes-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  padding: 8px 12px;
  background: $bg-tertiary;
  border-radius: 8px;

  .view-switcher {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .total-duration {
    font-size: 13px;
    color: $text-secondary;
  }
}

.study-dialog-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-right: 16px;

  .study-dialog-title {
    font-size: 16px;
    font-weight: 600;
    color: $text-primary;
  }
}

.study-dialog-body {
  .study-info-bar {
    display: flex;
    gap: 24px;
    margin-bottom: 16px;
    padding: 12px 16px;
    background: $bg-primary;
    border-radius: 8px;

    .study-info-item {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 14px;
      color: $text-regular;

      .el-icon {
        color: $theme-blue;
      }
    }
  }

  .study-loading {
    padding: 20px;
  }

  .study-section-title {
    font-size: 15px;
    font-weight: 600;
    color: $text-primary;
    margin-bottom: 12px;
  }

  .study-resources-section {
    margin-bottom: 20px;

    .study-resource-content {
      max-height: 400px;
      overflow-y: auto;
      padding: 12px;
      background: $bg-primary;
      border-radius: 8px;

      h4 {
        font-size: 15px;
        font-weight: 600;
        color: $text-primary;
        margin-bottom: 10px;
      }
    }
  }

  .study-empty {
    padding: 20px 0;
  }

  .study-tips {
    padding: 16px;
    background: linear-gradient(135deg, #f0f7ff 0%, #e6f4ff 100%);
    border-radius: 8px;
    border: 1px solid #91caff;

    .study-tips-list {
      padding-left: 20px;
      margin: 0;

      li {
        font-size: 13px;
        line-height: 2;
        color: $text-regular;
      }
    }
  }

  &.study-fullscreen {
    max-height: calc(100vh - 120px);
    overflow-y: auto;

    .study-resource-content {
      max-height: none;
      overflow: visible;
    }
  }
}

.node-resource-body {
  &.node-resource-fullscreen {
    max-height: calc(100vh - 120px);
    overflow-y: auto;
  }
}
</style>
