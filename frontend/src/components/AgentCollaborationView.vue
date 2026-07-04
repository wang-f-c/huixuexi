<template>
  <div class="collaboration-view">
    <div class="collab-header">
      <h4>多智能体协作流程</h4>
      <el-tag :type="statusTagType" size="small">{{ statusLabel }}</el-tag>
    </div>

    <!-- 协作流程图 -->
    <div class="flow-container">
      <!-- 第一轮：PlannerAgent -->
      <div class="flow-round">
        <div class="round-label">规划阶段</div>
        <div class="agent-nodes">
          <div
            class="agent-node"
            :class="getNodeClass('planner_agent')"
          >
            <div class="agent-icon">📋</div>
            <div class="agent-name">规划师</div>
            <div class="agent-status">{{ getNodeStatus('planner_agent') }}</div>
            <el-progress
              v-if="getNodeProgress('planner_agent') > 0"
              :percentage="getNodeProgress('planner_agent')"
              :stroke-width="4"
              :show-text="false"
              :color="getNodeColor('planner_agent')"
              class="agent-progress"
            />
          </div>
        </div>
      </div>

      <!-- 依赖箭头 -->
      <div class="flow-arrow">
        <div class="arrow-line"></div>
        <div class="arrow-text">生成计划</div>
        <div class="arrow-head">▼</div>
      </div>

      <!-- 第二轮：5个资源Agent并行 -->
      <div class="flow-round">
        <div class="round-label">资源生成阶段</div>
        <div class="agent-nodes parallel">
          <div
            v-for="agent in resourceAgents"
            :key="agent.name"
            class="agent-node"
            :class="getNodeClass(agent.name)"
          >
            <div class="agent-icon">{{ agent.icon }}</div>
            <div class="agent-name">{{ agent.label }}</div>
            <div class="agent-status">{{ getNodeStatus(agent.name) }}</div>
            <el-progress
              v-if="getNodeProgress(agent.name) > 0"
              :percentage="getNodeProgress(agent.name)"
              :stroke-width="4"
              :show-text="false"
              :color="getNodeColor(agent.name)"
              class="agent-progress"
            />
          </div>
        </div>
      </div>

      <!-- 依赖箭头 -->
      <div class="flow-arrow">
        <div class="arrow-line"></div>
        <div class="arrow-text">生成结果</div>
        <div class="arrow-head">▼</div>
      </div>

      <!-- 第三轮：ReviewAgent -->
      <div class="flow-round">
        <div class="round-label">审核阶段</div>
        <div class="agent-nodes">
          <div
            class="agent-node"
            :class="getNodeClass('review_agent')"
          >
            <div class="agent-icon">🔍</div>
            <div class="agent-name">审核员</div>
            <div class="agent-status">{{ getNodeStatus('review_agent') }}</div>
            <el-progress
              v-if="getNodeProgress('review_agent') > 0"
              :percentage="getNodeProgress('review_agent')"
              :stroke-width="4"
              :show-text="false"
              :color="getNodeColor('review_agent')"
              class="agent-progress"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- 审核结果 -->
    <div class="review-result" v-if="reviewScore !== null">
      <div class="review-score">
        <span class="score-label">审核评分</span>
        <span class="score-value" :class="scoreClass">{{ reviewScore }}</span>
        <span class="score-level">{{ reviewLevel }}</span>
      </div>
      <div class="review-suggestions" v-if="reviewSuggestions.length > 0">
        <div class="suggestion" v-for="(s, i) in reviewSuggestions.slice(0, 3)" :key="i">
          <el-tag :type="s.priority === 'high' ? 'danger' : s.priority === 'medium' ? 'warning' : 'info'" size="small">
            {{ s.priority === 'high' ? '高' : s.priority === 'medium' ? '中' : '低' }}
          </el-tag>
          <span class="suggestion-text">{{ s.description }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  agentStatuses: { type: Object, default: () => ({}) },
  reviewScore: { type: Number, default: null },
  reviewLevel: { type: String, default: '' },
  reviewSuggestions: { type: Array, default: () => [] },
  taskStatus: { type: String, default: 'pending' } // pending/running/completed/failed
})

const resourceAgents = [
  { name: 'document_agent', icon: '📄', label: '文档师' },
  { name: 'mindmap_agent', icon: '🗺️', label: '导图师' },
  { name: 'quiz_agent', icon: '📝', label: '出题师' },
  { name: 'code_agent', icon: '💻', label: '代码师' },
  { name: 'video_agent', icon: '🎬', label: '动画师' }
]

const statusLabel = computed(() => {
  const labels = { pending: '等待中', running: '执行中', completed: '已完成', failed: '失败' }
  return labels[props.taskStatus] || '未知'
})

const statusTagType = computed(() => {
  const types = { pending: 'info', running: 'warning', completed: 'success', failed: 'danger' }
  return types[props.taskStatus] || 'info'
})

const scoreClass = computed(() => {
  if (props.reviewScore === null) return ''
  if (props.reviewScore >= 90) return 'score-excellent'
  if (props.reviewScore >= 75) return 'score-good'
  if (props.reviewScore >= 60) return 'score-pass'
  return 'score-fail'
})

function getNodeStatus(agentName) {
  const status = props.agentStatuses[agentName]
  if (!status) return '等待中'
  const labels = {
    pending: '等待中',
    running: status.message || '执行中...',
    completed: '已完成',
    failed: '失败'
  }
  return labels[status.status] || '等待中'
}

function getNodeProgress(agentName) {
  const status = props.agentStatuses[agentName]
  return status?.progress || 0
}

function getNodeClass(agentName) {
  const status = props.agentStatuses[agentName]
  if (!status) return 'node-pending'
  return `node-${status.status}`
}

function getNodeColor(agentName) {
  const status = props.agentStatuses[agentName]
  if (!status) return '#e2e8f0'
  const colors = {
    running: '#4f46e5',
    completed: '#10b981',
    failed: '#ef4444'
  }
  return colors[status.status] || '#e2e8f0'
}
</script>

<style scoped>
.collaboration-view {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.collab-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.collab-header h4 {
  margin: 0;
  font-size: 15px;
  color: #1e293b;
}

.flow-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.flow-round {
  width: 100%;
}

.round-label {
  font-size: 12px;
  color: #94a3b8;
  text-align: center;
  margin-bottom: 8px;
  font-weight: 500;
}

.agent-nodes {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.agent-nodes.parallel {
  gap: 8px;
}

.agent-node {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px 14px;
  border-radius: 10px;
  border: 2px solid #e2e8f0;
  background: #fafbfc;
  min-width: 80px;
  transition: all 0.3s;
}

.agent-node.node-running {
  border-color: #4f46e5;
  background: #eef2ff;
  animation: pulse 1.5s infinite;
}

.agent-node.node-completed {
  border-color: #10b981;
  background: #f0fdf4;
}

.agent-node.node-failed {
  border-color: #ef4444;
  background: #fef2f2;
}

@keyframes pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(79, 70, 229, 0.2); }
  50% { box-shadow: 0 0 0 6px rgba(79, 70, 229, 0); }
}

.agent-icon {
  font-size: 24px;
  margin-bottom: 4px;
}

.agent-name {
  font-size: 12px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 2px;
}

.agent-status {
  font-size: 11px;
  color: #64748b;
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.agent-progress {
  width: 60px;
  margin-top: 4px;
}

.flow-arrow {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 4px 0;
}

.arrow-line {
  width: 2px;
  height: 12px;
  background: #cbd5e1;
}

.arrow-text {
  font-size: 10px;
  color: #94a3b8;
  padding: 2px 0;
}

.arrow-head {
  color: #cbd5e1;
  font-size: 10px;
}

.review-result {
  margin-top: 16px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

.review-score {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.score-label {
  font-size: 13px;
  color: #64748b;
}

.score-value {
  font-size: 24px;
  font-weight: 700;
}

.score-excellent { color: #10b981; }
.score-good { color: #3b82f6; }
.score-pass { color: #f59e0b; }
.score-fail { color: #ef4444; }

.score-level {
  font-size: 13px;
  color: #64748b;
}

.review-suggestions {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.suggestion {
  display: flex;
  align-items: center;
  gap: 8px;
}

.suggestion-text {
  font-size: 12px;
  color: #475569;
}
</style>
