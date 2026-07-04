<template>
  <div class="mindmap-viewer">
    <div class="mindmap-toolbar">
      <el-button size="small" @click="zoomIn" title="放大">
        <el-icon><ZoomIn /></el-icon>
      </el-button>
      <el-button size="small" @click="zoomOut" title="缩小">
        <el-icon><ZoomOut /></el-icon>
      </el-button>
      <el-button size="small" @click="resetZoom" title="重置">
        <el-icon><FullScreen /></el-icon>
      </el-button>
      <el-button size="small" @click="exportSVG" title="导出SVG">
        <el-icon><Download /></el-icon>
      </el-button>
    </div>
    <div class="mindmap-container">
      <div v-if="mindmapLoading" class="mindmap-loading">
        <el-icon class="mindmap-loading-icon" :size="32"><Loading /></el-icon>
        <p>思维导图组件加载中...</p>
      </div>
      <div v-if="mindmapError" class="mindmap-error">
        <p>{{ mindmapError }}</p>
        <el-button size="small" type="primary" @click="retryRender">重新加载</el-button>
      </div>
      <div ref="mindmapTargetRef" class="mindmap-target"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { ZoomIn, ZoomOut, FullScreen, Download } from '@element-plus/icons-vue'

const props = defineProps({
  content: { type: String, default: '' }
})

let Markmap = null
let Transformer = null
let markmapInstance = null

const mindmapTargetRef = ref(null)
const mindmapLoading = ref(false)
const mindmapError = ref('')

const loadMarkmapModules = async () => {
  if (!Markmap) {
    const markmapView = await import('markmap-view')
    Markmap = markmapView.Markmap
  }
  if (!Transformer) {
    const markmapLib = await import('markmap-lib')
    Transformer = markmapLib.Transformer
  }
}

const preprocessMindmapContent = (content) => {
  if (!content) return '# 思维导图'

  let cleanContent = content
  const sepIdx = cleanContent.indexOf('\n---\n')
  if (sepIdx > 0) cleanContent = cleanContent.substring(0, sepIdx)

  cleanContent = cleanContent.replace(/```markdown\s*/gi, '').replace(/```\s*/g, '').trim()

  const hasHeadings = /^#{1,6}\s/m.test(cleanContent)
  if (hasHeadings) return cleanContent

  const lines = cleanContent.split('\n').filter(line => line.trim())
  if (lines.length === 0) return '# 思维导图'

  const labelPatterns = /^(定义|特点|类型|操作|应用场景|常见操作|实现方式|表示方法|子领域)/
  const hasLabelPattern = lines.some(l => labelPatterns.test(l.trim()))

  if (hasLabelPattern) {
    return buildMindmapFromStructuredText(lines)
  }

  const hasListMarkers = lines.some(l => /^(\s*[-*]\s|\s*\d+[.、)]\s)/.test(l))
  if (hasListMarkers) {
    return buildMindmapFromList(lines)
  }

  let result = '# 思维导图\n'
  for (const line of lines) {
    const trimmed = line.trim()
    if (trimmed) result += `## ${trimmed}\n`
  }
  return result
}

const buildMindmapFromStructuredText = (lines) => {
  const labelPatterns = /^(定义|特点|类型|操作|应用场景|常见操作|实现方式|表示方法|子领域)/
  const labelMap = {
    '定义': '定义', '特点': '特点', '类型': '类型', '操作': '操作',
    '应用场景': '应用场景', '常见操作': '常见操作', '实现方式': '实现方式',
    '表示方法': '表示方法', '子领域': ''
  }

  const topics = []
  let currentTopic = null

  for (const line of lines) {
    const trimmed = line.trim()
    const labelMatch = trimmed.match(labelPatterns)

    if (labelMatch) {
      const label = labelMatch[1]
      const value = trimmed.replace(labelPatterns, '').replace(/^[:：]\s*/, '').trim()
      if (currentTopic) {
        currentTopic.details.push({ label: labelMap[label] || label, value })
      }
    } else {
      if (currentTopic) topics.push(currentTopic)
      currentTopic = { name: trimmed, details: [] }
    }
  }
  if (currentTopic) topics.push(currentTopic)

  if (topics.length === 0) return '# 思维导图'

  let rootName = '知识体系'
  const parentTopics = topics.filter(t => t.name.startsWith('子领域'))
  const childTopics = topics.filter(t => !t.name.startsWith('子领域'))

  let result = `# ${rootName}\n`

  if (parentTopics.length > 0 && childTopics.length > 0) {
    for (const parent of parentTopics) {
      const parentName = parent.name.replace(/^子领域[\d.]*[：:]*\s*/, '').trim() || parent.name
      result += `## ${parentName}\n`
      for (const child of childTopics) {
        result += `### ${child.name}\n`
        for (const detail of child.details) {
          if (detail.value) {
            result += `#### ${detail.label}：${detail.value}\n`
          } else {
            result += `#### ${detail.label}\n`
          }
        }
      }
    }
  } else {
    for (const topic of topics) {
      result += `## ${topic.name}\n`
      for (const detail of topic.details) {
        if (detail.value) {
          result += `### ${detail.label}：${detail.value}\n`
        } else {
          result += `### ${detail.label}\n`
        }
      }
    }
  }

  return result
}

const buildMindmapFromList = (lines) => {
  let result = '# 思维导图\n'
  for (const line of lines) {
    const trimmed = line.trim()
    const indent = line.length - line.trimStart().length
    const listMatch = trimmed.match(/^[-*]\s+(.+)/) || trimmed.match(/^\d+[.、)]\s+(.+)/)
    if (listMatch) {
      const text = listMatch[1]
      if (indent === 0) {
        result += `## ${text}\n`
      } else if (indent <= 4) {
        result += `### ${text}\n`
      } else {
        result += `#### ${text}\n`
      }
    } else if (trimmed.length > 0 && !trimmed.startsWith('#')) {
      result += `## ${trimmed}\n`
    }
  }
  return result
}

const renderMindmap = async (retryCount = 0) => {
  const target = mindmapTargetRef.value
  if (!target) return

  try {
    mindmapLoading.value = true
    mindmapError.value = ''
    await loadMarkmapModules()

    // 强制触发重排，确保容器尺寸已更新
    void target.offsetHeight

    const rect = target.getBoundingClientRect()
    if (rect.width === 0 || rect.height === 0) {
      if (retryCount < 5) {
        setTimeout(() => renderMindmap(retryCount + 1), 300)
        return
      }
      mindmapLoading.value = false
      mindmapError.value = '容器未就绪，思维导图渲染失败'
      return
    }

    let cleanContent = props.content || ''
    cleanContent = preprocessMindmapContent(cleanContent)

    const transformer = new Transformer()
    const { root } = transformer.transform(cleanContent)

    if (markmapInstance) {
      try { markmapInstance.destroy() } catch {}
      markmapInstance = null
    }

    while (target.firstChild) {
      target.removeChild(target.firstChild)
    }

    const svgEl = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
    svgEl.setAttribute('width', '100%')
    svgEl.setAttribute('height', '100%')
    svgEl.style.width = '100%'
    svgEl.style.height = '100%'
    target.appendChild(svgEl)

    markmapInstance = Markmap.create(svgEl, {
      color: (node) => {
        const colors = ['#1890ff', '#52c41a', '#faad14', '#f5222d', '#722ed1', '#13c2c2']
        return colors[node.state?.depth % colors.length] || '#1890ff'
      },
      duration: 500,
      maxWidth: 300,
      paddingX: 16,
      autoFit: true
    }, root)

    mindmapLoading.value = false

    setTimeout(() => {
      if (markmapInstance) markmapInstance.fit()
    }, 300)
  } catch (e) {
    mindmapLoading.value = false
    console.error('思维导图渲染失败:', e)
    mindmapError.value = '思维导图渲染失败：' + (e.message || '未知错误')
  }
}

const retryRender = () => {
  // 强制触发重排
  const target = mindmapTargetRef.value
  if (target) void target.offsetHeight
  renderMindmap()
}

const zoomIn = () => {
  if (markmapInstance) {
    const svg = markmapInstance.svg
    const currentScale = svg.attr('data-scale') || 1
    const newScale = parseFloat(currentScale) * 1.2
    svg.attr('data-scale', newScale)
    svg.style('transform', `scale(${newScale})`)
  }
}

const zoomOut = () => {
  if (markmapInstance) {
    const svg = markmapInstance.svg
    const currentScale = svg.attr('data-scale') || 1
    const newScale = parseFloat(currentScale) / 1.2
    svg.attr('data-scale', newScale)
    svg.style('transform', `scale(${newScale})`)
  }
}

const resetZoom = () => {
  if (markmapInstance) markmapInstance.fit()
}

const exportSVG = () => {
  const target = mindmapTargetRef.value
  if (!target) return
  const svgEl = target.querySelector('svg')
  if (!svgEl) return
  const svgData = new XMLSerializer().serializeToString(svgEl)
  const blob = new Blob([svgData], { type: 'image/svg+xml' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'mindmap.svg'
  a.click()
  URL.revokeObjectURL(url)
}

watch(() => props.content, () => {
  if (props.content) nextTick(() => renderMindmap())
})

onMounted(() => {
  if (props.content) nextTick(() => renderMindmap())
})

onUnmounted(() => {
  if (markmapInstance) {
    try { markmapInstance.destroy() } catch {}
    markmapInstance = null
  }
})
</script>

<style lang="scss" scoped>
.mindmap-viewer {
  .mindmap-toolbar {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 4px 8px;
    background: $bg-primary;
    border-radius: 8px 8px 0 0;
    border-bottom: 1px solid $border-color;

    :deep(.el-button) {
      padding: 4px 8px;
      font-size: 12px;
    }
  }

  .mindmap-container {
    width: 100%;
    height: 100%;
    min-height: 400px;
    border-radius: 0 0 8px 8px;
    background: $bg-tertiary;
    overflow: hidden;
    position: relative;

    .mindmap-loading {
      position: absolute;
      top: 0; left: 0; right: 0; bottom: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: $text-secondary;
      z-index: 2;

      .mindmap-loading-icon {
        animation: spin 1s linear infinite;
        color: $theme-blue;
      }

      p { margin-top: 12px; font-size: 14px; }
    }

    .mindmap-error {
      position: absolute;
      top: 0; left: 0; right: 0; bottom: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: $text-secondary;
      z-index: 2;

      p { margin-bottom: 12px; font-size: 14px; }
    }

    .mindmap-target {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      width: 100%;
      height: 100%;

      :deep(svg) {
        width: 100%;
        height: 100%;
      }
    }
  }
}

@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
</style>
