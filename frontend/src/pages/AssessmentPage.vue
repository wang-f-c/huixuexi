<template>
  <div class="assessment-page" id="assessment-report">
    <PageSkeleton v-if="pageLoading" :rows="5" />
    <template v-else>
    <div class="page-header">
      <h2>学习报告</h2>
      <div class="page-header-actions">
        <el-button @click="handleExportPDF" :disabled="!report.overall_score">
          <el-icon><Download /></el-icon>
          导出报告
        </el-button>
        <el-dropdown v-if="report.overall_score" @command="handleExportChart">
          <el-button>
            <el-icon><Download /></el-icon>
            导出图表
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="radar">能力雷达图</el-dropdown-item>
              <el-dropdown-item command="trend">学习趋势图</el-dropdown-item>
              <el-dropdown-item command="pie">学习活动分布图</el-dropdown-item>
              <el-dropdown-item command="bar">能力对比图</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="primary" @click="runEvaluate" :loading="evaluating">
          执行评估
        </el-button>
      </div>
    </div>

    <!-- 空状态引导 -->
    <div v-if="!report.overall_score && !evaluating" class="empty-assessment">
      <el-empty description="还没有学习报告" :image-size="120">
        <template #description>
          <p style="color:#909399;margin-bottom:8px">完成学习活动后，点击"执行评估"生成你的专属学习报告</p>
        </template>
        <el-button type="primary" size="large" @click="runEvaluate" :loading="evaluating">
          <el-icon><DataAnalysis /></el-icon>
          开始评估
        </el-button>
      </el-empty>
    </div>

    <!-- 概览卡片 -->
    <template v-if="report.overall_score || evaluating">
    <el-row :gutter="16" class="overview-cards">
      <el-col :span="4">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ report.stats?.total_activities || 0 }}</div>
            <div class="stat-label">学习活动</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ report.stats?.completed_nodes || 0 }}</div>
            <div class="stat-label">完成节点</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ report.stats?.total_resources || 0 }}</div>
            <div class="stat-label">学习资源</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ report.stats?.completed_goals || 0 }}/{{ report.stats?.total_goals || 0 }}</div>
            <div class="stat-label">目标达成</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ report.stats?.active_days_30d || 0 }}</div>
            <div class="stat-label">30天活跃</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value score" :class="scoreLevel">{{ report.overall_score || 0 }}</div>
            <div class="stat-label">综合评分</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" class="overview-cards" style="margin-top:12px">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ formatMinutes(report.stats?.daily_avg_minutes || 0) }}</div>
            <div class="stat-label">平均每日学习时长</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value text-success">{{ bestDimension.label }}</div>
            <div class="stat-label">最佳维度（{{ bestDimension.value }}分）</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value text-danger">{{ weakestDimension.label }}</div>
            <div class="stat-label">最需提升维度（{{ weakestDimension.value }}分）</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ knowledgeCoverage }}%</div>
            <div class="stat-label">知识点覆盖率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 评估维度雷达图 + 薄弱点 -->
    <el-row :gutter="16" style="margin-top:12px" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span>评估维度</span></template>
          <div ref="radarChartRef" style="height:260px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span>薄弱知识点</span></template>
          <div v-if="report.weak_points?.length">
            <el-tag v-for="wp in report.weak_points" :key="wp" type="danger" size="large"
                    style="margin:4px">{{ wp }}</el-tag>
          </div>
          <el-empty v-else description="暂无薄弱点" :image-size="60" />
        </el-card>

        <el-card shadow="hover" style="margin-top:12px">
          <template #header><span>知识点掌握</span></template>
          <div v-if="knowledgePoints.length">
            <div v-for="kp in knowledgePoints" :key="kp.name" class="knowledge-item">
              <div class="knowledge-header">
                <span class="knowledge-name">{{ kp.name }}</span>
                <span class="knowledge-percent" :class="getScoreLevel(kp.mastery)">{{ kp.mastery }}%</span>
              </div>
              <el-progress
                :percentage="kp.mastery"
                :color="progressColor(kp.mastery)"
                :stroke-width="10"
              />
            </div>
          </div>
          <el-empty v-else description="暂无知识点掌握数据" :image-size="60" />
        </el-card>

        <el-card shadow="hover" style="margin-top:12px">
          <template #header><span>改进建议</span></template>
          <div v-if="report.suggestions?.length">
            <div v-for="(s, i) in report.suggestions" :key="i" class="suggestion-item">
              <el-icon color="#1890FF"><InfoFilled /></el-icon>
              <span class="suggestion-text">{{ s }}</span>
              <el-button type="primary" size="small" text @click="handleSuggestionAction(s)">{{ getSuggestionAction(s).label }}</el-button>
            </div>
          </div>
          <el-empty v-else description="暂无建议" :image-size="60" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 能力对比柱状图 + 学习趋势 -->
    <el-row :gutter="16" style="margin-top:12px" class="chart-row-equal">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span>能力对比（当前 vs 上次）</span></template>
          <div ref="barChartRef" style="height:300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span>学习趋势</span></template>
          <div ref="trendChartRef" style="height:300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 学习活动分布 + 学习习惯分析 -->
    <el-row :gutter="16" style="margin-top:12px" class="chart-row-equal">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span>学习活动分布</span></template>
          <div ref="pieChartRef" style="height:280px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header><span>学习习惯分析</span></template>
          <div class="habits-grid">
            <div class="habit-item">
              <el-icon class="habit-icon" color="#1890FF"><Clock /></el-icon>
              <div class="habit-info">
                <div class="habit-value">{{ studyHabits.bestPeriod }}</div>
                <div class="habit-label">最佳学习时段</div>
              </div>
            </div>
            <div class="habit-item">
              <el-icon class="habit-icon" color="#52c41a"><Timer /></el-icon>
              <div class="habit-info">
                <div class="habit-value">{{ formatMinutes(studyHabits.avgDuration) }}</div>
                <div class="habit-label">平均学习时长/日</div>
              </div>
            </div>
            <div class="habit-item">
              <el-icon class="habit-icon" color="#faad14"><Calendar /></el-icon>
              <div class="habit-info">
                <div class="habit-value">{{ studyHabits.weeklyDays }} 天/周</div>
                <div class="habit-label">学习频率</div>
              </div>
            </div>
            <div class="habit-item">
              <el-icon class="habit-icon" color="#722ed1"><TrendCharts /></el-icon>
              <div class="habit-info">
                <div class="habit-value">{{ studyHabits.totalDays }} 天</div>
                <div class="habit-label">30天活跃天数</div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 评估历史 -->
    <el-card shadow="hover" style="margin-top:12px">
      <template #header><span>评估历史</span></template>
      <div v-if="historyList.length > 0" class="history-list">
        <div
          v-for="item in historyList"
          :key="item.id"
          class="history-item"
          :class="{ active: selectedHistoryId === item.id }"
          @click="viewHistoryDetail(item)"
        >
          <div class="history-left">
            <div class="history-date">{{ item.evaluated_at }}</div>
            <div class="history-dims">
              <el-tag
                v-for="(val, key) in item.dimensions"
                :key="key"
                size="small"
                :type="dimTagType(val)"
                class="dim-tag"
              >
                {{ dimLabel(key) }} {{ val }}
              </el-tag>
            </div>
          </div>
          <div class="history-score" :class="getScoreLevel(item.overall_score)">
            {{ item.overall_score }}
          </div>
        </div>
      </div>
      <el-empty v-else description="暂无历史评估记录" :image-size="60" />
    </el-card>
    </template>

    <!-- 历史详情弹窗 -->
    <el-dialog v-model="detailVisible" title="评估详情" width="700px" destroy-on-close>
      <div v-if="detailReport" class="detail-content">
        <div class="detail-header">
          <div class="detail-score" :class="getScoreLevel(detailReport.overall_score)">
            {{ detailReport.overall_score }}
          </div>
          <div class="detail-score-label">综合评分</div>
        </div>
        <el-row :gutter="16" class="detail-dims">
          <el-col :span="12" v-for="(val, key) in (detailReport.dimensions || {})" :key="key">
            <div class="detail-dim-item">
              <span class="detail-dim-label">{{ dimLabel(key) }}</span>
              <el-progress :percentage="val" :color="progressColor(val)" :stroke-width="12" />
            </div>
          </el-col>
        </el-row>
        <div v-if="detailReport.weak_points?.length" class="detail-section">
          <h4>薄弱知识点</h4>
          <el-tag v-for="wp in detailReport.weak_points" :key="wp" type="danger" style="margin:4px">{{ wp }}</el-tag>
        </div>
        <div v-if="detailReport.suggestions?.length" class="detail-section">
          <h4>改进建议</h4>
          <div v-for="(s, i) in detailReport.suggestions" :key="i" class="suggestion-item">
            <el-icon color="#1890FF"><InfoFilled /></el-icon>
            <span class="suggestion-text">{{ s }}</span>
            <el-button type="primary" size="small" text @click="handleSuggestionAction(s)">{{ getSuggestionAction(s).label }}</el-button>
          </div>
        </div>
      </div>
    </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { InfoFilled, Download, DataAnalysis, Clock, Timer, Calendar, TrendCharts } from '@element-plus/icons-vue'
import { evaluate, getReport, getHistory, getTrend } from '@/api/assessment'
import { useECharts } from '@/composables/useECharts'
import { useExportReport } from '@/composables/useExportReport'
import { useUserStore } from '@/stores/user'
import { useTaskStore } from '@/stores/task'

const router = useRouter()
const userStore = useUserStore()
const taskStore = useTaskStore()

const pageLoading = ref(true)
const report = ref({})
const evaluating = ref(false)
const radarChartRef = ref(null)
const trendChartRef = ref(null)
const pieChartRef = ref(null)
const barChartRef = ref(null)
const { initChart: initRadarChart, chartInstance: radarChartInstance } = useECharts(radarChartRef)
const { initChart: initTrendChart, chartInstance: trendChartInstance } = useECharts(trendChartRef)
const { initChart: initPieChart, chartInstance: pieChartInstance } = useECharts(pieChartRef)
const { initChart: initBarChart, chartInstance: barChartInstance } = useECharts(barChartRef)
const historyList = ref([])

const selectedHistoryId = ref(null)
const detailVisible = ref(false)
const detailReport = ref(null)

const { exportToPDF, exportChartImage } = useExportReport()

const DIM_LABELS = {
  knowledge: '知识掌握',
  efficiency: '学习效率',
  resource_usage: '资源利用',
  continuity: '学习连续性',
  goal_achievement: '目标达成',
  style_match: '风格匹配'
}

const dimLabel = (key) => DIM_LABELS[key] || key

const dimTagType = (val) => {
  if (val >= 80) return 'success'
  if (val >= 60) return 'warning'
  return 'danger'
}

const getScoreLevel = (score) => {
  if (score >= 80) return 'high'
  if (score >= 60) return 'medium'
  return 'low'
}

const progressColor = (val) => {
  if (val >= 80) return '#52c41a'
  if (val >= 60) return '#faad14'
  return '#ff4d4f'
}

const formatMinutes = (minutes) => {
  const m = Number(minutes) || 0
  if (m <= 0) return '0分钟'
  if (m < 60) return `${m.toFixed(0)}分钟`
  const h = Math.floor(m / 60)
  const rest = Math.round(m % 60)
  return rest > 0 ? `${h}小时${rest}分` : `${h}小时`
}

const dimensionList = computed(() => {
  const dims = report.value.dimensions || {}
  return Object.keys(DIM_LABELS).map(key => ({
    key,
    label: DIM_LABELS[key],
    value: dims[key] || 0
  }))
})

const bestDimension = computed(() => {
  const list = dimensionList.value
  if (!list.length) return { label: '—', value: 0 }
  return list.reduce((a, b) => (b.value > a.value ? b : a))
})

const weakestDimension = computed(() => {
  const list = dimensionList.value
  if (!list.length) return { label: '—', value: 0 }
  return list.reduce((a, b) => (b.value < a.value ? b : a))
})

const knowledgeCoverage = computed(() => {
  const stats = report.value.stats || {}
  const total = stats.total_nodes || 0
  const completed = stats.completed_nodes || 0
  if (!total) return 0
  return Math.round((completed / total) * 100)
})

const knowledgePoints = computed(() => {
  const kps = report.value.knowledge_points
  if (Array.isArray(kps) && kps.length) {
    return kps.map(kp => ({
      name: kp.name || kp.knowledge_point || String(kp),
      mastery: Math.min(100, Math.max(0, Number(kp.mastery ?? kp.mastery_level ?? 0)))
    }))
  }
  return []
})

const studyHabits = computed(() => {
  const stats = report.value.stats || {}
  const habits = report.value.study_habits || {}
  const activeDays = stats.active_days_30d || 0
  const weeklyDays = Math.min(7, Math.round((activeDays / 30) * 7 * 10) / 10)
  return {
    bestPeriod: habits.best_period || '暂无数据',
    avgDuration: stats.daily_avg_minutes || 0,
    weeklyDays,
    totalDays: activeDays
  }
})

const activityDistribution = computed(() => {
  const stats = report.value.stats || {}
  const items = [
    { name: '答题练习', value: stats.quiz_count || 0 },
    { name: '学习记录', value: stats.study_count || 0 },
    { name: '辅导提问', value: stats.qa_count || 0 },
    { name: '资源查看', value: stats.total_resources || 0 },
    { name: '路径节点', value: stats.completed_nodes || 0 }
  ]
  const hasData = items.some(i => i.value > 0)
  if (hasData) return items.filter(i => i.value > 0)
  // 无数据时返回空数组，饼图区域显示空状态引导
  return []
})

const getSuggestionAction = (suggestion) => {
  if (suggestion.includes('资源')) return { label: '去查看资源', route: '/resources' }
  if (suggestion.includes('练习') || suggestion.includes('题目')) return { label: '去做练习', route: '/resources?type=quiz' }
  if (suggestion.includes('路径')) return { label: '去规划路径', route: '/learning-path' }
  if (suggestion.includes('目标')) return { label: '完善画像', route: '/profile' }
  if (suggestion.includes('风格')) return { label: '调整偏好', route: '/profile' }
  return { label: '查看详情', route: '/resources' }
}

const handleSuggestionAction = (suggestion) => {
  const action = getSuggestionAction(suggestion)
  router.push(action.route)
}

const handleExportPDF = () => {
  exportToPDF('assessment-report', `学习评估报告_${new Date().toLocaleDateString()}`)
}

const handleExportChart = (type) => {
  if (type === 'radar' && radarChartInstance.value) {
    exportChartImage(radarChartInstance.value, '能力雷达图')
  } else if (type === 'trend' && trendChartInstance.value) {
    exportChartImage(trendChartInstance.value, '学习趋势图')
  } else if (type === 'pie' && pieChartInstance.value) {
    exportChartImage(pieChartInstance.value, '学习活动分布图')
  } else if (type === 'bar' && barChartInstance.value) {
    exportChartImage(barChartInstance.value, '能力对比图')
  }
}

const scoreLevel = computed(() => getScoreLevel(report.value.overall_score || 0))

const runEvaluate = async () => {
  evaluating.value = true
  const taskId = taskStore.addTask({
    name: '学习评估',
    source: '学习报告',
    message: 'AI评估中...'
  })
  try {
    const res = await evaluate({ user_id: userStore.userId })
    report.value = res.data
    taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '评估完成' })
    ElMessage.success('评估完成')
    nextTick(() => { renderRadarChart(); renderPieChart(); renderBarChart(); loadTrendAndRender() })
    loadHistory()
  } catch (e) {
    taskStore.updateTask(taskId, { status: 'failed', message: '评估失败' })
    ElMessage.error('评估失败')
  } finally {
    evaluating.value = false
  }
}

const loadReport = async () => {
  try {
    const res = await getReport({ user_id: userStore.userId })
    report.value = res.data
    nextTick(() => { renderRadarChart(); renderPieChart(); renderBarChart(); loadTrendAndRender() })
    return res.code
  } catch (e) { /* 首次可能无报告 */ }
  return 0
}

const loadHistory = async () => {
  try {
    const res = await getHistory({ user_id: userStore.userId, limit: 10 })
    historyList.value = res.data || []
  } catch (e) {
    historyList.value = []
  }
}

const viewHistoryDetail = async (item) => {
  selectedHistoryId.value = item.id
  try {
    const res = await getReport({ user_id: userStore.userId, assessment_id: item.id })
    if (res.code === 1000) {
      detailReport.value = res.data
    } else {
      detailReport.value = item
    }
  } catch (e) {
    detailReport.value = item
  }
  detailVisible.value = true
}

const loadTrendAndRender = async () => {
  try {
    const res = await getTrend({ user_id: userStore.userId, days: 30 })
    if (res.code === 1000 && res.data) {
      nextTick(() => renderTrendChart(res.data))
    } else {
      nextTick(() => renderTrendChart(null))
    }
  } catch (e) {
    nextTick(() => renderTrendChart(null))
  }
}

const renderRadarChart = async () => {
  if (!radarChartRef.value) return
  const dims = report.value.dimensions || {}
  initRadarChart({
    radar: {
      indicator: [
        { name: '知识掌握', max: 100 },
        { name: '学习效率', max: 100 },
        { name: '资源利用', max: 100 },
        { name: '学习连续性', max: 100 },
        { name: '目标达成', max: 100 },
        { name: '风格匹配', max: 100 }
      ],
      shape: 'polygon',
      radius: '65%'
    },
    series: [{
      type: 'radar',
      data: [{
        value: [
          dims.knowledge || 0,
          dims.efficiency || 0,
          dims.resource_usage || 0,
          dims.continuity || 0,
          dims.goal_achievement || 0,
          dims.style_match || 0
        ],
        name: '评估得分',
        areaStyle: { opacity: 0.2, color: '#1890FF' },
        lineStyle: { color: '#1890FF' },
        itemStyle: { color: '#1890FF' }
      }]
    }]
  })
}

const renderPieChart = async () => {
  if (!pieChartRef.value) return
  const data = activityDistribution.value
  if (!data || data.length === 0) {
    // 无数据时显示空状态
    initPieChart({
      title: {
        text: '暂无学习活动数据',
        subtext: '开始学习后此处将展示活动分布',
        left: 'center',
        top: 'center',
        textStyle: { color: '#909399', fontSize: 14 },
        subtextStyle: { color: '#c0c4cc', fontSize: 12 }
      }
    })
    return
  }
  initPieChart({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', left: 'left', top: 'middle' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['60%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: { borderRadius: 6, borderColor: 'var(--bg-secondary, #fff)', borderWidth: 2 },
      label: { show: true, formatter: '{b}\n{d}%' },
      data: data.map(d => ({ name: d.name, value: d.value }))
    }],
    color: ['#5B8FF9', '#5AD8A6', '#5D7092', '#F6BD16', '#E8684A']
  })
}

const renderBarChart = async () => {
  if (!barChartRef.value) return
  const dims = report.value.dimensions || {}
  const prev = report.value.previous_dimensions || {}
  const labels = Object.keys(DIM_LABELS)
  const currentValues = labels.map(k => dims[k] || 0)
  const prevValues = labels.map(k => prev[k] || 0)
  const hasPrev = labels.some(k => prev[k] > 0)
  const series = [
    {
      name: '当前',
      type: 'bar',
      data: currentValues,
      itemStyle: { color: '#1890FF', borderRadius: [4, 4, 0, 0] },
      barGap: '20%',
      barCategoryGap: '40%'
    }
  ]
  if (hasPrev) {
    series.push({
      name: '上次',
      type: 'bar',
      data: prevValues,
      itemStyle: { color: '#bbb', borderRadius: [4, 4, 0, 0] }
    })
  }
  initBarChart({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: hasPrev ? ['当前', '上次'] : ['当前'], top: 0 },
    grid: { left: 50, right: 20, top: 35, bottom: 50, containLabel: true },
    xAxis: {
      type: 'category',
      data: labels.map(k => DIM_LABELS[k]),
      axisLabel: { interval: 0, rotate: 25, fontSize: 11 }
    },
    yAxis: { type: 'value', max: 100, name: '分数' },
    series
  })
}

const renderTrendChart = async (trendData) => {
  if (!trendChartRef.value) return

  if (trendData && trendData.dates && trendData.dates.length > 0) {
    initTrendChart({
      tooltip: { trigger: 'axis' },
      legend: { data: ['综合评分', '学习活动'] },
      xAxis: { type: 'category', data: trendData.dates },
      yAxis: { type: 'value' },
      series: [
        { name: '综合评分', type: 'line', data: trendData.scores || [], smooth: true },
        { name: '学习活动', type: 'bar', data: trendData.activities || [] }
      ]
    })
  } else {
    initTrendChart({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: ['暂无趋势数据'] },
      yAxis: { type: 'value' },
      series: [{ type: 'line', data: [0] }]
    })
  }
}

onMounted(async () => {
  pageLoading.value = true
  let reportCode = 0
  try {
    const [code] = await Promise.all([loadReport(), loadHistory()])
    reportCode = code
  } catch (e) {
    console.error('加载评估数据失败', e)
  } finally {
    pageLoading.value = false
  }
  // 仅在暂无评估报告时自动触发评估，避免每次进页面都写库
  if (reportCode === 3003) {
    autoEvaluate()
  }
})

const autoEvaluate = async () => {
  evaluating.value = true
  const taskId = taskStore.addTask({
    name: '学习评估',
    source: '学习报告',
    message: '正在自动执行AI评估...'
  })
  try {
    const res = await evaluate({ user_id: userStore.userId })
    report.value = res.data
    taskStore.updateTask(taskId, { status: 'completed', progress: 100, message: '评估完成，报告已更新' })
    nextTick(() => { renderRadarChart(); renderPieChart(); renderBarChart(); loadTrendAndRender() })
    loadHistory()
  } catch (e) {
    taskStore.updateTask(taskId, { status: 'failed', message: '自动评估失败' })
    console.error('自动评估失败', e)
  } finally {
    evaluating.value = false
  }
}
</script>

<style lang="scss" scoped>
.assessment-page { padding: 20px; }
.empty-assessment {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  padding: 60px 0;
}
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.page-header-actions { display: flex; gap: 8px; align-items: center; }
.overview-cards {
  .el-col {
    .el-card {
      height: 100%;
    }
  }

  .stat-card {
    text-align: center;
    min-height: 70px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    padding: 8px 0;
  }
}

.chart-row-equal {
  display: flex;
  align-items: stretch;

  .el-col {
    display: flex;
    flex-direction: column;

    > .el-card {
      flex: 1;
      width: 100%;
      display: flex;
      flex-direction: column;

      :deep(.el-card__body) {
        flex: 1;
        display: flex;
        flex-direction: column;
      }
    }
  }
}

.stat-card .stat-value { font-size: 24px; font-weight: 700; color: $theme-blue; }
.stat-card .stat-value.score.high { color: $success-color; }
.stat-card .stat-value.score.medium { color: $warning-color; }
.stat-card .stat-value.score.low { color: $danger-color; }
.stat-card .stat-label { font-size: 13px; color: $text-secondary; margin-top: 4px; }
.suggestion-item { display: flex; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid $border-lighter; }
.suggestion-item:last-child { border-bottom: none; }
.suggestion-text { flex: 1; }

.habits-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  height: 100%;
}

.habit-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 12px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--el-fill-color-light, #f5f7fa) 0%, var(--el-fill-color, #fff) 100%);
  border: 1px solid var(--el-border-color-lighter, #ebeef5);
  transition: all 0.25s ease;

  &:hover {
    border-color: var(--el-color-primary-light-5, #a0cfff);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    transform: translateY(-1px);
  }
}

.habit-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  flex-shrink: 0;
}

.habit-info {
  min-width: 0;
}

.habit-value {
  font-size: 15px;
  font-weight: 700;
  color: var(--el-text-color-primary, #303133);
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.habit-label {
  font-size: 12px;
  color: var(--el-text-color-secondary, #909399);
  margin-top: 2px;
}

.history-list {
  max-height: 400px;
  overflow-y: auto;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  border-bottom: 1px solid $border-lighter;
  cursor: pointer;
  transition: background 0.2s;
  border-radius: 6px;
}

.history-item:hover {
  background: $bg-primary;
}

.history-item.active {
  background: $theme-blue-light;
  border-color: $theme-blue-border;
}

.history-item:last-child {
  border-bottom: none;
}

.history-left {
  flex: 1;
  min-width: 0;
}

.history-date {
  font-size: 14px;
  font-weight: 500;
  color: $text-primary;
  margin-bottom: 6px;
}

.history-dims {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.dim-tag {
  font-size: 11px;
}

.history-score {
  font-size: 28px;
  font-weight: 700;
  min-width: 60px;
  text-align: right;
}

.history-score.high { color: $success-color; }
.history-score.medium { color: $warning-color; }
.history-score.low { color: $danger-color; }

.detail-content {
  padding: 8px 0;
}

.detail-header {
  text-align: center;
  margin-bottom: 24px;
}

.detail-score {
  font-size: 56px;
  font-weight: 700;
}

.detail-score.high { color: $success-color; }
.detail-score.medium { color: $warning-color; }
.detail-score.low { color: $danger-color; }

.detail-score-label {
  font-size: 14px;
  color: $text-secondary;
  margin-top: 4px;
}

.detail-dims {
  margin-bottom: 20px;
}

.detail-dim-item {
  padding: 8px 0;
}

.detail-dim-label {
  font-size: 13px;
  color: $text-regular;
  display: block;
  margin-bottom: 4px;
}

.detail-section {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid $border-lighter;
}

.detail-section h4 {
  font-size: 14px;
  color: $text-primary;
  margin-bottom: 10px;
}

@media (max-width: 768px) {
  .assessment-page { padding: 12px; }

  .page-header {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }

  .page-header-actions {
    flex-wrap: wrap;
    gap: 6px;
  }

  .overview-cards .el-col {
    width: 50% !important;
    max-width: 50%;
    margin-bottom: 8px;
  }

  .stat-card .stat-value { font-size: 24px; }

  .overview-cards :deep(.el-row) {
    margin-left: 0 !important;
    margin-right: 0 !important;
  }

  .overview-cards :deep(.el-col) {
    padding-left: 4px !important;
    padding-right: 4px !important;
  }

  :deep(.el-row) {
    margin-left: 0 !important;
    margin-right: 0 !important;

    .el-col-12 {
      width: 100% !important;
      max-width: 100%;
      margin-bottom: 12px;
    }
  }

  .chart-row-equal {
    .el-col > .el-card {
      flex: none;
    }
  }

  .suggestion-item {
    flex-wrap: wrap;
    gap: 4px;

    .suggestion-text {
      flex-basis: 100%;
      order: 1;
      margin-left: 24px;
    }
  }

  .history-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .history-score {
    align-self: flex-end;
  }

  .history-dims {
    overflow-x: auto;
    flex-wrap: nowrap;
    padding-bottom: 4px;
  }
}
</style>
