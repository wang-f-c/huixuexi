<template>
  <div class="video-player">
    <!-- 动画标题 -->
    <div class="video-header" v-if="title">
      <h3>{{ title }}</h3>
      <el-tag size="small" type="info">{{ animationTypeLabel }}</el-tag>
    </div>

    <!-- 动画渲染区域 -->
    <div class="canvas-wrapper" ref="canvasWrapper">
      <iframe
        v-if="htmlCode"
        ref="animationFrame"
        :srcdoc="htmlCode"
        class="animation-iframe"
        sandbox="allow-scripts allow-same-origin"
        @load="onFrameLoad"
      ></iframe>
      <div v-else class="placeholder">
        <el-empty description="暂无动画内容" />
      </div>
    </div>

    <!-- 场景信息 -->
    <div class="scene-info" v-if="storyboard">
      <div class="scene-title">{{ currentSceneTitle }}</div>
      <div class="scene-narration">{{ currentSceneNarration }}</div>
    </div>

    <!-- 控制栏 -->
    <div class="controls">
      <el-button-group>
        <el-button :icon="VideoPlay" @click="togglePlay" :type="isPlaying ? 'primary' : ''">
          {{ isPlaying ? '暂停' : '播放' }}
        </el-button>
        <el-button :icon="ArrowLeft" @click="prevScene" :disabled="currentSceneIndex <= 0">上一幕</el-button>
        <el-button :icon="ArrowRight" @click="nextScene" :disabled="currentSceneIndex >= totalScenes - 1">下一幕</el-button>
      </el-button-group>

      <div class="progress-section">
        <el-slider
          v-model="progressValue"
          :show-tooltip="false"
          :step="1"
          :min="0"
          :max="100"
          @change="onProgressChange"
          class="progress-slider"
        />
        <span class="scene-counter">{{ currentSceneIndex + 1 }} / {{ totalScenes }}</span>
      </div>

      <!-- 语音控制 -->
      <el-button-group v-if="hasNarration">
        <el-button :icon="isSpeaking ? VideoPause : Microphone" @click="toggleSpeech" :type="isSpeaking ? 'warning' : ''">
          {{ isSpeaking ? '停止朗读' : '朗读讲解' }}
        </el-button>
      </el-button-group>
    </div>

    <!-- 场景列表 -->
    <div class="scene-list" v-if="showSceneList && storyboard && storyboard.scenes">
      <div
        v-for="(scene, index) in storyboard.scenes"
        :key="scene.id || index"
        class="scene-item"
        :class="{ active: index === currentSceneIndex }"
        @click="goToScene(index)"
      >
        <div class="scene-item-index">{{ index + 1 }}</div>
        <div class="scene-item-content">
          <div class="scene-item-title">{{ scene.title }}</div>
          <div class="scene-item-duration">{{ scene.duration }}秒</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { VideoPlay, VideoPause, ArrowLeft, ArrowRight, Microphone } from '@element-plus/icons-vue'

const props = defineProps({
  htmlCode: { type: String, default: '' },
  storyboard: { type: Object, default: null },
  title: { type: String, default: '' },
  animationType: { type: String, default: 'simulation' },
  autoPlay: { type: Boolean, default: false },
  showSceneList: { type: Boolean, default: true }
})

const emit = defineEmits(['scene-change', 'play-state-change'])

const canvasWrapper = ref(null)
const animationFrame = ref(null)
const isPlaying = ref(false)
const currentSceneIndex = ref(0)
const progressValue = ref(0)
const isSpeaking = ref(false)

const animationTypeLabels = {
  step_diagram: '步骤演示',
  comparison: '对比展示',
  flow: '流程动画',
  simulation: '模拟演示'
}

const animationTypeLabel = computed(() => animationTypeLabels[props.animationType] || '教学动画')

const totalScenes = computed(() => props.storyboard?.scenes?.length || 0)

const currentSceneTitle = computed(() => {
  if (!props.storyboard?.scenes?.[currentSceneIndex.value]) return ''
  return props.storyboard.scenes[currentSceneIndex.value].title || ''
})

const currentSceneNarration = computed(() => {
  if (!props.storyboard?.scenes?.[currentSceneIndex.value]) return ''
  return props.storyboard.scenes[currentSceneIndex.value].narration || ''
})

const hasNarration = computed(() => {
  return props.storyboard?.scenes?.some(s => s.narration) || false
})

let playTimer = null
let speechUtterance = null

function onFrameLoad() {
  // iframe加载完成
  if (props.autoPlay) {
    isPlaying.value = true
    startAutoPlay()
  }
}

function togglePlay() {
  isPlaying.value = !isPlaying.value
  if (isPlaying.value) {
    startAutoPlay()
  } else {
    stopAutoPlay()
  }
  emit('play-state-change', isPlaying.value)
}

function startAutoPlay() {
  stopAutoPlay()
  if (!props.storyboard?.scenes?.[currentSceneIndex.value]) return

  const duration = props.storyboard.scenes[currentSceneIndex.value].duration || 10
  playTimer = setTimeout(() => {
    if (currentSceneIndex.value < totalScenes.value - 1) {
      nextScene()
    } else {
      isPlaying.value = false
      emit('play-state-change', false)
    }
  }, duration * 1000)
}

function stopAutoPlay() {
  if (playTimer) {
    clearTimeout(playTimer)
    playTimer = null
  }
}

function nextScene() {
  if (currentSceneIndex.value < totalScenes.value - 1) {
    currentSceneIndex.value++
    progressValue.value = ((currentSceneIndex.value + 1) / totalScenes.value) * 100
    emit('scene-change', currentSceneIndex.value)
    if (isPlaying.value) startAutoPlay()
  }
}

function prevScene() {
  if (currentSceneIndex.value > 0) {
    currentSceneIndex.value--
    progressValue.value = ((currentSceneIndex.value + 1) / totalScenes.value) * 100
    emit('scene-change', currentSceneIndex.value)
    if (isPlaying.value) startAutoPlay()
  }
}

function goToScene(index) {
  currentSceneIndex.value = index
  progressValue.value = ((index + 1) / totalScenes.value) * 100
  emit('scene-change', index)
  if (isSpeaking.value) stopSpeech()
  if (isPlaying.value) startAutoPlay()
}

function onProgressChange(val) {
  const index = Math.round((val / 100) * (totalScenes.value - 1))
  if (index !== currentSceneIndex.value) {
    goToScene(index)
  }
}

// 语音合成
function toggleSpeech() {
  if (isSpeaking.value) {
    stopSpeech()
  } else {
    startSpeech()
  }
}

function startSpeech() {
  if (!window.speechSynthesis) return

  stopSpeech()
  const text = currentSceneNarration.value
  if (!text) return

  speechUtterance = new SpeechSynthesisUtterance(text)
  speechUtterance.lang = 'zh-CN'
  speechUtterance.rate = 0.9
  speechUtterance.onend = () => {
    isSpeaking.value = false
  }
  speechUtterance.onerror = () => {
    isSpeaking.value = false
  }

  window.speechSynthesis.speak(speechUtterance)
  isSpeaking.value = true
}

function stopSpeech() {
  if (window.speechSynthesis) {
    window.speechSynthesis.cancel()
  }
  isSpeaking.value = false
  speechUtterance = null
}

watch(() => props.storyboard, (newVal) => {
  if (newVal) {
    currentSceneIndex.value = 0
    progressValue.value = newVal.scenes?.length ? (1 / newVal.scenes.length) * 100 : 0
  }
})

onBeforeUnmount(() => {
  stopAutoPlay()
  stopSpeech()
})
</script>

<style scoped>
.video-player {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.video-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid #f0f0f0;
}

.video-header h3 {
  margin: 0;
  font-size: 16px;
  color: #1e293b;
}

.canvas-wrapper {
  position: relative;
  width: 100%;
  min-height: 400px;
  background: #f8fafc;
}

.animation-iframe {
  width: 100%;
  height: 500px;
  border: none;
}

.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 400px;
}

.scene-info {
  padding: 12px 16px;
  border-top: 1px solid #f0f0f0;
  background: #fafbfc;
}

.scene-title {
  font-size: 15px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 4px;
}

.scene-narration {
  font-size: 13px;
  color: #64748b;
  line-height: 1.5;
}

.controls {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 16px;
  border-top: 1px solid #f0f0f0;
  flex-wrap: wrap;
}

.progress-section {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 200px;
}

.progress-slider {
  flex: 1;
}

.scene-counter {
  font-size: 12px;
  color: #94a3b8;
  white-space: nowrap;
}

.scene-list {
  display: flex;
  gap: 8px;
  padding: 12px 16px;
  border-top: 1px solid #f0f0f0;
  overflow-x: auto;
}

.scene-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid #e2e8f0;
  min-width: 140px;
  flex-shrink: 0;
}

.scene-item:hover {
  border-color: #4f46e5;
  background: #f0f0ff;
}

.scene-item.active {
  border-color: #4f46e5;
  background: #eef2ff;
}

.scene-item-index {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  color: #64748b;
}

.scene-item.active .scene-item-index {
  background: #4f46e5;
  color: #fff;
}

.scene-item-title {
  font-size: 13px;
  color: #1e293b;
  font-weight: 500;
}

.scene-item-duration {
  font-size: 11px;
  color: #94a3b8;
}
</style>
