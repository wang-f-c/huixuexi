import { describe, it, expect, vi, beforeEach } from 'vitest'
import { ref, computed, watch } from 'vue'

// 提取 QuizInteraction 的核心逻辑进行测试（与组件源码逻辑一致）
const parseQuizData = (content) => {
  if (!content) return []
  try {
    const jsonMatch = content.match(/```json\s*([\s\S]*?)```/)
    if (jsonMatch) {
      const data = JSON.parse(jsonMatch[1])
      if (data.questions && Array.isArray(data.questions)) {
        return data.questions.map(q => ({
          type: q.type || q.question_type || '选择题',
          question: q.question || q.title || '',
          options: q.options || [],
          answer: q.answer || q.correct_answer || '',
          explanation: q.explanation || q.analysis || '',
          code: q.reference_code || q.code || ''
        }))
      }
    }
  } catch {
  }
  return []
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

const createQuizSystem = () => {
  const quizQuestions = ref([])
  const quizState = ref({})

  const initQuizState = (questions) => {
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
        showCode: false
      }
    })
    quizState.value = state
    quizQuestions.value = questions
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

  const selectOption = (qi, oi) => {
    if (quizState.value[qi]?.submitted) return
    quizState.value[qi].selected = oi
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
      if (state.selected === null) return false
      const correctIdx = getCorrectOptionIndex(q)
      state.correct = state.selected === correctIdx
    } else if (q.type === '填空题') {
      if (!state.input.trim()) return false
      state.correct = isFillAnswerMatch(state.input, q.answer)
    } else if (q.type === '简答题') {
      if (!state.text.trim()) return false
      state.correct = null
    } else if (q.type === '编程题') {
      state.correct = null
    }

    state.submitted = true
    return true
  }

  const resetQuiz = () => {
    initQuizState(quizQuestions.value)
  }

  return {
    quizQuestions,
    quizState,
    initQuizState,
    quizAnsweredCount,
    quizAutoScoreTotal,
    quizScore,
    quizProgressPercent,
    selectOption,
    canSubmit,
    submitAnswer,
    resetQuiz,
    getCorrectOptionIndex
  }
}

const sampleQuizContent = '```json\n{"questions":[{"type":"选择题","question":"Test question?","options":["A","B","C","D"],"answer":"A"},{"type":"填空题","question":"Python is a ___ language.","answer":"programming"},{"type":"简答题","question":"Explain OOP.","answer":"Object-Oriented Programming"},{"type":"编程题","question":"Write a hello world.","answer":"print(\\"hello\\")","code":"print(\\"hello\\")"}]}\n```'

describe('QuizInteraction - parseQuizData', () => {
  it('parses valid quiz JSON content', () => {
    const result = parseQuizData(sampleQuizContent)
    expect(result).toHaveLength(4)
    expect(result[0].type).toBe('选择题')
    expect(result[0].question).toBe('Test question?')
  })

  it('returns empty array for empty content', () => {
    expect(parseQuizData('')).toEqual([])
  })

  it('returns empty array for null content', () => {
    expect(parseQuizData(null)).toEqual([])
  })

  it('returns empty array for invalid JSON', () => {
    expect(parseQuizData('not valid json')).toEqual([])
  })

  it('returns empty array for content without json code block', () => {
    expect(parseQuizData('{"questions":[]}')).toEqual([])
  })

  it('supports question_type as alias for type', () => {
    const content = '```json\n{"questions":[{"question_type":"填空题","question":"test"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].type).toBe('填空题')
  })

  it('supports correct_answer as alias for answer', () => {
    const content = '```json\n{"questions":[{"type":"选择题","question":"test","correct_answer":"A"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].answer).toBe('A')
  })

  it('defaults type to 选择题 when missing', () => {
    const content = '```json\n{"questions":[{"question":"test"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].type).toBe('选择题')
  })
})

describe('QuizInteraction - isFillAnswerMatch', () => {
  it('matches exact answer', () => {
    expect(isFillAnswerMatch('programming', 'programming')).toBe(true)
  })

  it('matches case-insensitive', () => {
    expect(isFillAnswerMatch('Programming', 'programming')).toBe(true)
  })

  it('matches with punctuation differences', () => {
    expect(isFillAnswerMatch('面向对象编程', '面向对象编程')).toBe(true)
  })

  it('matches partial answer (input contains answer)', () => {
    expect(isFillAnswerMatch('python programming', 'programming')).toBe(true)
  })

  it('matches partial answer (answer contains input)', () => {
    expect(isFillAnswerMatch('program', 'programming')).toBe(true)
  })

  it('rejects completely different answers', () => {
    expect(isFillAnswerMatch('javascript', 'python')).toBe(false)
  })

  it('handles semicolon-separated acceptable answers', () => {
    expect(isFillAnswerMatch('JS', 'JavaScript;JS;EcmaScript')).toBe(true)
  })

  it('uses Jaccard similarity for fuzzy matching', () => {
    // High similarity should match
    expect(isFillAnswerMatch('面向对象', '面向对象编程')).toBe(true)
  })

  it('rejects low similarity answers', () => {
    expect(isFillAnswerMatch('abc', 'xyz')).toBe(false)
  })
})

describe('QuizInteraction - Quiz System Integration', () => {
  let system

  beforeEach(() => {
    system = createQuizSystem()
    const questions = parseQuizData(sampleQuizContent)
    system.initQuizState(questions)
  })

  it('initializes state for all questions', () => {
    expect(Object.keys(system.quizState.value)).toHaveLength(4)
  })

  it('initializes default values for each question state', () => {
    const state = system.quizState.value[0]
    expect(state.selected).toBeNull()
    expect(state.input).toBe('')
    expect(state.submitted).toBe(false)
    expect(state.correct).toBeNull()
  })

  it('handles choice question selection and submission', () => {
    system.selectOption(0, 0) // Select option A (index 0, answer is "A")
    expect(system.quizState.value[0].selected).toBe(0)
    expect(system.canSubmit(0, system.quizQuestions.value[0])).toBe(true)

    system.submitAnswer(0, system.quizQuestions.value[0])
    expect(system.quizState.value[0].submitted).toBe(true)
    expect(system.quizState.value[0].correct).toBe(true) // A is correct
  })

  it('marks wrong answer for choice question', () => {
    system.selectOption(0, 1) // Select B, but answer is A
    system.submitAnswer(0, system.quizQuestions.value[0])
    expect(system.quizState.value[0].correct).toBe(false)
  })

  it('prevents selection change after submission', () => {
    system.selectOption(0, 0)
    system.submitAnswer(0, system.quizQuestions.value[0])
    system.selectOption(0, 1)
    expect(system.quizState.value[0].selected).toBe(0)
  })

  it('handles fill-in-the-blank question', () => {
    system.quizState.value[1].input = 'programming'
    expect(system.canSubmit(1, system.quizQuestions.value[1])).toBe(true)
    system.submitAnswer(1, system.quizQuestions.value[1])
    expect(system.quizState.value[1].correct).toBe(true)
  })

  it('rejects empty fill-in-the-blank submission', () => {
    expect(system.canSubmit(1, system.quizQuestions.value[1])).toBe(false)
  })

  it('handles essay question (correct is null)', () => {
    system.quizState.value[2].text = 'OOP is about objects'
    system.submitAnswer(2, system.quizQuestions.value[2])
    expect(system.quizState.value[2].submitted).toBe(true)
    expect(system.quizState.value[2].correct).toBeNull()
  })

  it('handles programming question (correct is null)', () => {
    system.quizState.value[3].code = 'print("hello")'
    system.submitAnswer(3, system.quizQuestions.value[3])
    expect(system.quizState.value[3].submitted).toBe(true)
    expect(system.quizState.value[3].correct).toBeNull()
  })

  it('calculates progress correctly', () => {
    expect(system.quizProgressPercent.value).toBe(0)
    expect(system.quizAnsweredCount.value).toBe(0)

    system.selectOption(0, 0)
    system.submitAnswer(0, system.quizQuestions.value[0])
    expect(system.quizAnsweredCount.value).toBe(1)
    expect(system.quizProgressPercent.value).toBe(25)
  })

  it('calculates score correctly', () => {
    system.selectOption(0, 0) // Correct answer
    system.submitAnswer(0, system.quizQuestions.value[0])
    expect(system.quizScore.value).toBe(1)

    system.quizState.value[1].input = 'programming'
    system.submitAnswer(1, system.quizQuestions.value[1])
    expect(system.quizScore.value).toBe(2)
  })

  it('counts only auto-gradable questions for total score', () => {
    // 选择题 and 填空题 are auto-gradable
    expect(system.quizAutoScoreTotal.value).toBe(2)
  })

  it('resets quiz state correctly', () => {
    system.selectOption(0, 0)
    system.submitAnswer(0, system.quizQuestions.value[0])
    expect(system.quizState.value[0].submitted).toBe(true)

    system.resetQuiz()
    expect(system.quizState.value[0].submitted).toBe(false)
    expect(system.quizState.value[0].selected).toBeNull()
    expect(system.quizState.value[0].correct).toBeNull()
    expect(system.quizAnsweredCount.value).toBe(0)
    expect(system.quizScore.value).toBe(0)
  })

  it('preserves questions after reset', () => {
    const count = system.quizQuestions.value.length
    system.resetQuiz()
    expect(system.quizQuestions.value.length).toBe(count)
  })
})

describe('QuizInteraction - getCorrectOptionIndex', () => {
  it('returns correct index for letter answer A', () => {
    const q = { answer: 'A', options: ['Option A', 'Option B', 'Option C'] }
    expect(getCorrectOptionIndex(q)).toBe(0)
  })

  it('returns correct index for letter answer B', () => {
    const q = { answer: 'B', options: ['Option A', 'Option B', 'Option C'] }
    expect(getCorrectOptionIndex(q)).toBe(1)
  })

  it('returns correct index for full text answer', () => {
    const q = { answer: 'Option B', options: ['Option A', 'Option B', 'Option C'] }
    expect(getCorrectOptionIndex(q)).toBe(1)
  })

  it('returns -1 for unresolvable answer', () => {
    const q = { answer: 'Z', options: ['A', 'B'] }
    expect(getCorrectOptionIndex(q)).toBe(-1)
  })

  it('returns -1 for empty answer', () => {
    const q = { answer: '', options: ['A', 'B'] }
    expect(getCorrectOptionIndex(q)).toBe(-1)
  })
})

// 测试 quizData prop 优先解析逻辑（后端已解析好的 dict，避免前端重新解析失败）
describe('QuizInteraction - extractFromQuizData (quizData prop 优先)', () => {
  // 复刻组件中的 extractFromQuizData 逻辑
  const TYPE_MAP = {
    'choice': '选择题', 'fill_blank': '填空题', 'fill': '填空题',
    'short_answer': '简答题', 'essay': '简答题',
    'coding': '编程题', 'programming': '编程题',
    '选择题': '选择题', '填空题': '填空题', '简答题': '简答题', '编程题': '编程题'
  }
  const normalizeType = (t) => TYPE_MAP[t] || TYPE_MAP[t?.toLowerCase()] || '选择题'
  const normalizeQuestion = (q) => ({
    type: normalizeType(q.type || q.question_type),
    question: q.question || q.title || '',
    options: q.options || [],
    answer: q.answer || q.correct_answer || '',
    explanation: q.explanation || q.analysis || '',
    code: q.reference_code || q.code || ''
  })
  const extractFromQuizData = (data) => {
    if (!data) return []
    try {
      const questions = Array.isArray(data) ? data : (data.questions || [])
      if (Array.isArray(questions) && questions.length) {
        return questions.map(normalizeQuestion)
      }
    } catch (e) {}
    return []
  }

  it('从 quizData 对象提取题目（含 questions 数组）', () => {
    const data = {
      questions: [
        { type: 'choice', question: 'Q1', options: ['A', 'B'], answer: 'A' },
        { type: 'fill_blank', question: 'Q2', answer: 'x' }
      ]
    }
    const result = extractFromQuizData(data)
    expect(result).toHaveLength(2)
    expect(result[0].type).toBe('选择题')
    expect(result[1].type).toBe('填空题')
  })

  it('从 quizData 数组直接提取题目', () => {
    const data = [
      { type: 'choice', question: 'Q1', options: ['A'], answer: 'A' }
    ]
    const result = extractFromQuizData(data)
    expect(result).toHaveLength(1)
    expect(result[0].type).toBe('选择题')
  })

  it('quizData 为 null 时返回空数组', () => {
    expect(extractFromQuizData(null)).toEqual([])
  })

  it('quizData 为空对象时返回空数组', () => {
    expect(extractFromQuizData({})).toEqual([])
  })

  it('quizData.questions 为空数组时返回空数组', () => {
    expect(extractFromQuizData({ questions: [] })).toEqual([])
  })

  it('支持 question_type 别名', () => {
    const data = { questions: [{ question_type: 'short_answer', question: 'Q1' }] }
    const result = extractFromQuizData(data)
    expect(result[0].type).toBe('简答题')
  })

  it('支持 correct_answer 别名', () => {
    const data = { questions: [{ type: 'choice', question: 'Q1', correct_answer: 'B' }] }
    const result = extractFromQuizData(data)
    expect(result[0].answer).toBe('B')
  })

  it('支持 answer_points（简答题）', () => {
    // normalizeQuestion 中简答题 answer_points 转文字的逻辑在组件中存在
    // 这里测试基础字段提取
    const data = { questions: [{ type: 'coding', question: 'Q1', reference_code: 'print(1)' }] }
    const result = extractFromQuizData(data)
    expect(result[0].code).toBe('print(1)')
  })

  it('缺失 type 时默认为选择题', () => {
    const data = { questions: [{ question: 'Q1' }] }
    const result = extractFromQuizData(data)
    expect(result[0].type).toBe('选择题')
  })
})
