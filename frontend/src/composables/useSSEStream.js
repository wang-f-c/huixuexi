import { ref } from 'vue'

export function useSSEStream() {
  const isStreaming = ref(false)
  let abortController = null

  const start = async ({ url, body, onMessage, onDone, onError }) => {
    if (isStreaming.value) return

    isStreaming.value = true
    abortController = new AbortController()

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
        signal: abortController.signal
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const parts = buffer.split('\n\n')
        buffer = parts.pop() || ''

        for (const part of parts) {
          if (!part.trim()) continue

          if (part.startsWith('event: error')) {
            const dataLine = part.split('\n').find(l => l.startsWith('data:'))
            if (dataLine) {
              try {
                const data = JSON.parse(dataLine.slice(5).trim())
                onError?.(data)
              } catch {
                onError?.({ error: '解析错误事件失败' })
              }
            }
            continue
          }

          if (part.startsWith('data:')) {
            try {
              const dataStr = part.slice(5).trim()
              if (!dataStr || dataStr === '[DONE]') {
                onDone?.()
                continue
              }
              const data = JSON.parse(dataStr)
              onMessage?.(data)
              if (data.done) {
                onDone?.(data)
              }
            } catch {
              // ignore parse errors for individual chunks
            }
          }
        }
      }
    } catch (e) {
      if (e.name !== 'AbortError') {
        onError?.({ error: e.message })
      }
    } finally {
      isStreaming.value = false
      abortController = null
    }
  }

  const stop = () => {
    if (abortController) {
      abortController.abort()
      abortController = null
    }
    isStreaming.value = false
  }

  return { start, stop, isStreaming }
}
