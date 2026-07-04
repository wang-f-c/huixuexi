<template>
  <div class="code-exercise" ref="codeDetailRef">
    <div v-for="(block, bi) in codeBlocks" :key="bi" class="code-block-section">
      <div v-if="block.type === 'text'" class="code-text-part">
        <MarkdownRenderer :content="block.content" />
      </div>
      <div v-else-if="block.type === 'code'" class="code-block-item">
        <div class="code-block-header">
          <div class="header-left">
            <el-select
              v-if="block.isExercise"
              v-model="codeExerciseState[bi].language"
              size="small"
              class="lang-select"
              @change="onLangChange(bi)"
            >
              <el-option v-for="lang in supportedLanguages" :key="lang.value" :label="lang.label" :value="lang.value" />
            </el-select>
            <span v-else class="code-lang-tag">{{ block.language || '代码' }}</span>
          </div>
          <div class="header-right">
            <el-button size="small" text @click="copyCode(block.code)" class="copy-btn">
              <el-icon><CopyDocument /></el-icon> 复制
            </el-button>
          </div>
        </div>
        <pre><code :class="'language-' + (block.language || 'plaintext')">{{ block.code }}</code></pre>
        <div v-if="block.isExercise" class="code-exercise-section">
          <div class="exercise-hint">✏️ 编程练习 — 在下方编写代码并运行</div>
          <el-input
            v-model="codeExerciseState[bi].code"
            type="textarea"
            :rows="10"
            placeholder="请在此编写代码..."
            class="code-editor-input"
          />
          <div class="exercise-input-section">
            <el-input
              v-model="codeExerciseState[bi].stdin"
              type="textarea"
              :rows="2"
              placeholder="标准输入（可选）：如果程序需要输入，请在此填写..."
              class="stdin-input"
            />
          </div>
          <div class="exercise-actions">
            <el-button size="small" @click="resetExercise(bi)">重置</el-button>
            <el-button type="success" size="small" :loading="codeExerciseState[bi]?.running" @click="runCode(bi)">
              <el-icon><VideoPlay /></el-icon> 运行代码
            </el-button>
            <el-button type="primary" size="small" @click="submitCodeExercise(bi)">查看参考答案</el-button>
          </div>

          <!-- 运行结果面板 -->
          <div v-if="codeExerciseState[bi]?.output" class="exercise-output">
            <div class="output-header">
              <span class="output-title">运行结果</span>
              <el-tag size="small" :type="codeExerciseState[bi].output.exit_code === 0 ? 'success' : 'danger'">
                退出码: {{ codeExerciseState[bi].output.exit_code }}
              </el-tag>
            </div>
            <div v-if="codeExerciseState[bi].output.stdout" class="output-block stdout-block">
              <div class="output-label">输出 (stdout)</div>
              <pre>{{ codeExerciseState[bi].output.stdout }}</pre>
            </div>
            <div v-if="codeExerciseState[bi].output.stderr" class="output-block stderr-block">
              <div class="output-label">错误 (stderr)</div>
              <pre>{{ codeExerciseState[bi].output.stderr }}</pre>
            </div>
            <div v-if="!codeExerciseState[bi].output.stdout && !codeExerciseState[bi].output.stderr" class="output-empty">
              程序无输出
            </div>
          </div>

          <div v-if="codeExerciseState[bi]?.submitted" class="exercise-reference">
            <strong>参考答案：</strong>
            <pre><code>{{ block.code }}</code></pre>
          </div>
        </div>
      </div>
    </div>
    <div v-if="codeBlocks.length === 0" class="markdown-body">
      <MarkdownRenderer :content="content" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import { useCodeHighlight } from '@/composables/useCodeHighlight'
import { parseCodeContent } from '@/utils/codeParser'
import { executeCode } from '@/api/agents'
import { CopyDocument, VideoPlay } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  content: { type: String, default: '' }
})

const { highlightAll } = useCodeHighlight()
const codeDetailRef = ref(null)
const codeExerciseState = ref({})

const supportedLanguages = [
  { label: 'Python', value: 'python' },
  { label: 'JavaScript', value: 'javascript' },
  { label: 'Java', value: 'java' },
  { label: 'C', value: 'c' },
  { label: 'C++', value: 'cpp' },
  { label: 'Go', value: 'go' },
  { label: 'Rust', value: 'rust' },
  { label: 'TypeScript', value: 'typescript' },
  { label: 'SQL', value: 'sql' }
]

// 代码块语言标识 → Piston 语言名映射
const LANG_MAP = {
  'python': 'python', 'py': 'python',
  'javascript': 'javascript', 'js': 'javascript',
  'java': 'java',
  'c': 'c',
  'cpp': 'cpp', 'c++': 'cpp',
  'go': 'go', 'golang': 'go',
  'rust': 'rust', 'rs': 'rust',
  'typescript': 'typescript', 'ts': 'typescript',
  'sql': 'sql'
}

const codeBlocks = computed(() => {
  if (!props.content) return []
  return parseCodeContent(props.content)
})

const initCodeExerciseState = (blocks) => {
  const state = {}
  blocks.forEach((block, i) => {
    if (block.type === 'code') {
      const detectedLang = LANG_MAP[(block.language || '').toLowerCase()] || 'python'
      state[i] = {
        code: '',
        submitted: false,
        running: false,
        output: null,
        language: detectedLang,
        stdin: ''
      }
    }
  })
  codeExerciseState.value = state
}

const onLangChange = (bi) => {
  if (codeExerciseState.value[bi]) {
    codeExerciseState.value[bi].output = null
  }
}

const copyCode = async (code) => {
  try {
    await navigator.clipboard.writeText(code)
    ElMessage.success('代码已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败')
  }
}

const runCode = async (bi) => {
  const state = codeExerciseState.value[bi]
  if (!state?.code.trim()) {
    ElMessage.warning('请先编写代码')
    return
  }
  state.running = true
  state.output = null
  try {
    const res = await executeCode({
      language: state.language,
      code: state.code,
      stdin: state.stdin || ''
    })
    if (res.code === 1000) {
      state.output = res.data
    } else {
      ElMessage.error(res.message || '代码执行失败')
    }
  } catch (e) {
    ElMessage.error('代码执行失败: ' + (e.message || '网络错误'))
  } finally {
    state.running = false
  }
}

const resetExercise = (bi) => {
  const state = codeExerciseState.value[bi]
  if (state) {
    state.code = ''
    state.output = null
    state.submitted = false
    state.stdin = ''
  }
}

const submitCodeExercise = (bi) => {
  codeExerciseState.value[bi].submitted = true
}

watch(() => props.content, (newContent) => {
  if (newContent) {
    const blocks = parseCodeContent(newContent)
    initCodeExerciseState(blocks)
    nextTick(() => {
      if (codeDetailRef.value) {
        highlightAll(codeDetailRef.value)
      }
    })
  }
}, { immediate: true })
</script>

<style lang="scss" scoped>
.code-exercise {
  .code-block-section {
    margin-bottom: 20px;
  }

  .code-text-part {
    margin-bottom: 12px;
  }

  .code-block-item {
    border: 1px solid $border-lighter;
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 12px;

    pre {
      background: $code-bg;
      color: $code-text;
      padding: 16px;
      margin: 0;
      overflow-x: auto;
      font-size: 13px;
      line-height: 1.6;
      border: none;
    }

    code {
      background: transparent;
      color: inherit;
      padding: 0;
      font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
      font-size: 13px;
    }
  }

  .code-block-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 12px;
    background: $bg-tertiary;
    border-bottom: 1px solid $border-lighter;

    .header-left {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .lang-select {
      width: 130px;
    }

    .code-lang-tag {
      font-size: 12px;
      color: $text-secondary;
      font-weight: 500;
      text-transform: uppercase;
    }

    .copy-btn {
      font-size: 12px;
      color: $text-regular;

      &:hover {
        color: $theme-blue;
      }
    }
  }

  .code-exercise-section {
    padding: 12px;
    border-top: 1px solid $border-lighter;
    background: $warning-lighter-bg;

    .exercise-hint {
      font-size: 13px;
      font-weight: 600;
      color: $warning-color;
      margin-bottom: 10px;
    }

    .exercise-input-section {
      margin-top: 10px;
    }

    .exercise-actions {
      margin-top: 10px;
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }

    .exercise-output {
      margin-top: 12px;
      border: 1px solid $border-lighter;
      border-radius: 6px;
      overflow: hidden;

      .output-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 6px 12px;
        background: $bg-tertiary;
        border-bottom: 1px solid $border-lighter;

        .output-title {
          font-size: 13px;
          font-weight: 600;
          color: $text-primary;
        }
      }

      .output-block {
        padding: 8px 12px;

        .output-label {
          font-size: 12px;
          color: $text-secondary;
          margin-bottom: 4px;
          font-weight: 500;
        }

        pre {
          margin: 0;
          padding: 8px;
          background: $code-bg;
          color: $code-text;
          border-radius: 4px;
          font-size: 13px;
          line-height: 1.5;
          font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
          white-space: pre-wrap;
          word-break: break-all;
          max-height: 300px;
          overflow-y: auto;
        }

        &.stdout-block pre {
          color: #52c41a;
        }

        &.stderr-block pre {
          color: #ff4d4f;
        }

        &.stderr-block {
          border-top: 1px solid $border-lighter;
        }
      }

      .output-empty {
        padding: 16px;
        text-align: center;
        color: $text-secondary;
        font-size: 13px;
      }
    }

    .exercise-reference {
      margin-top: 12px;
      padding: 12px;
      background: $success-light-bg;
      border-radius: 6px;
      border: 1px solid $success-light-border;

      strong {
        color: $success-dark;
        display: block;
        margin-bottom: 8px;
      }

      pre {
        background: $code-bg;
        color: $code-text;
        padding: 12px;
        border-radius: 6px;
        overflow-x: auto;
        margin: 0;
        font-size: 13px;
        line-height: 1.6;
      }

      code {
        background: transparent;
        color: inherit;
        padding: 0;
        font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
      }
    }
  }
}

.code-editor-input {
  :deep(.el-textarea__inner) {
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
    font-size: 13px;
    line-height: 1.6;
    background: $code-bg;
    color: $code-text;
    border-color: $code-border;
    border-radius: 6px;
    padding: 12px;

    &::placeholder {
      color: $text-placeholder;
    }

    &:focus {
      border-color: $theme-blue;
    }
  }
}

.stdin-input {
  :deep(.el-textarea__inner) {
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
    font-size: 12px;
    line-height: 1.5;
    border-radius: 6px;
  }
}
</style>
