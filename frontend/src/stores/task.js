import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useTaskStore = defineStore('task', () => {
  const tasks = ref([])
  let idCounter = 0

  const activeTasks = computed(() => tasks.value.filter(t => t.status !== 'completed' && t.status !== 'failed'))
  const hasActiveTasks = computed(() => activeTasks.value.length > 0)

  function addTask(task) {
    const id = ++idCounter
    const t = {
      id,
      name: task.name || 'AI任务',
      source: task.source || '资源中心',
      status: 'running',
      progress: 0,
      message: task.message || '处理中...',
      startTime: Date.now()
    }
    tasks.value.push(t)
    return id
  }

  function updateTask(id, updates) {
    const idx = tasks.value.findIndex(t => t.id === id)
    if (idx !== -1) {
      tasks.value[idx] = { ...tasks.value[idx], ...updates }
      if (updates.status === 'completed' || updates.status === 'failed') {
        // 3秒后自动移除已完成的任务
        setTimeout(() => {
          const i = tasks.value.findIndex(t => t.id === id)
          if (i !== -1) tasks.value.splice(i, 1)
        }, 3000)
      }
    }
  }

  function removeTask(id) {
    const idx = tasks.value.findIndex(t => t.id === id)
    if (idx !== -1) tasks.value.splice(idx, 1)
  }

  function clearCompleted() {
    tasks.value = tasks.value.filter(t => t.status !== 'completed' && t.status !== 'failed')
  }

  return { tasks, activeTasks, hasActiveTasks, addTask, updateTask, removeTask, clearCompleted }
})
