<template>
  <div class="settings-page">
    <PageSkeleton v-if="pageLoading" :rows="3" />
    <template v-else>
    <div class="settings-container">
      <div class="settings-header">
        <h2>系统设置</h2>
        <p>查看系统状态和配置模型参数</p>
      </div>

      <el-card class="settings-card">
        <template #header>
          <div class="card-header">
            <el-icon><Brush /></el-icon>
            <span>外观设置</span>
          </div>
        </template>

        <div class="appearance-section">
          <div class="section-title">外观与界面</div>
          <div class="theme-mode-row">
            <div class="mode-toggle" :class="{ 'is-dark': appStore.isDarkMode }" @click="handleSelectMode(!appStore.isDarkMode)">
              <el-icon :size="18" class="mode-toggle-icon" :color="appStore.isDarkMode ? '#722ed1' : '#faad14'">
                <Sunny v-if="!appStore.isDarkMode" />
                <Moon v-else />
              </el-icon>
              <span class="mode-toggle-label">{{ appStore.isDarkMode ? '暗黑模式' : '白天模式' }}</span>
              <el-switch :model-value="appStore.isDarkMode" @update:model-value="handleSelectMode" class="mode-toggle-switch" />
            </div>
          </div>

          <div class="setting-row">
            <div class="setting-label">
              <span>侧边栏折叠</span>
              <span class="setting-desc">折叠左侧导航栏以获得更大的内容区域</span>
            </div>
            <el-switch v-model="sidebarCollapsedModel" />
          </div>

          <div class="section-title">学习偏好</div>
          <div class="setting-row">
            <div class="setting-label">
              <span>默认学习节奏</span>
              <span class="setting-desc">控制资源生成的难度和密度</span>
            </div>
            <el-select v-model="learningPace" style="width: 120px">
              <el-option label="慢" value="slow" />
              <el-option label="中" value="medium" />
              <el-option label="快" value="fast" />
            </el-select>
          </div>
          <div class="setting-row">
            <div class="setting-label">
              <span>资源自动播放</span>
              <span class="setting-desc">打开资源时自动播放教学动画</span>
            </div>
            <el-switch v-model="autoPlayResource" />
          </div>
          <div class="setting-row">
            <div class="setting-label">
              <span>答题后自动解析</span>
              <span class="setting-desc">提交答案后自动展示题目解析</span>
            </div>
            <el-switch v-model="autoShowAnalysis" />
          </div>
        </div>
      </el-card>

      <el-card class="settings-card">
        <template #header>
          <div class="card-header">
            <el-icon><Monitor /></el-icon>
            <span>系统状态</span>
          </div>
        </template>
        
        <div class="status-grid">
          <div class="status-item">
            <div class="status-label">MySQL数据库</div>
            <div class="status-value">
              <el-tag :type="systemStatus.mysql?.connected ? 'success' : 'danger'">
                {{ systemStatus.mysql?.connected ? '已连接' : '未连接' }}
              </el-tag>
              <span class="status-detail">{{ systemStatus.mysql?.host }}:{{ systemStatus.mysql?.port }}</span>
            </div>
          </div>
          
          <div class="status-item">
            <div class="status-label">Redis缓存</div>
            <div class="status-value">
              <el-tag :type="systemStatus.redis?.available ? 'success' : 'warning'">
                {{ systemStatus.redis?.available ? '可用' : '使用本地缓存' }}
              </el-tag>
              <span class="status-detail">{{ systemStatus.redis?.host }}:{{ systemStatus.redis?.port }}</span>
            </div>
          </div>
          
          <div class="status-item">
            <div class="status-label">FAISS向量库</div>
            <div class="status-value">
              <el-tag type="success">{{ systemStatus.faiss?.total_chunks || 0 }} 个文本块</el-tag>
            </div>
          </div>
        </div>
      </el-card>
      
      <el-card class="settings-card">
        <template #header>
          <div class="card-header">
            <el-icon><Cpu /></el-icon>
            <span>模型配置</span>
          </div>
        </template>
        
        <div class="model-config">
          <div class="config-item">
            <div class="config-label">当前模型</div>
            <div class="config-value">
              <el-select v-model="currentModel" @change="handleSwitchModel" style="width: 200px">
                <el-option label="Ollama (本地)" value="ollama" :disabled="!systemStatus.model?.ollama_available" />
                <el-option label="千问 API" value="qwen" :disabled="!systemStatus.model?.qwen_available" />
                <el-option label="豆包 API" value="doubao" :disabled="!systemStatus.model?.doubao_available" />
                <el-option label="DeepSeek API" value="deepseek" :disabled="!systemStatus.model?.deepseek_available" />
                <el-option label="星火 API (讯飞)" value="spark" :disabled="!systemStatus.model?.spark_available" />
              </el-select>
            </div>
          </div>

          <div class="model-status-row">
            <div class="model-status-item" v-for="m in modelStatusList" :key="m.key">
              <el-tag :type="m.available ? 'success' : 'info'" size="small">{{ m.label }}</el-tag>
              <span class="status-text">{{ m.available ? '可用' : '未配置' }}</span>
            </div>
          </div>
        </div>

        <el-divider content-position="left" class="config-divider">详细参数配置</el-divider>

        <el-tabs v-model="activeModelTab" type="border-card">
          <el-tab-pane label="Ollama" name="ollama">
            <div class="model-form">
              <el-form label-width="100px" size="default">
                <el-form-item label="Base URL">
                  <el-input v-model="modelConfigs.ollama_base_url" placeholder="http://localhost:11434" />
                </el-form-item>
                <el-form-item label="模型名称">
                  <el-input v-model="modelConfigs.ollama_model_name" placeholder="qwen3:4b" />
                </el-form-item>
                <el-form-item>
                  <el-button @click="handleTestConnection('ollama')" :loading="testingModel === 'ollama'">测试连接</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>

          <el-tab-pane label="千问" name="qwen">
            <div class="model-form">
              <el-form label-width="100px" size="default">
                <el-form-item label="API Key">
                  <el-input v-model="modelConfigs.qwen_api_key" type="password" show-password placeholder="输入千问API Key" />
                </el-form-item>
                <el-form-item label="Base URL">
                  <el-input v-model="modelConfigs.qwen_base_url" placeholder="https://dashscope.aliyuncs.com/compatible-mode/v1" />
                </el-form-item>
                <el-form-item label="模型名称">
                  <el-input v-model="modelConfigs.qwen_model_name" placeholder="qwen-turbo" />
                </el-form-item>
                <el-form-item>
                  <el-button @click="handleTestConnection('qwen')" :loading="testingModel === 'qwen'">测试连接</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>

          <el-tab-pane label="豆包" name="doubao">
            <div class="model-form">
              <el-form label-width="100px" size="default">
                <el-form-item label="API Key">
                  <el-input v-model="modelConfigs.doubao_api_key" type="password" show-password placeholder="输入豆包API Key" />
                </el-form-item>
                <el-form-item label="Base URL">
                  <el-input v-model="modelConfigs.doubao_base_url" placeholder="https://ark.cn-beijing.volces.com/api/v3" />
                </el-form-item>
                <el-form-item label="模型名称">
                  <el-input v-model="modelConfigs.doubao_model_name" placeholder="doubao-pro-4k" />
                </el-form-item>
                <el-form-item>
                  <el-button @click="handleTestConnection('doubao')" :loading="testingModel === 'doubao'">测试连接</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>

          <el-tab-pane label="DeepSeek" name="deepseek">
            <div class="model-form">
              <el-form label-width="100px" size="default">
                <el-form-item label="API Key">
                  <el-input v-model="modelConfigs.deepseek_api_key" type="password" show-password placeholder="输入DeepSeek API Key" />
                </el-form-item>
                <el-form-item label="Base URL">
                  <el-input v-model="modelConfigs.deepseek_base_url" placeholder="https://api.deepseek.com" />
                </el-form-item>
                <el-form-item label="模型名称">
                  <el-input v-model="modelConfigs.deepseek_model_name" placeholder="deepseek-chat" />
                </el-form-item>
                <el-form-item>
                  <el-button @click="handleTestConnection('deepseek')" :loading="testingModel === 'deepseek'">测试连接</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>

          <el-tab-pane label="星火(讯飞)" name="spark">
            <div class="model-form">
              <el-form label-width="100px" size="default">
                <el-form-item label="API Key">
                  <el-input v-model="modelConfigs.spark_api_key" type="password" show-password placeholder="输入讯飞APIKey" />
                </el-form-item>
                <el-form-item label="API Secret">
                  <el-input v-model="modelConfigs.spark_api_secret" type="password" show-password placeholder="输入讯飞APISecret" />
                </el-form-item>
                <el-form-item label="App ID">
                  <el-input v-model="modelConfigs.spark_app_id" placeholder="输入讯飞AppID" />
                </el-form-item>
                <el-form-item label="Base URL">
                  <el-input v-model="modelConfigs.spark_base_url" placeholder="https://spark-api-open.xf-yun.com/v1" />
                </el-form-item>
                <el-form-item label="模型名称">
                  <el-input v-model="modelConfigs.spark_model_name" placeholder="generalv3.5" />
                </el-form-item>
                <el-form-item>
                  <el-button @click="handleTestConnection('spark')" :loading="testingModel === 'spark'">测试连接</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
        </el-tabs>

        <div class="save-bar">
          <el-button @click="resetConfig">重置为默认值</el-button>
          <el-button type="primary" @click="handleSaveConfig" :loading="saving">保存配置</el-button>
        </div>
      </el-card>
    </div>
    
    <el-dialog v-model="showCommandDialog" title="Ollama启动命令" width="500px">
      <div class="command-dialog">
        <p>请在终端执行以下命令启动Ollama服务：</p>
        <el-input
          :model-value="ollamaCommand"
          readonly
          type="textarea"
          :rows="3"
        />
        <el-button type="primary" @click="copyCommand" style="margin-top: 12px">
          复制命令
        </el-button>
      </div>
    </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive, watch } from 'vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { getSystemStatus, switchModel, saveModelConfig, testModelConnection, getModelConfig } from '@/api/settings'
import { useAppStore } from '@/stores/app'
import { useErrorHandler } from '@/composables/useErrorHandler'

const { handleError } = useErrorHandler()

const appStore = useAppStore()

const pageLoading = ref(true)
const systemStatus = ref({
  mysql: {},
  redis: {},
  chroma: {},
  model: {}
})

const currentModel = ref('qwen')
const showCommandDialog = ref(false)
const activeModelTab = ref('ollama')
const testingModel = ref('')
const saving = ref(false)

const learningPace = ref(localStorage.getItem('learningPace') || 'medium')
const autoPlayResource = ref(localStorage.getItem('autoPlayResource') === 'true')
const autoShowAnalysis = ref(localStorage.getItem('autoShowAnalysis') !== 'false')

const sidebarCollapsedModel = computed({
  get: () => appStore.sidebarCollapsed,
  set: (val) => {
    if (val !== appStore.sidebarCollapsed) {
      appStore.toggleSidebar()
    }
  }
})

const handleSelectMode = (dark) => {
  appStore.setDarkMode(dark)
  ElMessage.success(dark ? '已切换到暗黑模式' : '已切换到白天模式')
}

watch(learningPace, (val) => {
  localStorage.setItem('learningPace', val)
})

watch(autoPlayResource, (val) => {
  localStorage.setItem('autoPlayResource', val)
})

watch(autoShowAnalysis, (val) => {
  localStorage.setItem('autoShowAnalysis', val)
})

const modelConfigs = reactive({
  ollama_base_url: 'http://localhost:11434',
  ollama_model_name: 'qwen3:4b',
  qwen_api_key: '',
  qwen_base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
  qwen_model_name: 'qwen-turbo',
  doubao_api_key: '',
  doubao_base_url: 'https://ark.cn-beijing.volces.com/api/v3',
  doubao_model_name: 'doubao-pro-4k',
  deepseek_api_key: '',
  deepseek_base_url: 'https://api.deepseek.com/v1',
  deepseek_model_name: 'deepseek-chat',
  spark_api_key: '',
  spark_api_secret: '',
  spark_app_id: '',
  spark_base_url: 'https://spark-api-open.xf-yun.com/v1',
  spark_model_name: 'generalv3.5'
})

const modelStatusList = computed(() => [
  { key: 'ollama', label: 'Ollama', available: systemStatus.value.model?.ollama_available },
  { key: 'qwen', label: '千问', available: systemStatus.value.model?.qwen_available },
  { key: 'doubao', label: '豆包', available: systemStatus.value.model?.doubao_available },
  { key: 'deepseek', label: 'DeepSeek', available: systemStatus.value.model?.deepseek_available },
  { key: 'spark', label: '星火(讯飞)', available: systemStatus.value.model?.spark_available },
])

const ollamaCommand = computed(() => {
  return systemStatus.value.model?.ollama_start_command || 'ollama serve && ollama run qwen3:4b'
})

const loadSystemStatus = async () => {
  try {
    const res = await getSystemStatus()
    systemStatus.value = res.data
    currentModel.value = res.data.model?.current_model || 'qwen'
  } catch (e) {
    handleError(e, { silent: true })
  }
}

const loadModelConfig = async () => {
  try {
    const res = await getModelConfig()
    const configs = res.data?.configs || {}
    for (const [key, value] of Object.entries(configs)) {
      if (key in modelConfigs) {
        if (key.includes('api_key') && value && value.includes('****')) {
          continue
        }
        modelConfigs[key] = value
      }
    }
  } catch (e) {
    handleError(e, { silent: true })
  }
}

const handleSwitchModel = async (model) => {
  try {
    await switchModel(model)
    ElMessage.success(`已切换到 ${model} 模型`)
  } catch (e) {
    handleError(e, { title: '切换模型' })
  }
}

const handleTestConnection = async (model) => {
  testingModel.value = model
  try {
    const res = await testModelConnection(model)
    if (res.data?.available) {
      ElMessage.success(`${model} 连接测试成功`)
    } else {
      ElMessage.warning(`${model} 连接测试失败，请检查配置`)
    }
  } catch (e) {
    handleError(e, { title: '连接测试' })
  } finally {
    testingModel.value = ''
  }
}

const handleSaveConfig = async () => {
  saving.value = true
  try {
    const configs = {}
    for (const [key, value] of Object.entries(modelConfigs)) {
      if (value && !value.includes('****')) {
        configs[key] = value
      }
    }
    await saveModelConfig(configs)
    ElMessage.success('配置保存成功')
    await loadSystemStatus()
    const appStore = useAppStore()
    await appStore.fetchModelStatus()
  } catch (e) {
    handleError(e, { title: '保存配置' })
  } finally {
    saving.value = false
  }
}

const resetConfig = () => {
  ElMessageBox.confirm('确定要重置所有配置为默认值吗？此操作不可撤销。', '确认重置', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    modelConfigs.qwen_api_key = ''
    modelConfigs.qwen_base_url = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
    modelConfigs.qwen_model_name = 'qwen-turbo'
    modelConfigs.doubao_api_key = ''
    modelConfigs.doubao_base_url = 'https://ark.cn-beijing.volces.com/api/v3'
    modelConfigs.doubao_model_name = 'doubao-pro-4k'
    modelConfigs.deepseek_api_key = ''
    modelConfigs.deepseek_base_url = 'https://api.deepseek.com/v1'
    modelConfigs.deepseek_model_name = 'deepseek-chat'
    modelConfigs.spark_api_key = ''
    modelConfigs.spark_api_secret = ''
    modelConfigs.spark_app_id = ''
    modelConfigs.spark_base_url = 'https://spark-api-open.xf-yun.com/v1'
    modelConfigs.spark_model_name = 'generalv3.5'
    modelConfigs.ollama_base_url = 'http://localhost:11434'
    modelConfigs.ollama_model_name = 'qwen3:4b'
    ElMessage.success('已重置为默认值，请点击保存生效')
  }).catch(() => { /* 用户点击取消，无需处理 */ })
}

const showOllamaCommand = () => {
  showCommandDialog.value = true
}

const copyCommand = async () => {
  try {
    await navigator.clipboard.writeText(ollamaCommand.value)
    ElMessage.success('已复制到剪贴板')
  } catch (e) {
    handleError(e, { title: '复制命令' })
  }
}

onMounted(async () => {
  pageLoading.value = true
  try {
    await Promise.all([loadSystemStatus(), loadModelConfig()])
  } catch (e) {
    console.error('加载设置数据失败', e)
  } finally {
    pageLoading.value = false
  }
})
</script>

<style lang="scss" scoped>
.settings-page {
  height: 100%;
  overflow-y: auto;
  padding: 24px;
  background: $bg-primary;
}

.settings-container {
  max-width: 900px;
  margin: 0 auto;
}

.settings-header {
  margin-bottom: 24px;
  
  h2 {
    font-size: 24px;
    font-weight: 600;
    color: $text-primary;
    margin-bottom: 8px;
  }
  
  p {
    color: $text-secondary;
  }
}

.settings-card {
  margin-bottom: 20px;
  
  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 500;
  }
}

.appearance-section {
  .section-title {
    font-size: 14px;
    font-weight: 600;
    color: $text-primary;
    margin: 16px 0 12px;
    padding-bottom: 6px;
    border-bottom: 1px solid $border-color;

    &:first-child {
      margin-top: 0;
    }
  }

  .theme-mode-row {
    margin-bottom: 8px;

    .mode-toggle {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px 16px;
      border: 1px solid $border-color;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      background: $bg-primary;
      width: 220px;

      &:hover {
        border-color: $primary-color;
        background: rgba(64, 158, 255, 0.04);
      }

      &.is-dark {
        background: rgba(114, 46, 209, 0.06);
        border-color: rgba(114, 46, 209, 0.4);
      }

      .mode-toggle-label {
        flex: 1;
        font-size: 14px;
        font-weight: 600;
        color: $text-primary;
      }

      .mode-toggle-switch {
        pointer-events: none;
      }
    }
  }

  .setting-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0;
    border-bottom: 1px solid $border-color;

    &:last-child {
      border-bottom: none;
    }

    .setting-label {
      display: flex;
      flex-direction: column;
      gap: 2px;

      span:first-child {
        font-weight: 500;
        color: $text-primary;
      }

      .setting-desc {
        font-size: 12px;
        color: $text-secondary;
      }
    }
  }
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  
  .status-item {
    background: $bg-primary;
    border-radius: 8px;
    padding: 16px;
    
    .status-label {
      font-size: 13px;
      color: $text-secondary;
      margin-bottom: 8px;
    }
    
    .status-value {
      display: flex;
      flex-direction: column;
      gap: 4px;
      
      .status-detail {
        font-size: 12px;
        color: $text-secondary;
      }
    }
  }
}

.model-config {
  .config-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 0;
    border-bottom: 1px solid $border-color;
    
    &:last-child {
      border-bottom: none;
    }
    
    .config-label {
      font-weight: 500;
    }
    
    .config-value {
      display: flex;
      align-items: center;
      gap: 12px;
    }
  }

  .model-status-row {
    display: flex;
    gap: 16px;
    padding: 12px 0;
    flex-wrap: wrap;

    .model-status-item {
      display: flex;
      align-items: center;
      gap: 6px;

      .status-text {
        font-size: 12px;
        color: $text-secondary;
      }
    }
  }
}

.model-form {
  padding: 16px 0;
  min-height: 320px;

  :deep(.el-form-item:last-child) {
    margin-top: 20px;
  }
}

.config-divider {
  margin: 24px 0 8px;

  :deep(.el-divider__text) {
    font-size: 13px;
    font-weight: 600;
    color: $text-secondary;
  }
}

.save-bar {
  padding: 16px 0;
  display: flex;
  justify-content: flex-end;
}

.command-dialog {
  p {
    margin-bottom: 12px;
    color: $text-secondary;
  }
}

@media (max-width: 768px) {
  .settings-page {
    padding: 12px;
  }

  .settings-container {
    max-width: 100%;
  }

  .appearance-section {
    .setting-row {
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;
    }
  }

  .status-grid {
    grid-template-columns: 1fr !important;
  }

  .model-config {
    .config-item {
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;

      .config-value {
        width: 100%;

        .el-select {
          width: 100% !important;
        }
      }
    }

    .model-status-row {
      gap: 8px;

      .model-status-item {
        flex: 0 0 calc(50% - 4px);
      }
    }
  }

  .model-form {
    :deep(.el-form) {
      .el-form-item {
        .el-form-item__label {
          width: auto !important;
          text-align: left;
        }

        .el-form-item__content {
          margin-left: 0 !important;
        }
      }
    }
  }

  .save-bar {
    flex-direction: column;
    gap: 8px;

    .el-button {
      width: 100%;
    }
  }
}
</style>
