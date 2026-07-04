import { describe, it, expect } from 'vitest'

const preprocessMindmapContent = (content) => {
  if (!content) return '# 思维导图'

  const hasHeadings = /^#{1,6}\s/m.test(content)
  if (hasHeadings) return content

  const lines = content.split('\n').filter(line => line.trim())
  if (lines.length === 0) return '# 思维导图'

  let result = '# 思维导图\n'
  for (const line of lines) {
    const trimmed = line.trim()
    if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
      const text = trimmed.slice(2).trim()
      const indent = line.length - line.trimStart().length
      if (indent === 0) {
        result += `## ${text}\n`
      } else {
        result += `### ${text}\n`
      }
    } else if (/^\d+[.、)]\s*/.test(trimmed)) {
      const text = trimmed.replace(/^\d+[.、)]\s*/, '').trim()
      result += `## ${text}\n`
    } else if (trimmed.length > 0 && !trimmed.startsWith('#')) {
      result += `## ${trimmed}\n`
    }
  }

  return result
}

describe('preprocessMindmapContent', () => {
  it('should return default for null content', () => {
    expect(preprocessMindmapContent(null)).toBe('# 思维导图')
  })

  it('should return default for undefined content', () => {
    expect(preprocessMindmapContent(undefined)).toBe('# 思维导图')
  })

  it('should return default for empty string', () => {
    expect(preprocessMindmapContent('')).toBe('# 思维导图')
  })

  it('should return default for whitespace-only content', () => {
    expect(preprocessMindmapContent('   \n  \n  ')).toBe('# 思维导图')
  })

  it('should pass through content that already has headings', () => {
    const content = '# Central Topic\n## Branch 1\n### Sub 1.1\n## Branch 2'
    expect(preprocessMindmapContent(content)).toBe(content)
  })

  it('should pass through content with h2 headings', () => {
    const content = '## Branch 1\n## Branch 2'
    expect(preprocessMindmapContent(content)).toBe(content)
  })

  it('should convert dash list items to h2 headings', () => {
    const content = '- Python基础\n- 数据结构\n- 算法设计'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n## 算法设计\n')
  })

  it('should convert asterisk list items to h2 headings', () => {
    const content = '* Python基础\n* 数据结构'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n')
  })

  it('should convert indented list items to h3 headings', () => {
    const content = '- Python基础\n  - 变量与类型\n  - 控制流\n- 数据结构'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n### 变量与类型\n### 控制流\n## 数据结构\n')
  })

  it('should convert numbered items to h2 headings', () => {
    const content = '1. Python基础\n2. 数据结构\n3. 算法设计'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n## 算法设计\n')
  })

  it('should convert Chinese numbered items to h2 headings', () => {
    const content = '1、Python基础\n2、数据结构'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n')
  })

  it('should convert numbered items with parenthesis', () => {
    const content = '1) Python基础\n2) 数据结构'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n')
  })

  it('should convert plain text lines to h2 headings', () => {
    const content = 'Python基础\n数据结构\n算法设计'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n## 算法设计\n')
  })

  it('should handle mixed content formats', () => {
    const content = '- Python基础\n1. 数据结构\n算法设计'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n## 算法设计\n')
  })

  it('should skip empty lines', () => {
    const content = '- Python基础\n\n- 数据结构'
    const result = preprocessMindmapContent(content)
    expect(result).toBe('# 思维导图\n## Python基础\n## 数据结构\n')
  })

  it('should not double-convert content that already has headings', () => {
    const content = '# 主题\n## 分支1\n### 子分支'
    const result = preprocessMindmapContent(content)
    expect(result).toBe(content)
  })

  it('should handle deeply indented items as h3', () => {
    const content = '- 主题\n    - 子主题1\n    - 子主题2'
    const result = preprocessMindmapContent(content)
    expect(result).toContain('## 主题')
    expect(result).toContain('### 子主题1')
    expect(result).toContain('### 子主题2')
  })
})
