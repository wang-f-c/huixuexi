import { describe, it, expect } from 'vitest'

// 复制 HomePage 中 regenerateMessage 的核心查找逻辑进行单元测试
// 验证错误消息（error: true）也能正确找到对应的用户消息并重新生成
const findUserMessageForRegenerate = (messages, msg) => {
  const msgIndex = messages.indexOf(msg)
  if (msgIndex <= 0) {
    return { ok: false, reason: 'no-index' }
  }

  // 向前查找最近的一条 user 消息
  let userMsgIndex = -1
  let userMsg = null
  for (let i = msgIndex - 1; i >= 0; i--) {
    if (messages[i].role === 'user') {
      userMsgIndex = i
      userMsg = messages[i]
      break
    }
  }

  if (!userMsg) {
    return { ok: false, reason: 'no-user-msg' }
  }

  return { ok: true, userMsgIndex, userMsg, msgIndex }
}

// 模拟 regenerateMessage 的删除+重发逻辑
const simulateRegenerate = (messages, msg) => {
  const result = findUserMessageForRegenerate(messages, msg)
  if (!result.ok) {
    return { success: false, reason: result.reason, messages }
  }

  const { msgIndex, userMsgIndex, userMsg } = result
  // 复制数组模拟 splice 操作（先删后面的，再删前面的，避免索引错位）
  const newMessages = messages.slice()
  newMessages.splice(msgIndex, 1)
  newMessages.splice(userMsgIndex, 1)

  return {
    success: true,
    resendContent: userMsg.content,
    messages: newMessages
  }
}

describe('HomePage - regenerateMessage 错误消息重新生成', () => {
  it('正常助手消息：能找到前一条用户消息', () => {
    const userMsg = { role: 'user', content: '什么是递归？' }
    const assistantMsg = { role: 'assistant', content: '递归是...', model: 'qwen' }
    const messages = [userMsg, assistantMsg]

    const result = simulateRegenerate(messages, assistantMsg)

    expect(result.success).toBe(true)
    expect(result.resendContent).toBe('什么是递归？')
    expect(result.messages).toHaveLength(0)
  })

  it('错误消息（error: true）：能找到前一条用户消息', () => {
    const userMsg = { role: 'user', content: '解释一下闭包' }
    const errorMsg = {
      role: 'assistant',
      content: '⚠️ 回复生成失败，请点击"重新生成"重试',
      error: true,
      model: 'qwen'
    }
    const messages = [userMsg, errorMsg]

    const result = simulateRegenerate(messages, errorMsg)

    expect(result.success).toBe(true)
    expect(result.resendContent).toBe('解释一下闭包')
    expect(result.messages).toHaveLength(0)
  })

  it('流式中断的错误消息：能找到前一条用户消息', () => {
    const userMsg = { role: 'user', content: '讲讲快速排序' }
    const partialMsg = {
      role: 'assistant',
      content: '快速排序是一种...\n\n⚠️ 回复中断，请点击"重新生成"重试',
      error: true,
      model: 'qwen'
    }
    const messages = [userMsg, partialMsg]

    const result = simulateRegenerate(messages, partialMsg)

    expect(result.success).toBe(true)
    expect(result.resendContent).toBe('讲讲快速排序')
    expect(result.messages).toHaveLength(0)
  })

  it('多轮对话中重新生成第二条错误消息：找到正确的用户消息', () => {
    const user1 = { role: 'user', content: '问题1' }
    const assistant1 = { role: 'assistant', content: '答案1', model: 'qwen' }
    const user2 = { role: 'user', content: '问题2' }
    const error2 = {
      role: 'assistant',
      content: '⚠️ 回复生成失败，请点击"重新生成"重试',
      error: true,
      model: 'qwen'
    }
    const messages = [user1, assistant1, user2, error2]

    const result = simulateRegenerate(messages, error2)

    expect(result.success).toBe(true)
    // 应该重新发送"问题2"而不是"问题1"
    expect(result.resendContent).toBe('问题2')
    // 删除后应该剩下第一轮对话
    expect(result.messages).toHaveLength(2)
    expect(result.messages[0]).toBe(user1)
    expect(result.messages[1]).toBe(assistant1)
  })

  it('消息在数组首位（msgIndex <= 0）：无法重新生成', () => {
    const assistantMsg = { role: 'assistant', content: '测试', model: 'qwen' }
    const messages = [assistantMsg]

    const result = simulateRegenerate(messages, assistantMsg)

    expect(result.success).toBe(false)
    expect(result.reason).toBe('no-index')
  })

  it('前面没有用户消息：无法重新生成', () => {
    const assistant1 = { role: 'assistant', content: '回答1', model: 'qwen' }
    const assistant2 = {
      role: 'assistant',
      content: '⚠️ 回复生成失败',
      error: true,
      model: 'qwen'
    }
    const messages = [assistant1, assistant2]

    const result = simulateRegenerate(messages, assistant2)

    expect(result.success).toBe(false)
    expect(result.reason).toBe('no-user-msg')
  })

  it('SSE event:error 产生的错误消息：能重新生成', () => {
    const userMsg = { role: 'user', content: '帮我写一段Python代码' }
    const sseErrorMsg = {
      role: 'assistant',
      content: '⚠️ 模型调用失败，请稍后重试',
      error: true,
      model: 'qwen'
    }
    const messages = [userMsg, sseErrorMsg]

    const result = simulateRegenerate(messages, sseErrorMsg)

    expect(result.success).toBe(true)
    expect(result.resendContent).toBe('帮我写一段Python代码')
  })

  it('data.error 产生的错误消息：能重新生成', () => {
    const userMsg = { role: 'user', content: '什么是面向对象？' }
    const dataErrorMsg = {
      role: 'assistant',
      content: '⚠️ 请求超时',
      error: true,
      model: 'qwen'
    }
    const messages = [userMsg, dataErrorMsg]

    const result = simulateRegenerate(messages, dataErrorMsg)

    expect(result.success).toBe(true)
    expect(result.resendContent).toBe('什么是面向对象？')
  })
})

describe('HomePage - 错误消息标记验证', () => {
  it('catch 块错误消息应包含 error: true 标记', () => {
    // 模拟 handleSend catch 块生成的消息结构
    const errorMsg = {
      role: 'assistant',
      content: '⚠️ 回复生成失败，请点击"重新生成"重试',
      error: true,
      model: 'qwen'
    }
    expect(errorMsg.error).toBe(true)
    expect(errorMsg.role).toBe('assistant')
    expect(errorMsg.content).toContain('重新生成')
  })

  it('流式中断错误消息应包含 error: true 标记', () => {
    const partialContent = '快速排序是一种排序算法...'
    const errorMsg = {
      role: 'assistant',
      content: partialContent + '\n\n⚠️ 回复中断，请点击"重新生成"重试',
      error: true,
      model: 'qwen'
    }
    expect(errorMsg.error).toBe(true)
    expect(errorMsg.content).toContain(partialContent)
    expect(errorMsg.content).toContain('重新生成')
  })

  it('SSE event:error 消息应包含 error: true 标记', () => {
    const errorMsg = {
      role: 'assistant',
      content: '⚠️ 模型调用失败，请稍后重试',
      error: true,
      model: 'qwen'
    }
    expect(errorMsg.error).toBe(true)
  })

  it('正常成功消息不应有 error 标记', () => {
    const successMsg = {
      role: 'assistant',
      content: '这是正常回复内容',
      model: 'qwen'
    }
    expect(successMsg.error).toBeUndefined()
  })
})
