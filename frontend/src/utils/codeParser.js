export function parseCodeContent(content) {
  if (!content) return []
  const blocks = []
  const regex = /```(\w*)\n([\s\S]*?)```/g
  let lastIndex = 0
  let match
  while ((match = regex.exec(content)) !== null) {
    if (match.index > lastIndex) {
      const desc = content.slice(lastIndex, match.index).trim()
      if (desc) {
        blocks.push({ type: 'text', content: desc })
      }
    }
    const language = match[1] || ''
    const code = match[2].trim()
    const precedingText = content.slice(lastIndex, match.index)
    const isExercise = /请实现|请编写|请完成|练习|TODO/i.test(precedingText) ||
                      /请实现|请编写|请完成|TODO|^\s*pass\s*$/m.test(code)
    blocks.push({ type: 'code', language, code, isExercise })
    lastIndex = match.index + match[0].length
  }
  if (lastIndex < content.length) {
    const desc = content.slice(lastIndex).trim()
    if (desc) {
      blocks.push({ type: 'text', content: desc })
    }
  }
  const hasCodeBlock = blocks.some(b => b.type === 'code')
  if (!hasCodeBlock && content.trim()) {
    blocks.length = 0
    blocks.push({ type: 'code', language: '', code: content.trim(), isExercise: false })
  }
  return blocks
}
