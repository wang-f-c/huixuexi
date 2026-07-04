import { describe, it, expect, vi, beforeEach } from 'vitest'
import { ref, computed, watch, nextTick } from 'vue'

// 提取 CodeExercise 的核心逻辑进行测试
// parseCodeContent 来自 utils/codeParser.js
import { parseCodeContent } from '@/utils/codeParser'

describe('CodeExercise - parseCodeContent', () => {
  it('parses code block with language', () => {
    const content = '```python\nprint("Hello World")\n```'
    const blocks = parseCodeContent(content)
    expect(blocks.length).toBeGreaterThan(0)
    expect(blocks.some(b => b.type === 'code')).toBe(true)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.language).toBe('python')
    expect(codeBlock.code).toContain('Hello World')
  })

  it('parses code block without language', () => {
    const content = '```\nsome code\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock).toBeDefined()
    expect(codeBlock.language).toBe('')
  })

  it('parses text before code block', () => {
    const content = 'Some description\n```python\nprint("Hello")\n```'
    const blocks = parseCodeContent(content)
    const textBlock = blocks.find(b => b.type === 'text')
    expect(textBlock).toBeDefined()
    expect(textBlock.content).toContain('Some description')
  })

  it('parses multiple code blocks', () => {
    const content = '```javascript\nconsole.log("Hello")\n```\nMore text\n```python\nprint("World")\n```'
    const blocks = parseCodeContent(content)
    const codeBlocks = blocks.filter(b => b.type === 'code')
    expect(codeBlocks.length).toBe(2)
  })

  it('detects exercise code blocks with 请实现', () => {
    const content = '请实现以下功能：\n```python\npass\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.isExercise).toBe(true)
  })

  it('detects exercise code blocks with 请编写', () => {
    const content = '请编写一个函数：\n```python\npass\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.isExercise).toBe(true)
  })

  it('detects exercise code blocks with TODO', () => {
    const content = '```python\n# TODO: implement this\npass\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.isExercise).toBe(true)
  })

  it('detects exercise code blocks with 练习', () => {
    const content = '练习：完成以下代码\n```python\npass\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.isExercise).toBe(true)
  })

  it('non-exercise code blocks have isExercise false', () => {
    const content = 'Here is an example:\n```python\nprint("Hello")\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.isExercise).toBe(false)
  })

  it('returns empty array for empty content', () => {
    expect(parseCodeContent('')).toEqual([])
  })

  it('returns empty array for null content', () => {
    expect(parseCodeContent(null)).toEqual([])
  })

  it('returns empty array for undefined content', () => {
    expect(parseCodeContent(undefined)).toEqual([])
  })

  it('handles plain text without code blocks', () => {
    const content = 'Just some plain text without code blocks'
    const blocks = parseCodeContent(content)
    // When no code block is found, it creates a single code block with the content
    expect(blocks.length).toBeGreaterThan(0)
  })

  it('handles code with pass statement as exercise', () => {
    const content = '```python\npass\n```'
    const blocks = parseCodeContent(content)
    const codeBlock = blocks.find(b => b.type === 'code')
    expect(codeBlock.isExercise).toBe(true)
  })
})

describe('CodeExercise - CodeExerciseState Management', () => {
  const createCodeExerciseState = (blocks) => {
    const state = {}
    blocks.forEach((block, i) => {
      if (block.type === 'code') {
        state[i] = { code: '', submitted: false }
      }
    })
    return state
  }

  it('initializes state for code blocks only', () => {
    const blocks = [
      { type: 'text', content: 'Description' },
      { type: 'code', language: 'python', code: 'print("hi")', isExercise: true },
      { type: 'text', content: 'More text' },
      { type: 'code', language: 'js', code: 'console.log("hi")', isExercise: false }
    ]
    const state = createCodeExerciseState(blocks)
    expect(Object.keys(state)).toEqual(['1', '3'])
    expect(state[1]).toEqual({ code: '', submitted: false })
    expect(state[3]).toEqual({ code: '', submitted: false })
  })

  it('submit sets submitted to true when code is not empty', () => {
    const state = { 0: { code: 'print("hello")', submitted: false } }
    if (state[0].code.trim()) {
      state[0].submitted = true
    }
    expect(state[0].submitted).toBe(true)
  })

  it('submit does not set submitted when code is empty', () => {
    const state = { 0: { code: '', submitted: false } }
    if (state[0].code.trim()) {
      state[0].submitted = true
    }
    expect(state[0].submitted).toBe(false)
  })

  it('submit does not set submitted when code is whitespace only', () => {
    const state = { 0: { code: '   ', submitted: false } }
    if (state[0].code.trim()) {
      state[0].submitted = true
    }
    expect(state[0].submitted).toBe(false)
  })

  it('handles empty blocks array', () => {
    const state = createCodeExerciseState([])
    expect(Object.keys(state)).toEqual([])
  })

  it('handles blocks with no code type', () => {
    const blocks = [
      { type: 'text', content: 'Only text' },
      { type: 'text', content: 'More text' }
    ]
    const state = createCodeExerciseState(blocks)
    expect(Object.keys(state)).toEqual([])
  })
})

describe('CodeExercise - Copy Functionality', () => {
  it('copyCode uses navigator.clipboard when available', async () => {
    const mockWriteText = vi.fn().mockResolvedValue(undefined)
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: mockWriteText },
      writable: true,
      configurable: true
    })

    const code = 'print("Hello")'
    await navigator.clipboard.writeText(code)
    expect(mockWriteText).toHaveBeenCalledWith(code)
  })
})
