<template>
  <div class="quiz-interaction">
    <div v-if="!quizQuestions.length && props.content" class="quiz-empty">
      <p>题目数据解析失败，请重新生成练习题</p>
      <el-button type="primary" size="small" @click="$emit('regenerate')">重新生成</el-button>
    </div>
    <div v-else-if="!quizQuestions.length && !props.content" class="quiz-empty">
      <p>暂无练习题</p>
    </div>
    <div v-if="quizQuestions.length">
      <div class="quiz-progress-section">
        <div class="quiz-stats-row">
          <div class="quiz-stat-item">
            <span class="quiz-stat-label">答题进度</span>
            <span class="quiz-stat-value">{{ quizAnsweredCount }}/{{ quizQuestions.length }}</span>
          </div>
          <div class="quiz-stat-item">
            <span class="quiz-stat-label">得分</span>
            <span class="quiz-stat-value quiz-score-value">{{ quizScore }}/{{ quizAutoScoreTotal }}</span>
          </div>
          <el-button size="small" type="info" plain @click="resetQuiz" class="quiz-reset-btn">
            重新答题
          </el-button>
        </div>
        <el-progress
          :percentage="quizProgressPercent"
          :stroke-width="10"
          :color="quizProgressPercent === 100 ? '#52c41a' : '#1890ff'"
        />
      </div>

      <div v-for="(q, qi) in quizQuestions" :key="qi" class="quiz-item" :class="{ 'quiz-item-submitted': quizState[qi]?.submitted }">
        <div class="quiz-header">
          <el-tag size="small" :type="q.type === '编程题' ? 'danger' : q.type === '简答题' ? 'warning' : q.type === '填空题' ? '' : 'success'">
            {{ q.type }}
          </el-tag>
          <span class="quiz-number">第{{ qi + 1 }}题</span>
          <span v-if="quizState[qi]?.submitted && (q.type === '选择题' || q.type === '填空题')" class="quiz-result-badge" :class="quizState[qi].correct ? 'badge-correct' : 'badge-wrong'">
            {{ quizState[qi].correct ? '✓ 正确' : '✗ 错误' }}
          </span>
          <span v-if="quizState[qi]?.submitted && q.type === '简答题'" class="quiz-result-badge" :class="quizState[qi].selfAssessment === 'mastered' ? 'badge-correct' : quizState[qi].selfAssessment === 'review' ? 'badge-wrong' : 'badge-pending'">
            {{ quizState[qi].selfAssessment === 'mastered' ? '已掌握' : quizState[qi].selfAssessment === 'review' ? '需复习' : '待自评' }}
          </span>
        </div>
        <div class="quiz-question">{{ q.question }}</div>

        <!-- 选择题 -->
        <div v-if="q.type === '选择题' && q.options?.length" class="quiz-options">
          <div
            v-for="(opt, oi) in q.options"
            :key="oi"
            class="quiz-option"
            :class="getOptionClass(qi, oi, q)"
            @click="selectOption(qi, oi)"
          >
            <span class="option-letter">{{ String.fromCharCode(65 + oi) }}</span>
            <span class="option-text">{{ opt }}</span>
          </div>
        </div>

        <!-- 填空题 -->
        <div v-if="q.type === '填空题'" class="quiz-fill">
          <el-input
            v-model="quizState[qi].input"
            placeholder="请输入你的答案"
            :disabled="quizState[qi]?.submitted"
            clearable
          />
        </div>

        <!-- 简答题 -->
        <div v-if="q.type === '简答题'" class="quiz-essay">
          <el-input
            v-model="quizState[qi].text"
            type="textarea"
            :rows="3"
            placeholder="请输入你的回答"
            :disabled="quizState[qi]?.submitted"
          />
        </div>

        <!-- 编程题 -->
        <div v-if="q.type === '编程题'" class="quiz-programming">
          <el-input
            v-model="quizState[qi].code"
            type="textarea"
            :rows="8"
            placeholder="请在此编写代码..."
            class="code-editor-input"
            :disabled="quizState[qi]?.submitted"
          />
        </div>

        <!-- 提交按钮 -->
        <div v-if="!quizState[qi]?.submitted" class="quiz-submit-row">
          <el-button
            type="primary"
            size="small"
            @click="submitAnswer(qi, q)"
            :disabled="!canSubmit(qi, q)"
          >
            提交答案
          </el-button>
        </div>

        <!-- 提交后结果展示 -->
        <div v-if="quizState[qi]?.submitted && !quizState[qi]?.showAnalysis" class="quiz-show-analysis-row">
          <el-button size="small" type="info" text @click="quizState[qi].showAnalysis = true">查看解析</el-button>
        </div>
        <div v-if="quizState[qi]?.submitted && quizState[qi]?.showAnalysis" class="quiz-result-detail">
          <div v-if="q.type === '选择题'" class="quiz-result-content">
            <div class="quiz-answer">
              <strong>正确答案：</strong>{{ q.answer }}
            </div>
            <div v-if="q.explanation" class="quiz-explanation">
              <strong>解析：</strong>{{ q.explanation }}
            </div>
          </div>
          <div v-if="q.type === '填空题'" class="quiz-result-content">
            <div class="quiz-answer">
              <strong>正确答案：</strong>{{ q.answer }}
            </div>
            <div v-if="quizState[qi].input.trim() && !isFillAnswerMatch(quizState[qi].input, q.answer)" class="quiz-user-answer">
              <strong>你的答案：</strong>{{ quizState[qi].input }}
            </div>
            <div v-if="quizState[qi].correct && isFuzzyMatch(quizState[qi].input, q.answer)" class="quiz-fuzzy-hint">
              <el-tag size="small" type="warning">模糊匹配</el-tag>
              <span>你的答案与标准答案相似，已判定为正确</span>
            </div>
            <div v-if="q.explanation" class="quiz-explanation">
              <strong>解析：</strong>{{ q.explanation }}
            </div>
          </div>
          <div v-if="q.type === '简答题'" class="quiz-result-content">
            <div class="quiz-answer">
              <strong>参考答案：</strong>{{ q.answer }}
            </div>
            <div v-if="q.explanation" class="quiz-explanation">
              <strong>答题要点：</strong>{{ q.explanation }}
            </div>
            <div class="quiz-self-assessment">
              <span class="self-assessment-label">自我评估：</span>
              <el-button
                size="small"
                :type="quizState[qi]?.selfAssessment === 'mastered' ? 'success' : ''"
                @click="quizState[qi].selfAssessment = 'mastered'"
              >
                已掌握
              </el-button>
              <el-button
                size="small"
                :type="quizState[qi]?.selfAssessment === 'review' ? 'warning' : ''"
                @click="quizState[qi].selfAssessment = 'review'"
              >
                需复习
              </el-button>
            </div>
          </div>
          <div v-if="q.type === '编程题'" class="quiz-result-content">
            <div class="quiz-answer">
              <strong>参考答案：</strong>
              <pre><code>{{ q.code || q.answer }}</code></pre>
            </div>
            <div v-if="q.explanation" class="quiz-explanation">
              <strong>解析：</strong>{{ q.explanation }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  content: { type: String, default: '' },
  quizData: { type: [Object, Array], default: null }
})

defineEmits(['regenerate'])

const quizQuestions = ref([])
const quizState = ref({})

// 类型映射：后端输出英文类型 → 前端中文类型
const TYPE_MAP = {
  'choice': '选择题',
  'fill_blank': '填空题',
  'fill': '填空题',
  'short_answer': '简答题',
  'essay': '简答题',
  'coding': '编程题',
  'programming': '编程题',
  '选择题': '选择题',
  '填空题': '填空题',
  '简答题': '简答题',
  '编程题': '编程题'
}

const normalizeType = (t) => TYPE_MAP[t] || TYPE_MAP[t?.toLowerCase()] || '选择题'

const normalizeQuestion = (q) => {
  const type = normalizeType(q.type || q.question_type)
  let options = q.options || []
  let answer = q.answer || q.correct_answer || ''
  let explanation = q.explanation || q.analysis || ''
  let code = q.reference_code || q.code || ''

  // 简答题的 answer_points 转为文字
  if (type === '简答题' && !answer && q.answer_points) {
    if (Array.isArray(q.answer_points)) {
      answer = q.answer_points.map((p, i) => `${i + 1}. ${p}`).join('\n')
    } else {
      answer = String(q.answer_points)
    }
  }

  // 编程题的 reference_code
  if (type === '编程题' && !code && answer) {
    code = answer
  }

  // 选择题选项格式兼容
  if (type === '选择题' && options.length === 0 && q.options_text) {
    options = String(q.options_text).split(/[A-D][.、:：)\s]/).filter(s => s.trim())
  }

  return { type, question: q.question || q.title || '', options, answer, explanation, code }
}

const parseQuizData = (content) => {
  if (!content) return []

  // 预处理：去掉后端安全检查追加的来源标注（--- 分隔线之后的内容）
  let cleanContent = content
  const separatorIdx = cleanContent.indexOf('\n---\n')
  if (separatorIdx > 0) {
    cleanContent = cleanContent.substring(0, separatorIdx)
  }
  // 也处理 --- 开头的情况（安全标注可能不带\n---\n格式）
  const dashIdx = cleanContent.indexOf('\n---')
  if (dashIdx > 0 && dashIdx !== separatorIdx) {
    cleanContent = cleanContent.substring(0, dashIdx)
  }

  // 清理JSON字符串的通用方法
  const cleanJSON = (str) => {
    let s = str.trim()
    // 去掉多行注释
    s = s.replace(/\/\*[\s\S]*?\*\//g, '')
    // 去掉单行注释
    s = s.replace(/\/\/.*$/gm, '')
    // 去掉尾逗号
    s = s.replace(/,\s*([}\]])/g, '$1')
    return s
  }

  // 使用括号平衡提取第一个完整的JSON对象
  const extractBalancedJSON = (str) => {
    const startIdx = str.indexOf('{')
    if (startIdx === -1) return null
    let depth = 0
    let inString = false
    let escape = false
    for (let i = startIdx; i < str.length; i++) {
      const ch = str[i]
      if (escape) { escape = false; continue }
      if (ch === '\\') { escape = true; continue }
      if (ch === '"') { inString = !inString; continue }
      if (inString) continue
      if (ch === '{') depth++
      else if (ch === '}') {
        depth--
        if (depth === 0) return str.substring(startIdx, i + 1)
      }
    }
    return null
  }

  try {
    // 方法1: 提取 ```json ... ``` 块
    const jsonMatch = cleanContent.match(/```json\s*([\s\S]*?)```/)
    if (jsonMatch) {
      let jsonStr = cleanJSON(jsonMatch[1])
      const data = JSON.parse(jsonStr)
      if (data.questions && Array.isArray(data.questions)) {
        return data.questions.map(normalizeQuestion)
      }
    }

    // 方法2: 尝试提取 ``` ... ``` 块
    const codeMatch = cleanContent.match(/```\s*([\s\S]*?)```/)
    if (codeMatch) {
      let jsonStr = cleanJSON(codeMatch[1])
      if (jsonStr.startsWith('{')) {
        const data = JSON.parse(jsonStr)
        if (data.questions && Array.isArray(data.questions)) {
          return data.questions.map(normalizeQuestion)
        }
      }
    }

    // 方法3: 使用括号平衡提取JSON对象（更可靠）
    const extracted = extractBalancedJSON(cleanContent)
    if (extracted) {
      let jsonStr = cleanJSON(extracted)
      try {
        const data = JSON.parse(jsonStr)
        if (data.questions && Array.isArray(data.questions)) {
          return data.questions.map(normalizeQuestion)
        }
      } catch (e) {
        // 括号平衡提取的JSON仍可能有问题，继续尝试
      }
    }

    // 方法4: 从纯文本中提取题目（兜底方案）
    return parseTextQuestions(cleanContent)
  } catch (e) {
    console.warn('Quiz JSON解析失败，尝试文本提取:', e)
    return parseTextQuestions(cleanContent)
  }
}

// 从纯文本中提取题目（兜底）
const parseTextQuestions = (content) => {
  const questions = []
  // 匹配 "1." "2." 等编号的题目
  const lines = content.split('\n').filter(l => l.trim())
  let currentQ = null

  for (const line of lines) {
    const qMatch = line.match(/^(\d+)[.、)）]\s*(.+)/)
    if (qMatch) {
      if (currentQ) questions.push(currentQ)
      currentQ = { type: '简答题', question: qMatch[2].trim(), options: [], answer: '', explanation: '', code: '' }
      // 检测是否选择题（有A/B/C/D选项）
    } else if (currentQ) {
      const optMatch = line.match(/^([A-D])[.、:：)\s]+(.+)/)
      if (optMatch && currentQ.type === '简答题') {
        currentQ.type = '选择题'
        currentQ.options.push(optMatch[2].trim())
      } else if (line.includes('答案') || line.includes('answer')) {
        const ansMatch = line.match(/[:：]\s*(.+)/)
        if (ansMatch) currentQ.answer = ansMatch[1].trim()
      } else if (line.includes('解析') || line.includes('explanation')) {
        const expMatch = line.match(/[:：]\s*(.+)/)
        if (expMatch) currentQ.explanation = expMatch[1].trim()
      }
    }
  }
  if (currentQ) questions.push(currentQ)
  return questions
}

const initQuizState = (questions) => {
  const autoShow = localStorage.getItem('autoShowAnalysis') !== 'false'
  const state = {}
  questions.forEach((_, i) => {
    state[i] = {
      selected: null,
      input: '',
      text: '',
      code: '',
      submitted: false,
      correct: null,
      selfAssessment: null,
      showCode: false,
      showAnalysis: autoShow
    }
  })
  quizState.value = state
}

const quizAnsweredCount = computed(() => {
  return Object.values(quizState.value).filter(s => s.submitted).length
})

const quizAutoScoreTotal = computed(() => {
  return quizQuestions.value.filter(q => q.type === '选择题' || q.type === '填空题').length
})

const quizScore = computed(() => {
  return Object.values(quizState.value).filter(s => s.correct === true).length
})

const quizProgressPercent = computed(() => {
  if (quizQuestions.value.length === 0) return 0
  return Math.round((quizAnsweredCount.value / quizQuestions.value.length) * 100)
})

const getCorrectOptionIndex = (q) => {
  const answerStr = (q.answer || '').trim().toUpperCase()
  if (answerStr.length >= 1) {
    const firstChar = answerStr.charAt(0)
    const code = firstChar.charCodeAt(0)
    if (code >= 65 && code <= 90) {
      const idx = code - 65
      if (idx < (q.options?.length || 0)) return idx
    }
  }
  if (q.options?.length) {
    for (let i = 0; i < q.options.length; i++) {
      if (q.options[i].trim().toUpperCase() === answerStr) return i
    }
  }
  return -1
}

const selectOption = (qi, oi) => {
  if (quizState.value[qi]?.submitted) return
  quizState.value[qi].selected = oi
}

const getOptionClass = (qi, oi, q) => {
  const state = quizState.value[qi]
  if (!state) return ''
  if (state.submitted) {
    const correctIdx = getCorrectOptionIndex(q)
    if (oi === correctIdx) return 'option-correct'
    if (oi === state.selected && oi !== correctIdx) return 'option-wrong'
    return 'option-disabled'
  }
  if (state.selected === oi) return 'option-selected'
  return ''
}

const normalizeStr = (s) => String(s).trim().toLowerCase().replace(/[，。、；：！？\s（）()""''《》【】\[\]]/g, '')

const calcJaccardSimilarity = (a, b) => {
  if (!a || !b) return 0
  const setA = new Set(a.split(''))
  const setB = new Set(b.split(''))
  const intersection = new Set([...setA].filter(x => setB.has(x)))
  const union = new Set([...setA, ...setB])
  return union.size === 0 ? 0 : intersection.size / union.size
}

const isFillAnswerMatch = (input, answer) => {
  const normInput = normalizeStr(input)
  const normAnswer = normalizeStr(answer)

  if (normInput === normAnswer) return true

  const acceptableAnswers = normAnswer.split(/[;；|｜]/).map(s => s.trim()).filter(Boolean)
  for (const acc of acceptableAnswers) {
    if (normInput === acc) return true
  }

  if (normInput && normAnswer) {
    if (normInput.includes(normAnswer) || normAnswer.includes(normInput)) return true
    for (const acc of acceptableAnswers) {
      if (normInput.includes(acc) || acc.includes(normInput)) return true
    }
  }

  if (calcJaccardSimilarity(normInput, normAnswer) >= 0.7) return true
  for (const acc of acceptableAnswers) {
    if (calcJaccardSimilarity(normInput, acc) >= 0.7) return true
  }

  return false
}

const isFuzzyMatch = (input, answer) => {
  const normInput = normalizeStr(input)
  const normAnswer = normalizeStr(answer)
  if (normInput === normAnswer) return false
  const acceptableAnswers = normAnswer.split(/[;；|｜]/).map(s => s.trim()).filter(Boolean)
  for (const acc of acceptableAnswers) {
    if (normInput === acc) return false
  }
  return true
}

const canSubmit = (qi, q) => {
  const state = quizState.value[qi]
  if (!state) return false
  if (q.type === '选择题') return state.selected !== null
  if (q.type === '填空题') return state.input.trim() !== ''
  if (q.type === '简答题') return state.text.trim() !== ''
  if (q.type === '编程题') return (state.code || '').trim() !== ''
  return false
}

const submitAnswer = (qi, q) => {
  const state = quizState.value[qi]
  if (!state) return

  if (q.type === '选择题') {
    if (state.selected === null) {
      ElMessage.warning('请先选择一个选项')
      return
    }
    const correctIdx = getCorrectOptionIndex(q)
    state.correct = state.selected === correctIdx
  } else if (q.type === '填空题') {
    if (!state.input.trim()) {
      ElMessage.warning('请先输入答案')
      return
    }
    state.correct = isFillAnswerMatch(state.input, q.answer)
  } else if (q.type === '简答题') {
    if (!state.text.trim()) {
      ElMessage.warning('请先输入你的回答')
      return
    }
    state.correct = null
  } else if (q.type === '编程题') {
    state.correct = null
  }

  state.submitted = true
}

const resetQuiz = () => {
  initQuizState(quizQuestions.value)
}

// 从 quizData prop 提取题目（优先于 content 解析）
const extractFromQuizData = (data) => {
  if (!data) return []
  try {
    const questions = Array.isArray(data) ? data : (data.questions || [])
    if (Array.isArray(questions) && questions.length) {
      return questions.map(normalizeQuestion)
    }
  } catch (e) {
    console.warn('quizData 提取失败:', e)
  }
  return []
}

watch([() => props.content, () => props.quizData], () => {
  // 优先使用后端已解析的 quizData
  if (props.quizData) {
    const questions = extractFromQuizData(props.quizData)
    if (questions.length) {
      quizQuestions.value = questions
      initQuizState(questions)
      return
    }
  }
  // 回退到 content 字符串解析
  if (props.content) {
    const questions = parseQuizData(props.content)
    quizQuestions.value = questions
    initQuizState(questions)
  }
}, { immediate: true })
</script>

<style lang="scss" scoped>
.quiz-interaction {
  .quiz-empty {
    text-align: center;
    padding: 40px 20px;
    color: $text-secondary;

    p {
      font-size: 14px;
      margin-bottom: 16px;
    }
  }

  .quiz-progress-section {
    background: linear-gradient(135deg, #f0f7ff, #e8f4fd);
    border: 1px solid $primary-lighter-border;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 16px;

    .quiz-stats-row {
      display: flex;
      align-items: center;
      gap: 24px;
      margin-bottom: 10px;

      .quiz-stat-item {
        display: flex;
        align-items: center;
        gap: 6px;

        .quiz-stat-label {
          font-size: 13px;
          color: $text-regular;
        }

        .quiz-stat-value {
          font-size: 15px;
          font-weight: 700;
          color: $theme-blue;
        }

        .quiz-score-value {
          color: $success-color;
        }
      }

      .quiz-reset-btn {
        margin-left: auto;
      }
    }
  }

  .quiz-item {
    border: 1px solid $border-color;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
    transition: border-color 0.3s;

    &.quiz-item-submitted {
      border-color: $border-disabled;
      background: $bg-tertiary;
    }
  }

  .quiz-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }

  .quiz-number {
    font-weight: 600;
    color: $text-primary;
  }

  .quiz-result-badge {
    font-size: 12px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 10px;
    margin-left: 4px;

    &.badge-correct {
      color: $success-color;
      background: $success-light-bg;
      border: 1px solid $success-light-border;
    }

    &.badge-wrong {
      color: $danger-color;
      background: $danger-light-bg;
      border: 1px solid $danger-light-border;
    }

    &.badge-pending {
      color: $warning-color;
      background: $warning-light-bg;
      border: 1px solid $warning-light-border;
    }
  }

  .quiz-question {
    font-size: 14px;
    line-height: 1.7;
    margin-bottom: 12px;
    color: $text-primary;
    font-weight: 500;
  }

  .quiz-options {
    margin: 8px 0 12px;

    .quiz-option {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 14px;
      margin: 6px 0;
      background: $bg-primary;
      border: 2px solid transparent;
      border-radius: 8px;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.25s;
      user-select: none;

      &:hover:not(.option-correct):not(.option-wrong):not(.option-disabled) {
        background: $primary-lighter-bg;
        border-color: $primary-border-light;
      }

      .option-letter {
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: $border-dashed;
        color: $text-regular;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        font-size: 12px;
        flex-shrink: 0;
        transition: all 0.25s;
      }

      .option-text {
        flex: 1;
        line-height: 1.5;
      }

      &.option-selected {
        background: $primary-lighter-bg;
        border-color: $theme-blue;

        .option-letter {
          background: $theme-blue;
          color: #fff;
        }
      }

      &.option-correct {
        background: $success-light-bg;
        border-color: $success-color;

        .option-letter {
          background: $success-color;
          color: #fff;
        }
      }

      &.option-wrong {
        background: $danger-light-bg;
        border-color: $danger-color;

        .option-letter {
          background: $danger-color;
          color: #fff;
        }
      }

      &.option-disabled {
        opacity: 0.5;
        cursor: default;
      }
    }
  }

  .quiz-fill {
    margin: 8px 0 12px;
  }

  .quiz-essay {
    margin: 8px 0 12px;
  }

  .quiz-programming {
    margin: 8px 0 12px;
  }

  .quiz-submit-row {
    margin-top: 12px;
    display: flex;
    justify-content: flex-end;
  }

  .quiz-show-analysis-row {
    margin-top: 8px;
    display: flex;
    justify-content: center;
  }

  .quiz-result-detail {
    margin-top: 12px;
    padding: 12px;
    background: $bg-tertiary;
    border-radius: 8px;
    border: 1px solid $border-lighter;

    .quiz-result-content {
      .quiz-answer {
        color: $success-color;
        margin-bottom: 6px;
        font-size: 13px;
        line-height: 1.6;

        strong {
          color: $success-dark;
        }
      }

      .quiz-user-answer {
        color: $danger-color;
        margin-bottom: 6px;
        font-size: 13px;
        line-height: 1.6;

        strong {
          color: $danger-dark;
        }
      }

      .quiz-fuzzy-hint {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 6px;
        font-size: 12px;
        color: $warning-color;
      }

      .quiz-explanation {
        color: $text-regular;
        margin-bottom: 6px;
        font-size: 13px;
        line-height: 1.6;

        strong {
          color: $text-primary;
        }
      }
    }

    .quiz-self-assessment {
      margin-top: 10px;
      padding-top: 10px;
      border-top: 1px dashed $border-color;
      display: flex;
      align-items: center;
      gap: 8px;

      .self-assessment-label {
        font-size: 13px;
        color: $text-regular;
        font-weight: 500;
      }
    }
  }

  .quiz-code {
    pre {
      background: $code-bg;
      color: $code-text;
      padding: 16px;
      border-radius: 8px;
      overflow-x: auto;
      margin-top: 8px;
      border: 1px solid $code-border;
      font-size: 13px;
      line-height: 1.6;
    }
    code {
      color: inherit;
      background: transparent;
    }
  }

  .code-fade-enter-active,
  .code-fade-leave-active {
    transition: all 0.3s ease;
    overflow: hidden;
  }

  .code-fade-enter-from,
  .code-fade-leave-to {
    opacity: 0;
    max-height: 0;
  }

  .code-fade-enter-to,
  .code-fade-leave-from {
    opacity: 1;
    max-height: 600px;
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
</style>
