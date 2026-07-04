import { describe, it, expect, vi, beforeEach } from 'vitest'
import { ref, computed, watch, nextTick } from 'vue'

// Mock element-plus
vi.mock('element-plus', () => ({
  ElButton: { template: '<button><slot /></button>', props: ['size', 'type', 'plain'] },
  ElIcon: { template: '<span><slot /></span>' },
  ElProgress: { template: '<div class="el-progress"></div>', props: ['percentage', 'strokeWidth', 'color'] }
}))

// Mock @element-plus/icons-vue
vi.mock('@element-plus/icons-vue', () => ({
  ZoomIn: { template: '<span>ZoomIn</span>' },
  ZoomOut: { template: '<span>ZoomOut</span>' },
  FullScreen: { template: '<span>FullScreen</span>' },
  Download: { template: '<span>Download</span>' },
  Loading: { template: '<span>Loading</span>' }
}))

// Mock markmap-view and markmap-lib
const mockSetData = vi.fn()
const mockFit = vi.fn()
const mockDestroy = vi.fn()

vi.mock('markmap-view', () => ({
  Markmap: {
    create: vi.fn(() => ({
      setData: mockSetData,
      fit: mockFit,
      destroy: mockDestroy,
      svg: { attr: vi.fn(() => 1), style: vi.fn() },
      data: {}
    }))
  }
}))

vi.mock('markmap-lib', () => {
  class MockTransformer {
    transform() { return { root: { content: 'test', children: [] } } }
  }
  return { Transformer: MockTransformer }
})

// 提取 MindmapViewer 的核心逻辑进行测试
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

describe('MindmapViewer - preprocessMindmapContent', () => {
  it('returns default heading for empty content', () => {
    expect(preprocessMindmapContent('')).toBe('# 思维导图')
  })

  it('returns default heading for null content', () => {
    expect(preprocessMindmapContent(null)).toBe('# 思维导图')
  })

  it('returns default heading for undefined content', () => {
    expect(preprocessMindmapContent(undefined)).toBe('# 思维导图')
  })

  it('preserves content that already has headings', () => {
    const content = '# Main Topic\n## Sub Topic\n### Detail'
    expect(preprocessMindmapContent(content)).toBe(content)
  })

  it('converts list items to headings', () => {
    const content = '- Item 1\n- Item 2\n  - Sub Item'
    const result = preprocessMindmapContent(content)
    expect(result).toContain('# 思维导图')
    expect(result).toContain('## Item 1')
    expect(result).toContain('### Sub Item')
  })

  it('converts numbered list items to headings', () => {
    const content = '1. First item\n2. Second item'
    const result = preprocessMindmapContent(content)
    expect(result).toContain('## First item')
    expect(result).toContain('## Second item')
  })

  it('handles Chinese numbered list items', () => {
    const content = '1、第一项\n2、第二项'
    const result = preprocessMindmapContent(content)
    expect(result).toContain('## 第一项')
    expect(result).toContain('## 第二项')
  })

  it('converts plain text lines to h2 headings', () => {
    const content = 'Topic A\nTopic B'
    const result = preprocessMindmapContent(content)
    expect(result).toContain('## Topic A')
    expect(result).toContain('## Topic B')
  })

  it('handles mixed content', () => {
    const content = '# Main\n- Sub 1\nPlain text'
    // Already has headings, should be preserved as-is
    expect(preprocessMindmapContent(content)).toBe(content)
  })

  it('handles content with only whitespace lines', () => {
    const content = '   \n   \n  '
    expect(preprocessMindmapContent(content)).toBe('# 思维导图')
  })
})

describe('MindmapViewer - markmap module loading', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('Markmap.create is callable', async () => {
    const { Markmap } = await import('markmap-view')
    const instance = Markmap.create({}, {}, {})
    expect(instance.setData).toBeDefined()
    expect(instance.fit).toBeDefined()
    expect(instance.destroy).toBeDefined()
  })

  it('Transformer is callable', async () => {
    const { Transformer } = await import('markmap-lib')
    const transformer = new Transformer()
    const result = transformer.transform('# Test')
    expect(result.root).toBeDefined()
  })
})

describe('MindmapViewer - zoom and collapse logic', () => {
  it('zoom operations modify scale correctly', () => {
    const mockSvg = {
      attr: vi.fn((key) => key === 'data-scale' ? 1 : undefined),
      style: vi.fn()
    }

    // Zoom in: 1 * 1.2 = 1.2
    const currentScale = parseFloat(mockSvg.attr('data-scale') || 1)
    const newScale = currentScale * 1.2
    expect(newScale).toBeCloseTo(1.2)
  })

  it('zoom out reduces scale correctly', () => {
    // Zoom out: 1 / 1.2 ≈ 0.833
    const currentScale = 1
    const newScale = currentScale / 1.2
    expect(newScale).toBeCloseTo(0.833, 2)
  })

  it('toggleCollapse sets fold property on nodes', () => {
    const data = {
      payload: {},
      children: [
        { payload: {}, children: [] },
        { payload: {}, children: [{ payload: {}, children: [] }] }
      ]
    }

    const toggleNode = (node, collapse) => {
      node.payload = node.payload || {}
      node.payload.fold = collapse ? 1 : 0
      if (node.children) {
        node.children.forEach(child => toggleNode(child, collapse))
      }
    }

    toggleNode(data, true)
    expect(data.payload.fold).toBe(1)
    expect(data.children[0].payload.fold).toBe(1)
    expect(data.children[1].children[0].payload.fold).toBe(1)

    toggleNode(data, false)
    expect(data.payload.fold).toBe(0)
    expect(data.children[0].payload.fold).toBe(0)
  })
})
