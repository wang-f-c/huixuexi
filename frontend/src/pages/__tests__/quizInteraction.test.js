import { describe, it, expect, beforeEach } from 'vitest'
import { ref, computed } from 'vue'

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

  const canSubmit = (qi, q) => {
    const state = quizState.value[qi]
    if (!state) return false
    if (q.type === '选择题') return state.selected !== null
    if (q.type === '填空题') return state.input.trim() !== ''
    if (q.type === '简答题') return state.text.trim() !== ''
    if (q.type === '编程题') return true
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
      const userAnswer = state.input.trim().toLowerCase()
      const correctAnswer = (q.answer || '').trim().toLowerCase()
      state.correct = userAnswer === correctAnswer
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
    getCorrectOptionIndex,
    selectOption,
    getOptionClass,
    canSubmit,
    submitAnswer,
    resetQuiz
  }
}

const sampleQuizContent = `\`\`\`json
{
  "questions": [
    {
      "type": "选择题",
      "question": "Python中哪个关键字用于定义函数？",
      "options": ["func", "def", "function", "define"],
      "answer": "B",
      "explanation": "Python使用def关键字定义函数"
    },
    {
      "type": "填空题",
      "question": "Python中用于输出的内置函数是____",
      "answer": "print",
      "explanation": "print()是Python的内置输出函数"
    },
    {
      "type": "简答题",
      "question": "请简述Python中列表和元组的区别",
      "answer": "列表可变，元组不可变",
      "explanation": "列表用[]定义，元组用()定义；列表可增删改，元组不可修改"
    },
    {
      "type": "编程题",
      "question": "编写一个函数，计算两个数的最大公约数",
      "answer": "使用辗转相除法",
      "explanation": "辗转相除法是求最大公约数的经典算法",
      "reference_code": "def gcd(a, b):\\n    while b:\\n        a, b = b, a % b\\n    return a"
    }
  ]
}
\`\`\``

describe('parseQuizData', () => {
  it('should parse valid quiz JSON content', () => {
    const result = parseQuizData(sampleQuizContent)
    expect(result).toHaveLength(4)
    expect(result[0].type).toBe('选择题')
    expect(result[0].question).toBe('Python中哪个关键字用于定义函数？')
    expect(result[0].options).toEqual(['func', 'def', 'function', 'define'])
    expect(result[0].answer).toBe('B')
  })

  it('should return empty array for null content', () => {
    expect(parseQuizData(null)).toEqual([])
  })

  it('should return empty array for empty content', () => {
    expect(parseQuizData('')).toEqual([])
  })

  it('should return empty array for content without JSON block', () => {
    expect(parseQuizData('just some text')).toEqual([])
  })

  it('should use default type when type is missing', () => {
    const content = '```json\n{"questions": [{"question": "test"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].type).toBe('选择题')
  })

  it('should support question_type as alias for type', () => {
    const content = '```json\n{"questions": [{"question_type": "填空题", "question": "test"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].type).toBe('填空题')
  })

  it('should support correct_answer as alias for answer', () => {
    const content = '```json\n{"questions": [{"type": "选择题", "question": "test", "correct_answer": "A"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].answer).toBe('A')
  })

  it('should support analysis as alias for explanation', () => {
    const content = '```json\n{"questions": [{"type": "选择题", "question": "test", "analysis": "解析内容"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].explanation).toBe('解析内容')
  })

  it('should support reference_code field for code', () => {
    const content = '```json\n{"questions": [{"type": "编程题", "question": "test", "reference_code": "print(1)"}]}\n```'
    const result = parseQuizData(content)
    expect(result[0].code).toBe('print(1)')
  })
})

describe('Quiz Interactive System', () => {
  let system

  beforeEach(() => {
    system = createQuizSystem()
    const questions = parseQuizData(sampleQuizContent)
    system.initQuizState(questions)
  })

  describe('initQuizState', () => {
    it('should initialize state for all questions', () => {
      expect(Object.keys(system.quizState.value)).toHaveLength(4)
    })

    it('should set default values for each question state', () => {
      const state = system.quizState.value[0]
      expect(state.selected).toBeNull()
      expect(state.input).toBe('')
      expect(state.text).toBe('')
      expect(state.submitted).toBe(false)
      expect(state.correct).toBeNull()
      expect(state.selfAssessment).toBeNull()
      expect(state.showCode).toBe(false)
    })
  })

  describe('选择题 (Choice Questions)', () => {
    it('should select an option', () => {
      system.selectOption(0, 1)
      expect(system.quizState.value[0].selected).toBe(1)
    })

    it('should not change selection after submission', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      system.selectOption(0, 2)
      expect(system.quizState.value[0].selected).toBe(1)
    })

    it('should return correct option index for letter answer', () => {
      const idx = system.getCorrectOptionIndex(system.quizQuestions.value[0])
      expect(idx).toBe(1)
    })

    it('should mark correct when right option selected', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.quizState.value[0].correct).toBe(true)
    })

    it('should mark wrong when wrong option selected', () => {
      system.selectOption(0, 0)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.quizState.value[0].correct).toBe(false)
    })

    it('should return option-selected class before submission', () => {
      system.selectOption(0, 1)
      expect(system.getOptionClass(0, 1, system.quizQuestions.value[0])).toBe('option-selected')
    })

    it('should return option-correct class for correct answer after submission', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.getOptionClass(0, 1, system.quizQuestions.value[0])).toBe('option-correct')
    })

    it('should return option-wrong class for wrong selection after submission', () => {
      system.selectOption(0, 0)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.getOptionClass(0, 0, system.quizQuestions.value[0])).toBe('option-wrong')
    })

    it('should return option-disabled class for unselected options after submission', () => {
      system.selectOption(0, 0)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.getOptionClass(0, 2, system.quizQuestions.value[0])).toBe('option-disabled')
    })

    it('should not allow submission without selection', () => {
      expect(system.canSubmit(0, system.quizQuestions.value[0])).toBe(false)
    })

    it('should allow submission with selection', () => {
      system.selectOption(0, 1)
      expect(system.canSubmit(0, system.quizQuestions.value[0])).toBe(true)
    })
  })

  describe('填空题 (Fill-in-the-blank Questions)', () => {
    it('should mark correct when answer matches', () => {
      system.quizState.value[1].input = 'print'
      system.submitAnswer(1, system.quizQuestions.value[1])
      expect(system.quizState.value[1].correct).toBe(true)
    })

    it('should mark wrong when answer does not match', () => {
      system.quizState.value[1].input = 'echo'
      system.submitAnswer(1, system.quizQuestions.value[1])
      expect(system.quizState.value[1].correct).toBe(false)
    })

    it('should be case-insensitive', () => {
      system.quizState.value[1].input = 'Print'
      system.submitAnswer(1, system.quizQuestions.value[1])
      expect(system.quizState.value[1].correct).toBe(true)
    })

    it('should not allow submission with empty input', () => {
      expect(system.canSubmit(1, system.quizQuestions.value[1])).toBe(false)
    })

    it('should allow submission with non-empty input', () => {
      system.quizState.value[1].input = 'print'
      expect(system.canSubmit(1, system.quizQuestions.value[1])).toBe(true)
    })
  })

  describe('简答题 (Essay Questions)', () => {
    it('should set correct to null after submission', () => {
      system.quizState.value[2].text = '列表可变，元组不可变'
      system.submitAnswer(2, system.quizQuestions.value[2])
      expect(system.quizState.value[2].correct).toBeNull()
      expect(system.quizState.value[2].submitted).toBe(true)
    })

    it('should not allow submission with empty text', () => {
      expect(system.canSubmit(2, system.quizQuestions.value[2])).toBe(false)
    })

    it('should allow self-assessment after submission', () => {
      system.quizState.value[2].text = 'some answer'
      system.submitAnswer(2, system.quizQuestions.value[2])
      system.quizState.value[2].selfAssessment = 'mastered'
      expect(system.quizState.value[2].selfAssessment).toBe('mastered')
    })

    it('should support review self-assessment', () => {
      system.quizState.value[2].text = 'some answer'
      system.submitAnswer(2, system.quizQuestions.value[2])
      system.quizState.value[2].selfAssessment = 'review'
      expect(system.quizState.value[2].selfAssessment).toBe('review')
    })
  })

  describe('编程题 (Programming Questions)', () => {
    it('should allow submission without any input', () => {
      expect(system.canSubmit(3, system.quizQuestions.value[3])).toBe(true)
    })

    it('should set correct to null after submission', () => {
      system.submitAnswer(3, system.quizQuestions.value[3])
      expect(system.quizState.value[3].correct).toBeNull()
      expect(system.quizState.value[3].submitted).toBe(true)
    })

    it('should toggle showCode', () => {
      expect(system.quizState.value[3].showCode).toBe(false)
      system.quizState.value[3].showCode = true
      expect(system.quizState.value[3].showCode).toBe(true)
    })
  })

  describe('Progress and Score', () => {
    it('should start with 0 progress', () => {
      expect(system.quizAnsweredCount.value).toBe(0)
      expect(system.quizProgressPercent.value).toBe(0)
    })

    it('should update progress after answering', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.quizAnsweredCount.value).toBe(1)
      expect(system.quizProgressPercent.value).toBe(25)
    })

    it('should calculate score correctly', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.quizScore.value).toBe(1)
    })

    it('should count only auto-gradable questions for total score', () => {
      expect(system.quizAutoScoreTotal.value).toBe(2)
    })

    it('should reach 100% when all questions answered', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      system.quizState.value[1].input = 'print'
      system.submitAnswer(1, system.quizQuestions.value[1])
      system.quizState.value[2].text = 'answer'
      system.submitAnswer(2, system.quizQuestions.value[2])
      system.submitAnswer(3, system.quizQuestions.value[3])
      expect(system.quizProgressPercent.value).toBe(100)
    })
  })

  describe('resetQuiz', () => {
    it('should reset all quiz state', () => {
      system.selectOption(0, 1)
      system.submitAnswer(0, system.quizQuestions.value[0])
      expect(system.quizState.value[0].submitted).toBe(true)

      system.resetQuiz()
      expect(system.quizState.value[0].submitted).toBe(false)
      expect(system.quizState.value[0].selected).toBeNull()
      expect(system.quizState.value[0].correct).toBeNull()
      expect(system.quizAnsweredCount.value).toBe(0)
      expect(system.quizScore.value).toBe(0)
    })

    it('should preserve questions after reset', () => {
      const count = system.quizQuestions.value.length
      system.resetQuiz()
      expect(system.quizQuestions.value.length).toBe(count)
    })
  })

  describe('getCorrectOptionIndex edge cases', () => {
    it('should handle answer with format "A. text"', () => {
      const q = { answer: 'A. some option', options: ['some option', 'other'] }
      expect(system.getCorrectOptionIndex(q)).toBe(0)
    })

    it('should handle answer as full option text', () => {
      const q = { answer: 'some option', options: ['some option', 'other'] }
      expect(system.getCorrectOptionIndex(q)).toBe(0)
    })

    it('should return -1 for unresolvable answer', () => {
      const q = { answer: 'Z', options: ['A', 'B'] }
      expect(system.getCorrectOptionIndex(q)).toBe(-1)
    })

    it('should return -1 for empty answer', () => {
      const q = { answer: '', options: ['A', 'B'] }
      expect(system.getCorrectOptionIndex(q)).toBe(-1)
    })
  })
})
