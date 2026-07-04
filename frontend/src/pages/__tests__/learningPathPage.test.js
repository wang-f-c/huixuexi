import { describe, it, expect } from 'vitest'

// 复制自 LearningPathPage.vue 的 buildPreviewNodes 逻辑
const buildPreviewNodes = (nodesList) => {
  return (nodesList || []).slice(0, 3).map(n => ({
    title: n.title || n.knowledge_point || '',
    status: n.status || 'pending'
  }))
}

// 复制自 LearningPathPage.vue 的 getPathProgress 逻辑
const getPathProgress = (path) => {
  if (!path.total_nodes || path.total_nodes === 0) return 0
  const completed = path.completed_nodes || 0
  return Math.round((completed / path.total_nodes) * 100)
}

// 复制自 LearningPathPage.vue 的 getPathProgressLabel 逻辑
const getPathProgressLabel = (path) => {
  const completed = path.completed_nodes || 0
  const total = path.total_nodes || 0
  return `${completed}/${total}`
}

// 计算“更多”数量
const getPreviewMoreCount = (totalNodes) => {
  if (!totalNodes || totalNodes <= 3) return 0
  return totalNodes - 3
}

describe('buildPreviewNodes', () => {
  it('应返回空数组当输入为空', () => {
    expect(buildPreviewNodes([])).toEqual([])
  })

  it('应返回空数组当输入为 null/undefined', () => {
    expect(buildPreviewNodes(null)).toEqual([])
    expect(buildPreviewNodes(undefined)).toEqual([])
  })

  it('应返回最多3个节点', () => {
    const nodes = [
      { title: '节点1', status: 'completed' },
      { title: '节点2', status: 'in_progress' },
      { title: '节点3', status: 'pending' },
      { title: '节点4', status: 'pending' },
      { title: '节点5', status: 'pending' }
    ]
    const result = buildPreviewNodes(nodes)
    expect(result).toHaveLength(3)
    expect(result[0].title).toBe('节点1')
    expect(result[2].title).toBe('节点3')
  })

  it('当节点数少于3时应返回全部节点', () => {
    const nodes = [
      { title: '节点1', status: 'completed' },
      { title: '节点2', status: 'in_progress' }
    ]
    const result = buildPreviewNodes(nodes)
    expect(result).toHaveLength(2)
  })

  it('当 title 为空时应回退到 knowledge_point', () => {
    const nodes = [
      { title: '', knowledge_point: '知识点A', status: 'completed' }
    ]
    const result = buildPreviewNodes(nodes)
    expect(result[0].title).toBe('知识点A')
  })

  it('当 title 和 knowledge_point 都为空时应返回空字符串', () => {
    const nodes = [{ status: 'pending' }]
    const result = buildPreviewNodes(nodes)
    expect(result[0].title).toBe('')
  })

  it('当 status 为空时默认为 pending', () => {
    const nodes = [{ title: '节点1' }]
    const result = buildPreviewNodes(nodes)
    expect(result[0].status).toBe('pending')
  })

  it('应保留原始 status 值', () => {
    const nodes = [
      { title: '节点1', status: 'completed' },
      { title: '节点2', status: 'in_progress' },
      { title: '节点3', status: 'pending' }
    ]
    const result = buildPreviewNodes(nodes)
    expect(result[0].status).toBe('completed')
    expect(result[1].status).toBe('in_progress')
    expect(result[2].status).toBe('pending')
  })
})

describe('getPreviewMoreCount', () => {
  it('当节点数 <= 3 时返回 0', () => {
    expect(getPreviewMoreCount(0)).toBe(0)
    expect(getPreviewMoreCount(1)).toBe(0)
    expect(getPreviewMoreCount(2)).toBe(0)
    expect(getPreviewMoreCount(3)).toBe(0)
  })

  it('当节点数 > 3 时返回超出部分数量', () => {
    expect(getPreviewMoreCount(4)).toBe(1)
    expect(getPreviewMoreCount(5)).toBe(2)
    expect(getPreviewMoreCount(10)).toBe(7)
  })

  it('当节点数为空/无效时返回 0', () => {
    expect(getPreviewMoreCount(null)).toBe(0)
    expect(getPreviewMoreCount(undefined)).toBe(0)
  })
})

describe('getPathProgress', () => {
  it('当 total_nodes 为 0 时返回 0', () => {
    expect(getPathProgress({ total_nodes: 0, completed_nodes: 0 })).toBe(0)
  })

  it('当 total_nodes 缺失时返回 0', () => {
    expect(getPathProgress({ completed_nodes: 3 })).toBe(0)
  })

  it('应正确计算完成百分比', () => {
    expect(getPathProgress({ total_nodes: 10, completed_nodes: 5 })).toBe(50)
    expect(getPathProgress({ total_nodes: 4, completed_nodes: 1 })).toBe(25)
    expect(getPathProgress({ total_nodes: 3, completed_nodes: 3 })).toBe(100)
  })

  it('当 completed_nodes 缺失时按 0 处理', () => {
    expect(getPathProgress({ total_nodes: 5 })).toBe(0)
  })
})

describe('getPathProgressLabel', () => {
  it('应返回 completed/total 格式', () => {
    expect(getPathProgressLabel({ total_nodes: 10, completed_nodes: 3 })).toBe('3/10')
  })

  it('当字段缺失时按 0 处理', () => {
    expect(getPathProgressLabel({})).toBe('0/0')
    expect(getPathProgressLabel({ total_nodes: 5 })).toBe('0/5')
  })
})

// ========== nodeStages 阶段分组逻辑测试 ==========

const STAGE_SIZE = 4

// 复制自 LearningPathPage.vue 的 nodeStages 计算逻辑
const computeNodeStages = (nodesList) => {
  const sorted = [...nodesList].sort((a, b) => (a.node_order || 0) - (b.node_order || 0))
  const hasStageName = sorted.some(n => n.stage_name)

  if (hasStageName) {
    const stageMap = new Map()
    for (const node of sorted) {
      const name = node.stage_name || '未分组'
      if (!stageMap.has(name)) stageMap.set(name, [])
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
}

describe('computeNodeStages - 按 stage_name 分组', () => {
  it('当节点有 stage_name 时应按阶段名分组', () => {
    const nodes = [
      { id: 1, node_order: 1, title: 'A', stage_name: '基础入门', status: 'completed' },
      { id: 2, node_order: 2, title: 'B', stage_name: '基础入门', status: 'completed' },
      { id: 3, node_order: 3, title: 'C', stage_name: '核心原理', status: 'pending' },
      { id: 4, node_order: 4, title: 'D', stage_name: '核心原理', status: 'in_progress' },
      { id: 5, node_order: 5, title: 'E', stage_name: '实战应用', status: 'pending' }
    ]
    const stages = computeNodeStages(nodes)
    expect(stages).toHaveLength(3)
    expect(stages[0].title).toBe('基础入门')
    expect(stages[0].nodes).toHaveLength(2)
    expect(stages[0].completed).toBe(2)
    expect(stages[1].title).toBe('核心原理')
    expect(stages[1].completed).toBe(0)
    expect(stages[2].title).toBe('实战应用')
    expect(stages[2].nodes).toHaveLength(1)
  })

  it('应正确计算步骤范围', () => {
    const nodes = [
      { id: 1, node_order: 1, title: 'A', stage_name: '阶段A' },
      { id: 2, node_order: 2, title: 'B', stage_name: '阶段A' },
      { id: 3, node_order: 3, title: 'C', stage_name: '阶段B' }
    ]
    const stages = computeNodeStages(nodes)
    expect(stages[0].range).toBe('步骤 1 - 2')
    expect(stages[1].range).toBe('步骤 3 - 3')
  })

  it('应按 node_order 排序后再分组', () => {
    const nodes = [
      { id: 3, node_order: 3, title: 'C', stage_name: '阶段B' },
      { id: 1, node_order: 1, title: 'A', stage_name: '阶段A' },
      { id: 2, node_order: 2, title: 'B', stage_name: '阶段A' }
    ]
    const stages = computeNodeStages(nodes)
    expect(stages[0].title).toBe('阶段A')
    expect(stages[0].nodes[0].node_order).toBe(1)
    expect(stages[0].nodes[1].node_order).toBe(2)
    expect(stages[1].title).toBe('阶段B')
  })

  it('stage key 应从 1 递增', () => {
    const nodes = [
      { id: 1, node_order: 1, title: 'A', stage_name: 'X' },
      { id: 2, node_order: 2, title: 'B', stage_name: 'Y' },
      { id: 3, node_order: 3, title: 'C', stage_name: 'Z' }
    ]
    const stages = computeNodeStages(nodes)
    expect(stages[0].key).toBe('stage-1')
    expect(stages[1].key).toBe('stage-2')
    expect(stages[2].key).toBe('stage-3')
  })
})

describe('computeNodeStages - 降级为每4个一组', () => {
  it('当节点无 stage_name 时应每4个为一组', () => {
    const nodes = Array.from({ length: 10 }, (_, i) => ({
      id: i + 1, node_order: i + 1, title: `N${i + 1}`, status: 'pending'
    }))
    const stages = computeNodeStages(nodes)
    expect(stages).toHaveLength(3)
    expect(stages[0].nodes).toHaveLength(4)
    expect(stages[1].nodes).toHaveLength(4)
    expect(stages[2].nodes).toHaveLength(2)
    expect(stages[0].title).toBe('阶段 1')
    expect(stages[1].title).toBe('阶段 2')
    expect(stages[2].title).toBe('阶段 3')
  })

  it('当节点数不足4个时应只有一个阶段', () => {
    const nodes = [
      { id: 1, node_order: 1, title: 'A', status: 'completed' },
      { id: 2, node_order: 2, title: 'B', status: 'pending' }
    ]
    const stages = computeNodeStages(nodes)
    expect(stages).toHaveLength(1)
    expect(stages[0].total).toBe(2)
    expect(stages[0].completed).toBe(1)
  })

  it('空节点列表应返回空数组', () => {
    expect(computeNodeStages([])).toEqual([])
  })
})

// ========== 流程图阶段外框（group 节点）计算逻辑测试 ==========

const STAGE_PADDING = 24
const STAGE_HEADER_HEIGHT = 32

// 复制自 LearningPathPage.vue buildDagData 中的 group 边界计算
const computeGroupBox = (positions) => {
  if (!positions || positions.length === 0) return null
  const minX = Math.min(...positions.map(p => p.x - p.width / 2))
  const maxX = Math.max(...positions.map(p => p.x + p.width / 2))
  const minY = Math.min(...positions.map(p => p.y - p.height / 2))
  const maxY = Math.max(...positions.map(p => p.y + p.height / 2))
  return {
    x: minX - STAGE_PADDING,
    y: minY - STAGE_PADDING - STAGE_HEADER_HEIGHT,
    width: (maxX - minX) + STAGE_PADDING * 2,
    height: (maxY - minY) + STAGE_PADDING * 2 + STAGE_HEADER_HEIGHT
  }
}

// 复制自 LearningPathPage.vue buildDagData 中的子节点偏移计算
const computeChildOffset = (nodePos, groupBox) => ({
  offsetX: nodePos.x - nodePos.width / 2 - groupBox.x,
  offsetY: nodePos.y - nodePos.height / 2 - groupBox.y
})

describe('computeGroupBox - 阶段外框边界', () => {
  it('单个节点应生成包含 padding 和 header 的边框', () => {
    const positions = [{ x: 100, y: 50, width: 180, height: 50 }]
    const box = computeGroupBox(positions)
    // minX = 100-90=10, maxX=100+90=190, minY=50-25=25, maxY=50+25=75
    expect(box.x).toBe(10 - STAGE_PADDING)            // -14
    expect(box.y).toBe(25 - STAGE_PADDING - STAGE_HEADER_HEIGHT) // -31
    expect(box.width).toBe(180 + STAGE_PADDING * 2)   // 228
    expect(box.height).toBe(50 + STAGE_PADDING * 2 + STAGE_HEADER_HEIGHT) // 130
  })

  it('多个节点应包围所有节点', () => {
    const positions = [
      { x: 100, y: 50, width: 180, height: 50 },
      { x: 100, y: 150, width: 180, height: 50 },
      { x: 100, y: 250, width: 180, height: 50 }
    ]
    const box = computeGroupBox(positions)
    // minY=25, maxY=275 → height = 250 + 48 + 32 = 330
    expect(box.height).toBe(250 + STAGE_PADDING * 2 + STAGE_HEADER_HEIGHT)
    expect(box.width).toBe(180 + STAGE_PADDING * 2)
  })

  it('水平排列节点应正确计算宽度', () => {
    const positions = [
      { x: 0, y: 0, width: 100, height: 50 },
      { x: 200, y: 0, width: 100, height: 50 }
    ]
    const box = computeGroupBox(positions)
    // minX = -50, maxX = 250, spanX = 300
    expect(box.width).toBe(300 + STAGE_PADDING * 2)
  })

  it('空列表应返回 null', () => {
    expect(computeGroupBox([])).toBeNull()
    expect(computeGroupBox(null)).toBeNull()
  })
})

describe('computeChildOffset - 子节点相对偏移', () => {
  it('子节点偏移应相对于 group 左上角', () => {
    const nodePos = { x: 100, y: 50, width: 180, height: 50 }
    const groupBox = { x: -14, y: -31, width: 228, height: 130 }
    const offset = computeChildOffset(nodePos, groupBox)
    // offsetX = 100 - 90 - (-14) = 24
    // offsetY = 50 - 25 - (-31) = 56
    expect(offset.offsetX).toBe(24)
    expect(offset.offsetY).toBe(56)
  })

  it('偏移加上节点宽高不应超出 group 边界', () => {
    const positions = [{ x: 100, y: 50, width: 180, height: 50 }]
    const box = computeGroupBox(positions)
    const offset = computeChildOffset(positions[0], box)
    // 子节点右下角相对 group 的位置
    const rightEdge = offset.offsetX + positions[0].width
    const bottomEdge = offset.offsetY + positions[0].height
    expect(rightEdge).toBeLessThanOrEqual(box.width)
    expect(bottomEdge).toBeLessThanOrEqual(box.height)
    // 子节点不应在 group 之外（左上角 ≥ 0）
    expect(offset.offsetX).toBeGreaterThanOrEqual(0)
    expect(offset.offsetY).toBeGreaterThanOrEqual(0)
  })
})

// ========== 学习节点按钮状态判断逻辑测试 ==========

// 复制自 LearningPathPage.vue 的节点按钮显示逻辑
const getNodeButtons = (node) => {
  const buttons = []
  if (node.status === 'pending') buttons.push({ text: '开始学习', action: 'startNode' })
  if (node.status === 'in_progress') {
    buttons.push({ text: '继续学习', action: 'startNode' })
    buttons.push({ text: '完成学习', action: 'completeNode' })
  }
  if (node.status === 'completed') {
    // 完成后无学习按钮
  }
  if (node.resource_ids) {
    try {
      const ids = JSON.parse(node.resource_ids || '[]')
      if (ids.length > 0) buttons.push({ text: `查看资源 (${ids.length})`, action: 'viewNodeResources' })
    } catch { /* ignore */ }
  }
  buttons.push({ text: '编辑', action: 'openEditNodeDialog' })
  return buttons
}

describe('getNodeButtons - 节点按钮状态判断', () => {
  it('pending 节点应显示"开始学习"按钮', () => {
    const buttons = getNodeButtons({ status: 'pending' })
    expect(buttons.some(b => b.text === '开始学习')).toBe(true)
    expect(buttons.some(b => b.text === '继续学习')).toBe(false)
    expect(buttons.some(b => b.text === '完成学习')).toBe(false)
  })

  it('in_progress 节点应显示"继续学习"和"完成学习"两个按钮', () => {
    const buttons = getNodeButtons({ status: 'in_progress' })
    expect(buttons.some(b => b.text === '继续学习')).toBe(true)
    expect(buttons.some(b => b.text === '完成学习')).toBe(true)
    expect(buttons.some(b => b.text === '开始学习')).toBe(false)
  })

  it('completed 节点不应显示学习相关按钮', () => {
    const buttons = getNodeButtons({ status: 'completed' })
    expect(buttons.some(b => b.text === '开始学习')).toBe(false)
    expect(buttons.some(b => b.text === '继续学习')).toBe(false)
    expect(buttons.some(b => b.text === '完成学习')).toBe(false)
  })

  it('节点带 resource_ids 应显示"查看资源"按钮', () => {
    const buttons = getNodeButtons({ status: 'pending', resource_ids: '[1,2,3]' })
    expect(buttons.some(b => b.text === '查看资源 (3)')).toBe(true)
  })

  it('所有节点都应有"编辑"按钮', () => {
    expect(getNodeButtons({ status: 'pending' }).some(b => b.text === '编辑')).toBe(true)
    expect(getNodeButtons({ status: 'in_progress' }).some(b => b.text === '编辑')).toBe(true)
    expect(getNodeButtons({ status: 'completed' }).some(b => b.text === '编辑')).toBe(true)
  })
})
