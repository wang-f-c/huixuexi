import { describe, it, expect } from 'vitest'
import { ref, computed, nextTick } from 'vue'

const levelMap = { '零基础': 1, '入门': 2, '初级': 2, '中级': 3, '高级': 4, '精通': 5 }

const isDimensionFilled = (key, profileData) => {
  const val = profileData?.[key]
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

const getDimensionProgress = (key, profileData) => {
  const val = profileData?.[key]
  if (!val) return 0
  if (Array.isArray(val) && val.length === 0) return 0

  switch (key) {
    case 'knowledge_level': {
      const klLevel = typeof val === 'object' ? (val.level || '') : (val || '')
      const mapped = levelMap[klLevel] || 0
      return Math.round((mapped / 5) * 100)
    }
    case 'cognitive_style': {
      return isDimensionFilled(key, profileData) ? 100 : 0
    }
    case 'learning_pace': {
      return isDimensionFilled(key, profileData) ? 100 : 0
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
      return isDimensionFilled(key, profileData) ? 100 : 0
  }
}

const getCompletenessPercent = (profileData) => {
  const keys = ['knowledge_level', 'cognitive_style', 'learning_pace', 'error_patterns', 'learning_goals', 'interests']
  const filled = keys.filter(k => isDimensionFilled(k, profileData)).length
  return Math.round((filled / 6) * 100)
}

const getCompletenessColor = (pct) => {
  if (pct <= 33) return '#f5222d'
  if (pct <= 66) return '#fa8c16'
  return '#52c41a'
}

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const d = new Date(timestamp)
  const h = String(d.getHours()).padStart(2, '0')
  const m = String(d.getMinutes()).padStart(2, '0')
  return `${h}:${m}`
}

const extractCodeBlocks = (content) => {
  if (!content) return []
  const codeBlockRegex = /```[\s\S]*?\n([\s\S]*?)```/g
  const codeBlocks = []
  let match
  while ((match = codeBlockRegex.exec(content)) !== null) {
    codeBlocks.push(match[1].trim())
  }
  return codeBlocks
}

const formatProfileExport = (profileData, getDimensionValue, getDimensionProgressFn) => {
  const lines = ['# 学习画像导出', '']
  const filledCount = ['knowledge_level', 'cognitive_style', 'learning_pace', 'error_patterns', 'learning_goals', 'interests']
    .filter(k => isDimensionFilled(k, profileData)).length
  const pct = Math.round((filledCount / 6) * 100)

  lines.push(`**导出时间**：${new Date().toLocaleString('zh-CN')}`)
  lines.push(`**画像完整度**：${pct}%（${filledCount}/6 维度）`)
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
    const progress = getDimensionProgressFn(key)
    lines.push(`## ${label}（${progress}%）`)
    lines.push(val === '未设置' ? '> 暂未设置' : `- ${val}`)
    lines.push('')
  }

  return lines.join('\n')
}

describe('isDimensionFilled', () => {
  it('should return false for undefined value', () => {
    expect(isDimensionFilled('knowledge_level', {})).toBe(false)
  })

  it('should return false for null value', () => {
    expect(isDimensionFilled('knowledge_level', { knowledge_level: null })).toBe(false)
  })

  it('should return false for empty array', () => {
    expect(isDimensionFilled('interests', { interests: [] })).toBe(false)
  })

  it('should return true for non-empty array', () => {
    expect(isDimensionFilled('interests', { interests: ['AI'] })).toBe(true)
  })

  it('should return true for object with level', () => {
    expect(isDimensionFilled('knowledge_level', { knowledge_level: { level: '中级' } })).toBe(true)
  })

  it('should return true for object with type', () => {
    expect(isDimensionFilled('cognitive_style', { cognitive_style: { type: '视觉型' } })).toBe(true)
  })

  it('should return true for object with style', () => {
    expect(isDimensionFilled('learning_pace', { learning_pace: { style: '适中' } })).toBe(true)
  })

  it('should return true for object with mastered array', () => {
    expect(isDimensionFilled('knowledge_level', { knowledge_level: { mastered: ['a', 'b'] } })).toBe(true)
  })

  it('should return true for object with preferences', () => {
    expect(isDimensionFilled('cognitive_style', { cognitive_style: { preferences: { visual: 0.8 } } })).toBe(true)
  })

  it('should return false for empty object', () => {
    expect(isDimensionFilled('knowledge_level', { knowledge_level: {} })).toBe(false)
  })

  it('should return true for string value', () => {
    expect(isDimensionFilled('knowledge_level', { knowledge_level: '中级' })).toBe(true)
  })

  it('should return false for empty string', () => {
    expect(isDimensionFilled('knowledge_level', { knowledge_level: '' })).toBe(false)
  })
})

describe('getDimensionProgress', () => {
  it('should return 0 for undefined value', () => {
    expect(getDimensionProgress('knowledge_level', {})).toBe(0)
  })

  it('should return 0 for empty array', () => {
    expect(getDimensionProgress('interests', { interests: [] })).toBe(0)
  })

  describe('knowledge_level', () => {
    it('should return 20% for 零基础', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: { level: '零基础' } })).toBe(20)
    })

    it('should return 40% for 入门', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: { level: '入门' } })).toBe(40)
    })

    it('should return 60% for 中级', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: { level: '中级' } })).toBe(60)
    })

    it('should return 80% for 高级', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: { level: '高级' } })).toBe(80)
    })

    it('should return 100% for 精通', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: { level: '精通' } })).toBe(100)
    })

    it('should return 0% for unknown level', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: { level: '专家' } })).toBe(0)
    })

    it('should handle string value directly', () => {
      expect(getDimensionProgress('knowledge_level', { knowledge_level: '中级' })).toBe(60)
    })
  })

  describe('cognitive_style', () => {
    it('should return 100% when filled', () => {
      expect(getDimensionProgress('cognitive_style', { cognitive_style: { type: '视觉型' } })).toBe(100)
    })

    it('should return 0% when not filled', () => {
      expect(getDimensionProgress('cognitive_style', {})).toBe(0)
    })
  })

  describe('learning_pace', () => {
    it('should return 100% when filled', () => {
      expect(getDimensionProgress('learning_pace', { learning_pace: { style: '适中' } })).toBe(100)
    })

    it('should return 0% when not filled', () => {
      expect(getDimensionProgress('learning_pace', {})).toBe(0)
    })
  })

  describe('error_patterns', () => {
    it('should return 0% for 0 items', () => {
      expect(getDimensionProgress('error_patterns', { error_patterns: [] })).toBe(0)
    })

    it('should return 40% for 1-2 items', () => {
      expect(getDimensionProgress('error_patterns', { error_patterns: ['a'] })).toBe(40)
      expect(getDimensionProgress('error_patterns', { error_patterns: ['a', 'b'] })).toBe(40)
    })

    it('should return 70% for 3-4 items', () => {
      expect(getDimensionProgress('error_patterns', { error_patterns: ['a', 'b', 'c'] })).toBe(70)
      expect(getDimensionProgress('error_patterns', { error_patterns: ['a', 'b', 'c', 'd'] })).toBe(70)
    })

    it('should return 100% for 5+ items', () => {
      expect(getDimensionProgress('error_patterns', { error_patterns: ['a', 'b', 'c', 'd', 'e'] })).toBe(100)
    })
  })

  describe('learning_goals', () => {
    it('should return 0% for 0 items', () => {
      expect(getDimensionProgress('learning_goals', { learning_goals: [] })).toBe(0)
    })

    it('should return 20% per item up to 100%', () => {
      expect(getDimensionProgress('learning_goals', { learning_goals: ['a'] })).toBe(20)
      expect(getDimensionProgress('learning_goals', { learning_goals: ['a', 'b'] })).toBe(40)
      expect(getDimensionProgress('learning_goals', { learning_goals: ['a', 'b', 'c'] })).toBe(60)
      expect(getDimensionProgress('learning_goals', { learning_goals: ['a', 'b', 'c', 'd'] })).toBe(80)
      expect(getDimensionProgress('learning_goals', { learning_goals: ['a', 'b', 'c', 'd', 'e'] })).toBe(100)
    })

    it('should cap at 100%', () => {
      expect(getDimensionProgress('learning_goals', { learning_goals: ['a', 'b', 'c', 'd', 'e', 'f'] })).toBe(100)
    })
  })

  describe('interests', () => {
    it('should return 0% for 0 items', () => {
      expect(getDimensionProgress('interests', { interests: [] })).toBe(0)
    })

    it('should return 20% per item up to 100%', () => {
      expect(getDimensionProgress('interests', { interests: ['AI'] })).toBe(20)
      expect(getDimensionProgress('interests', { interests: ['AI', 'Web'] })).toBe(40)
    })

    it('should cap at 100%', () => {
      expect(getDimensionProgress('interests', { interests: ['a', 'b', 'c', 'd', 'e', 'f', 'g'] })).toBe(100)
    })
  })
})

describe('getCompletenessPercent', () => {
  it('should return 0% for empty profile', () => {
    expect(getCompletenessPercent({})).toBe(0)
  })

  it('should return 17% for 1 dimension filled', () => {
    expect(getCompletenessPercent({ knowledge_level: { level: '中级' } })).toBe(17)
  })

  it('should return 50% for 3 dimensions filled', () => {
    expect(getCompletenessPercent({
      knowledge_level: { level: '中级' },
      cognitive_style: { type: '视觉型' },
      learning_pace: { style: '适中' }
    })).toBe(50)
  })

  it('should return 100% for all dimensions filled', () => {
    expect(getCompletenessPercent({
      knowledge_level: { level: '中级' },
      cognitive_style: { type: '视觉型' },
      learning_pace: { style: '适中' },
      error_patterns: ['概念混淆'],
      learning_goals: ['通过考试'],
      interests: ['AI']
    })).toBe(100)
  })
})

describe('getCompletenessColor', () => {
  it('should return red for <=33%', () => {
    expect(getCompletenessColor(0)).toBe('#f5222d')
    expect(getCompletenessColor(17)).toBe('#f5222d')
    expect(getCompletenessColor(33)).toBe('#f5222d')
  })

  it('should return orange for 34-66%', () => {
    expect(getCompletenessColor(34)).toBe('#fa8c16')
    expect(getCompletenessColor(50)).toBe('#fa8c16')
    expect(getCompletenessColor(66)).toBe('#fa8c16')
  })

  it('should return green for >66%', () => {
    expect(getCompletenessColor(67)).toBe('#52c41a')
    expect(getCompletenessColor(100)).toBe('#52c41a')
  })
})

describe('formatTime', () => {
  it('should return empty string for undefined timestamp', () => {
    expect(formatTime(undefined)).toBe('')
  })

  it('should return empty string for null timestamp', () => {
    expect(formatTime(null)).toBe('')
  })

  it('should format valid timestamp as HH:mm', () => {
    const d = new Date(2026, 4, 30, 14, 35, 0)
    const result = formatTime(d.getTime())
    expect(result).toBe('14:35')
  })

  it('should pad single digit hours and minutes', () => {
    const d = new Date(2026, 4, 30, 9, 5, 0)
    const result = formatTime(d.getTime())
    expect(result).toBe('09:05')
  })

  it('should format midnight correctly', () => {
    const d = new Date(2026, 4, 30, 0, 0, 0)
    const result = formatTime(d.getTime())
    expect(result).toBe('00:00')
  })
})

describe('extractCodeBlocks', () => {
  it('should return empty array for empty content', () => {
    expect(extractCodeBlocks('')).toEqual([])
  })

  it('should return empty array for null content', () => {
    expect(extractCodeBlocks(null)).toEqual([])
  })

  it('should extract single code block', () => {
    const content = 'Here is code:\n```javascript\nconsole.log("hello")\n```\nDone.'
    expect(extractCodeBlocks(content)).toEqual(['console.log("hello")'])
  })

  it('should extract multiple code blocks', () => {
    const content = '```python\nprint("a")\n```\nText\n```js\nconsole.log("b")\n```'
    expect(extractCodeBlocks(content)).toEqual(['print("a")', 'console.log("b")'])
  })

  it('should return empty array when no code blocks', () => {
    const content = 'Just some plain text without code blocks.'
    expect(extractCodeBlocks(content)).toEqual([])
  })
})

describe('formatProfileExport', () => {
  it('should generate markdown with all dimensions', () => {
    const mockGetValue = (key) => {
      const map = {
        knowledge_level: '中级',
        cognitive_style: '视觉型',
        learning_pace: '适中',
        error_patterns: '概念混淆',
        learning_goals: '通过考试',
        interests: 'AI'
      }
      return map[key] || '未设置'
    }

    const mockGetProgress = (key) => {
      const map = {
        knowledge_level: 60,
        cognitive_style: 100,
        learning_pace: 100,
        error_patterns: 40,
        learning_goals: 20,
        interests: 20
      }
      return map[key] || 0
    }

    const result = formatProfileExport({}, mockGetValue, mockGetProgress)

    expect(result).toContain('# 学习画像导出')
    expect(result).toContain('## 知识基础（60%）')
    expect(result).toContain('## 认知风格（100%）')
    expect(result).toContain('## 学习节奏（100%）')
    expect(result).toContain('## 易错点（40%）')
    expect(result).toContain('## 学习目标（20%）')
    expect(result).toContain('## 兴趣方向（20%）')
    expect(result).toContain('- 中级')
    expect(result).toContain('- 视觉型')
  })

  it('should show 暂未设置 for unset dimensions', () => {
    const mockGetValue = () => '未设置'
    const mockGetProgress = () => 0

    const result = formatProfileExport({}, mockGetValue, mockGetProgress)

    expect(result).toContain('> 暂未设置')
    expect(result).toContain('**画像完整度**：0%')
  })
})
