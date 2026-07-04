import { describe, it, expect } from 'vitest'

// 复制 DashboardPage 中的映射逻辑进行单元测试
const mapKnowledgeLevel = (level) => {
  if (!level) return 50
  if (level.includes('初级') || level.includes('入门')) return 30
  if (level.includes('中级') || level.includes('进阶')) return 60
  if (level.includes('高级') || level.includes('精通')) return 90
  return 50
}

const mapLearningPace = (pace) => {
  if (!pace) return 50
  if (pace.includes('慢')) return 30
  if (pace.includes('快')) return 90
  if (pace.includes('中')) return 60
  return 50
}

const mapCognitiveStyle = (style) => {
  if (!style) return 50
  if (style.includes('视觉')) return 70
  if (style.includes('听觉')) return 65
  if (style.includes('动手')) return 75
  if (style.includes('理论')) return 60
  if (style.includes('实践')) return 75
  return 50
}

const buildRadarValues = (p) => {
  const profile = p || {}
  return [
    mapKnowledgeLevel(profile.knowledge_level),
    mapLearningPace(profile.learning_pace),
    mapCognitiveStyle(profile.cognitive_style),
    Math.min((profile.learning_goals?.length || 0) * 20 + 20, 100),
    Math.min((profile.interests?.length || 0) * 15 + 30, 100),
    Math.max(100 - (profile.error_patterns?.length || 0) * 20, 20)
  ]
}

const RADAR_INDICATORS = [
  { name: '知识水平', max: 100 },
  { name: '学习节奏', max: 100 },
  { name: '认知风格', max: 100 },
  { name: '目标专注', max: 100 },
  { name: '兴趣广度', max: 100 },
  { name: '学习稳定', max: 100 }
]

describe('DashboardPage - mapKnowledgeLevel', () => {
  it('should return 30 for 初级/入门', () => {
    expect(mapKnowledgeLevel('初级')).toBe(30)
    expect(mapKnowledgeLevel('入门')).toBe(30)
    expect(mapKnowledgeLevel('初级水平')).toBe(30)
  })

  it('should return 60 for 中级/进阶', () => {
    expect(mapKnowledgeLevel('中级')).toBe(60)
    expect(mapKnowledgeLevel('进阶')).toBe(60)
  })

  it('should return 90 for 高级/精通', () => {
    expect(mapKnowledgeLevel('高级')).toBe(90)
    expect(mapKnowledgeLevel('精通')).toBe(90)
  })

  it('should return 50 for unknown values', () => {
    expect(mapKnowledgeLevel('专家')).toBe(50)
    expect(mapKnowledgeLevel('未知')).toBe(50)
  })

  it('should return 50 for null/undefined/empty', () => {
    expect(mapKnowledgeLevel(null)).toBe(50)
    expect(mapKnowledgeLevel(undefined)).toBe(50)
    expect(mapKnowledgeLevel('')).toBe(50)
  })
})

describe('DashboardPage - mapLearningPace', () => {
  it('should return 30 for 慢/慢速', () => {
    expect(mapLearningPace('慢')).toBe(30)
    expect(mapLearningPace('慢速')).toBe(30)
  })

  it('should return 60 for 中/中速', () => {
    expect(mapLearningPace('中')).toBe(60)
    expect(mapLearningPace('中速')).toBe(60)
  })

  it('should return 90 for 快/快速', () => {
    expect(mapLearningPace('快')).toBe(90)
    expect(mapLearningPace('快速')).toBe(90)
  })

  it('should return 50 for unknown values', () => {
    expect(mapLearningPace('未知')).toBe(50)
  })

  it('should return 50 for null/undefined/empty', () => {
    expect(mapLearningPace(null)).toBe(50)
    expect(mapLearningPace(undefined)).toBe(50)
    expect(mapLearningPace('')).toBe(50)
  })
})

describe('DashboardPage - mapCognitiveStyle', () => {
  it('should return 70 for 视觉', () => {
    expect(mapCognitiveStyle('视觉')).toBe(70)
    expect(mapCognitiveStyle('视觉型')).toBe(70)
  })

  it('should return 65 for 听觉', () => {
    expect(mapCognitiveStyle('听觉')).toBe(65)
  })

  it('should return 75 for 动手', () => {
    expect(mapCognitiveStyle('动手')).toBe(75)
  })

  it('should return 60 for 理论', () => {
    expect(mapCognitiveStyle('理论')).toBe(60)
  })

  it('should return 75 for 实践', () => {
    expect(mapCognitiveStyle('实践')).toBe(75)
  })

  it('should return 50 for unknown values', () => {
    expect(mapCognitiveStyle('未知')).toBe(50)
  })

  it('should return 50 for null/undefined/empty', () => {
    expect(mapCognitiveStyle(null)).toBe(50)
    expect(mapCognitiveStyle(undefined)).toBe(50)
    expect(mapCognitiveStyle('')).toBe(50)
  })
})

describe('DashboardPage - RADAR_INDICATORS', () => {
  it('should have exactly 6 dimensions', () => {
    expect(RADAR_INDICATORS).toHaveLength(6)
  })

  it('should have max 100 for all indicators', () => {
    RADAR_INDICATORS.forEach(ind => {
      expect(ind.max).toBe(100)
    })
  })

  it('should have correct dimension names', () => {
    const names = RADAR_INDICATORS.map(ind => ind.name)
    expect(names).toEqual([
      '知识水平', '学习节奏', '认知风格', '目标专注', '兴趣广度', '学习稳定'
    ])
  })
})

describe('DashboardPage - buildRadarValues', () => {
  it('should return 6 values', () => {
    const values = buildRadarValues({
      knowledge_level: '中级',
      learning_pace: '快速',
      cognitive_style: '视觉',
      learning_goals: ['g1', 'g2'],
      interests: ['i1'],
      error_patterns: ['e1']
    })
    expect(values).toHaveLength(6)
  })

  it('should map all fields correctly', () => {
    const values = buildRadarValues({
      knowledge_level: '高级',
      learning_pace: '中速',
      cognitive_style: '动手',
      learning_goals: ['g1', 'g2', 'g3'],
      interests: ['i1', 'i2'],
      error_patterns: ['e1']
    })
    // 知识水平=90, 学习节奏=60, 认知风格=75, 目标专注=min(3*20+20,100)=80, 兴趣广度=min(2*15+30,100)=60, 学习稳定=max(100-20,20)=80
    expect(values).toEqual([90, 60, 75, 80, 60, 80])
  })

  it('should cap 目标专注 at 100', () => {
    const values = buildRadarValues({
      learning_goals: ['g1', 'g2', 'g3', 'g4', 'g5'] // 5*20+20=120 -> 100
    })
    expect(values[3]).toBe(100)
  })

  it('should cap 兴趣广度 at 100', () => {
    const values = buildRadarValues({
      interests: ['i1', 'i2', 'i3', 'i4', 'i5', 'i6', 'i7', 'i8'] // 8*15+30=150 -> 100
    })
    expect(values[4]).toBe(100)
  })

  it('should floor 学习稳定 at 20', () => {
    const values = buildRadarValues({
      error_patterns: ['e1', 'e2', 'e3', 'e4', 'e5', 'e6'] // 100-120=-20 -> 20
    })
    expect(values[5]).toBe(20)
  })

  it('should return base values for empty profile', () => {
    const values = buildRadarValues({})
    // 知识水平=50, 学习节奏=50, 认知风格=50, 目标专注=20, 兴趣广度=30, 学习稳定=100
    expect(values).toEqual([50, 50, 50, 20, 30, 100])
  })

  it('should handle null profile', () => {
    const values = buildRadarValues(null)
    expect(values).toEqual([50, 50, 50, 20, 30, 100])
  })

  it('should handle undefined profile', () => {
    const values = buildRadarValues(undefined)
    expect(values).toEqual([50, 50, 50, 20, 30, 100])
  })

  it('should decrease 学习稳定 as error_patterns grow', () => {
    expect(buildRadarValues({ error_patterns: [] })[5]).toBe(100)
    expect(buildRadarValues({ error_patterns: ['e1'] })[5]).toBe(80)
    expect(buildRadarValues({ error_patterns: ['e1', 'e2'] })[5]).toBe(60)
    expect(buildRadarValues({ error_patterns: ['e1', 'e2', 'e3'] })[5]).toBe(40)
  })

  it('should increase 目标专注 with more goals', () => {
    expect(buildRadarValues({ learning_goals: [] })[3]).toBe(20)
    expect(buildRadarValues({ learning_goals: ['g1'] })[3]).toBe(40)
    expect(buildRadarValues({ learning_goals: ['g1', 'g2'] })[3]).toBe(60)
    expect(buildRadarValues({ learning_goals: ['g1', 'g2', 'g3'] })[3]).toBe(80)
    expect(buildRadarValues({ learning_goals: ['g1', 'g2', 'g3', 'g4'] })[3]).toBe(100)
  })
})
