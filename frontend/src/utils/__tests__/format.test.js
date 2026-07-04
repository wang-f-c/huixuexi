import { describe, it, expect, vi } from 'vitest'
import { formatTime, formatTimeAgo, formatSize, formatRelevance, getTypeLabel } from '@/utils/format'

describe('formatTime', () => {
  it('空值返回空字符串', () => {
    expect(formatTime(null)).toBe('')
    expect(formatTime(undefined)).toBe('')
    expect(formatTime('')).toBe('')
  })

  it('1分钟内返回"刚刚"', () => {
    const now = Date.now()
    expect(formatTime(now - 30000)).toBe('刚刚')
  })

  it('1小时内返回"X分钟前"', () => {
    const now = Date.now()
    expect(formatTime(now - 5 * 60 * 1000)).toBe('5分钟前')
  })

  it('24小时内返回"X小时前"', () => {
    const now = Date.now()
    expect(formatTime(now - 3 * 3600 * 1000)).toBe('3小时前')
  })

  it('7天内返回"X天前"', () => {
    const now = Date.now()
    expect(formatTime(now - 2 * 86400 * 1000)).toBe('2天前')
  })

  it('超过7天返回日期格式', () => {
    const now = new Date()
    const past = new Date(now.getFullYear(), now.getMonth() - 2, 15, 10, 30)
    const result = formatTime(past.getTime())
    expect(result).toContain('-')
    expect(result).toContain(':')
  })
})

describe('formatTimeAgo', () => {
  it('空值返回空字符串', () => {
    expect(formatTimeAgo(null)).toBe('')
    expect(formatTimeAgo(undefined)).toBe('')
  })

  it('1分钟内返回"刚刚"', () => {
    const now = Date.now()
    expect(formatTimeAgo(now - 10000)).toBe('刚刚')
  })

  it('超过7天回退到formatTime', () => {
    const now = Date.now()
    const result = formatTimeAgo(now - 10 * 86400 * 1000)
    expect(result).toContain('-')
  })
})

describe('formatSize', () => {
  it('空值返回空字符串', () => {
    expect(formatSize(null)).toBe('')
    expect(formatSize(undefined)).toBe('')
  })

  it('0字节返回"0 B"', () => {
    expect(formatSize(0)).toBe('0 B')
  })

  it('小于1KB返回字节', () => {
    expect(formatSize(512)).toBe('512 B')
  })

  it('KB级别', () => {
    expect(formatSize(1024)).toBe('1.0 KB')
    expect(formatSize(1536)).toBe('1.5 KB')
  })

  it('MB级别', () => {
    expect(formatSize(1024 * 1024)).toBe('1.0 MB')
    expect(formatSize(5 * 1024 * 1024)).toBe('5.0 MB')
  })

  it('GB级别', () => {
    expect(formatSize(1024 * 1024 * 1024)).toBe('1.0 GB')
  })
})

describe('formatRelevance', () => {
  it('空值返回空字符串', () => {
    expect(formatRelevance(null)).toBe('')
    expect(formatRelevance(undefined)).toBe('')
  })

  it('分数0返回100%', () => {
    expect(formatRelevance(0)).toBe('100%')
  })

  it('分数5返回50%', () => {
    expect(formatRelevance(5)).toBe('50%')
  })

  it('分数10返回0%', () => {
    expect(formatRelevance(10)).toBe('0%')
  })

  it('负数分数不会低于0%', () => {
    expect(formatRelevance(-5)).toBe('100%')
  })

  it('大分数不会低于0%', () => {
    expect(formatRelevance(20)).toBe('0%')
  })
})

describe('getTypeLabel', () => {
  it('已知类型返回中文标签', () => {
    expect(getTypeLabel('document')).toBe('课程文档')
    expect(getTypeLabel('mindmap')).toBe('思维导图')
    expect(getTypeLabel('quiz')).toBe('练习题目')
    expect(getTypeLabel('code')).toBe('代码案例')
    expect(getTypeLabel('video')).toBe('教学动画')
    expect(getTypeLabel('reading')).toBe('拓展阅读')
  })

  it('未知类型返回原值', () => {
    expect(getTypeLabel('unknown')).toBe('unknown')
  })
})
