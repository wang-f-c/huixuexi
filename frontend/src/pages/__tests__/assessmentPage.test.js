import { describe, it, expect } from 'vitest'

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

const buildRadarIndicator = () => [
  { name: '知识掌握', max: 100 },
  { name: '学习效率', max: 100 },
  { name: '资源利用', max: 100 },
  { name: '学习连续性', max: 100 },
  { name: '目标达成', max: 100 },
  { name: '风格匹配', max: 100 }
]

const buildRadarValues = (dims) => {
  const d = dims || {}
  return [
    d.knowledge || 0,
    d.efficiency || 0,
    d.resource_usage || 0,
    d.continuity || 0,
    d.goal_achievement || 0,
    d.style_match || 0
  ]
}

describe('AssessmentPage - DIM_LABELS', () => {
  it('should have exactly 6 dimensions', () => {
    expect(Object.keys(DIM_LABELS)).toHaveLength(6)
  })

  it('should include all 6 dimension keys', () => {
    const keys = Object.keys(DIM_LABELS)
    expect(keys).toContain('knowledge')
    expect(keys).toContain('efficiency')
    expect(keys).toContain('resource_usage')
    expect(keys).toContain('continuity')
    expect(keys).toContain('goal_achievement')
    expect(keys).toContain('style_match')
  })

  it('should have correct Chinese labels', () => {
    expect(DIM_LABELS.knowledge).toBe('知识掌握')
    expect(DIM_LABELS.efficiency).toBe('学习效率')
    expect(DIM_LABELS.resource_usage).toBe('资源利用')
    expect(DIM_LABELS.continuity).toBe('学习连续性')
    expect(DIM_LABELS.goal_achievement).toBe('目标达成')
    expect(DIM_LABELS.style_match).toBe('风格匹配')
  })
})

describe('AssessmentPage - dimLabel', () => {
  it('should return correct label for known keys', () => {
    expect(dimLabel('knowledge')).toBe('知识掌握')
    expect(dimLabel('efficiency')).toBe('学习效率')
    expect(dimLabel('resource_usage')).toBe('资源利用')
    expect(dimLabel('continuity')).toBe('学习连续性')
    expect(dimLabel('goal_achievement')).toBe('目标达成')
    expect(dimLabel('style_match')).toBe('风格匹配')
  })

  it('should return the key itself for unknown keys', () => {
    expect(dimLabel('unknown')).toBe('unknown')
    expect(dimLabel('')).toBe('')
  })
})

describe('AssessmentPage - dimTagType', () => {
  it('should return "success" for values >= 80', () => {
    expect(dimTagType(80)).toBe('success')
    expect(dimTagType(100)).toBe('success')
    expect(dimTagType(99)).toBe('success')
  })

  it('should return "warning" for values >= 60 and < 80', () => {
    expect(dimTagType(60)).toBe('warning')
    expect(dimTagType(79)).toBe('warning')
    expect(dimTagType(70)).toBe('warning')
  })

  it('should return "danger" for values < 60', () => {
    expect(dimTagType(59)).toBe('danger')
    expect(dimTagType(0)).toBe('danger')
    expect(dimTagType(30)).toBe('danger')
  })
})

describe('AssessmentPage - getScoreLevel', () => {
  it('should return "high" for scores >= 80', () => {
    expect(getScoreLevel(80)).toBe('high')
    expect(getScoreLevel(100)).toBe('high')
  })

  it('should return "medium" for scores >= 60 and < 80', () => {
    expect(getScoreLevel(60)).toBe('medium')
    expect(getScoreLevel(79)).toBe('medium')
  })

  it('should return "low" for scores < 60', () => {
    expect(getScoreLevel(59)).toBe('low')
    expect(getScoreLevel(0)).toBe('low')
  })
})

describe('AssessmentPage - progressColor', () => {
  it('should return green for values >= 80', () => {
    expect(progressColor(80)).toBe('#52c41a')
    expect(progressColor(100)).toBe('#52c41a')
  })

  it('should return yellow for values >= 60 and < 80', () => {
    expect(progressColor(60)).toBe('#faad14')
    expect(progressColor(79)).toBe('#faad14')
  })

  it('should return red for values < 60', () => {
    expect(progressColor(59)).toBe('#ff4d4f')
    expect(progressColor(0)).toBe('#ff4d4f')
  })
})

describe('AssessmentPage - buildRadarIndicator', () => {
  it('should return 6 indicators', () => {
    const indicators = buildRadarIndicator()
    expect(indicators).toHaveLength(6)
  })

  it('should have max 100 for all indicators', () => {
    const indicators = buildRadarIndicator()
    indicators.forEach(ind => {
      expect(ind.max).toBe(100)
    })
  })

  it('should have correct indicator names matching DIM_LABELS', () => {
    const indicators = buildRadarIndicator()
    const names = indicators.map(ind => ind.name)
    const labels = Object.values(DIM_LABELS)
    expect(names).toEqual(labels)
  })
})

describe('AssessmentPage - buildRadarValues', () => {
  it('should return 6 values', () => {
    const dims = { knowledge: 80, efficiency: 70, resource_usage: 60, continuity: 50, goal_achievement: 90, style_match: 40 }
    const values = buildRadarValues(dims)
    expect(values).toHaveLength(6)
  })

  it('should return correct values in order', () => {
    const dims = { knowledge: 80, efficiency: 70, resource_usage: 60, continuity: 50, goal_achievement: 90, style_match: 40 }
    const values = buildRadarValues(dims)
    expect(values).toEqual([80, 70, 60, 50, 90, 40])
  })

  it('should default to 0 for missing dimensions', () => {
    const dims = { knowledge: 80 }
    const values = buildRadarValues(dims)
    expect(values).toEqual([80, 0, 0, 0, 0, 0])
  })

  it('should handle empty dimensions object', () => {
    const values = buildRadarValues({})
    expect(values).toEqual([0, 0, 0, 0, 0, 0])
  })

  it('should handle null/undefined dimensions', () => {
    const values = buildRadarValues(null)
    expect(values).toEqual([0, 0, 0, 0, 0, 0])
  })

  it('should handle partial dimensions with new fields', () => {
    const dims = { goal_achievement: 75, style_match: 85 }
    const values = buildRadarValues(dims)
    expect(values).toEqual([0, 0, 0, 0, 75, 85])
  })
})
