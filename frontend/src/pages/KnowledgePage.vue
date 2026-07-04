<template>
  <div class="knowledge-page">
    <PageSkeleton v-if="pageLoading" :rows="3" />
    <template v-else>
    <div class="page-header">
      <h2>知识库管理</h2>
      <p>管理和维护本地知识库文件</p>
    </div>
    
    <div class="content-wrapper">
      <div class="top-section">
        <div class="stats-section">
          <div class="stat-item">
            <div class="stat-value">{{ stats.total_chunks }}</div>
            <div class="stat-label">向量文本块</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ rawFiles.length }}</div>
            <div class="stat-label">知识文件</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ stats.status === 'ready' ? '就绪' : '空' }}</div>
            <div class="stat-label">向量库状态</div>
          </div>
        </div>
        
        <div class="actions-section">
          <div class="reload-section">
            <el-button type="primary" @click="handleReload" :loading="reloading">
              <el-icon><Refresh /></el-icon>
              重新加载知识库
            </el-button>
            <span class="pending-tip" v-if="pendingCount > 0">
              待向量化文件: {{ pendingCount }} 个
            </span>
          </div>
          <el-upload
            :show-file-list="false"
            :before-upload="handleUpload"
            accept=".txt,.pdf,.docx,.pptx,.md,.doc,.ppt,.xlsx,.csv,.html,.htm,.epub,.rtf,.odt,.png,.jpg,.jpeg,.bmp,.json,.xml,.yaml,.yml,.log,.java,.py,.js,.ts,.go,.rs,.c,.cpp,.h,.sql"
          >
            <el-button type="success">
              <el-icon><Upload /></el-icon>
              上传文件
            </el-button>
          </el-upload>
        </div>
      </div>
      
      <div class="main-content">
        <div class="file-section">
          <div class="section-header">
            <span>知识文件列表</span>
            <el-input
              v-model="searchKeyword"
              placeholder="搜索文件名"
              style="width: 200px"
              clearable
              size="small"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </div>
          
          <el-table :data="paginatedFiles" stripe style="width: 100%" size="small">
            <el-table-column prop="name" label="文件名" min-width="200">
              <template #default="{ row }">
                <div class="file-name-cell clickable" @click="handleViewFile(row.name)">
                  <el-icon><Document /></el-icon>
                  <span>{{ row.name }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="size" label="大小" width="100">
              <template #default="{ row }">
                {{ formatSize(row.size) }}
              </template>
            </el-table-column>
            <el-table-column prop="modified" label="修改时间" width="150">
              <template #default="{ row }">
                {{ formatTime(row.modified) }}
              </template>
            </el-table-column>
            <el-table-column label="向量化状态" width="120" align="center">
              <template #default="{ row }">
                <el-tag v-if="Number(row.is_vectorized) === 1" type="success" size="small">已向量化</el-tag>
                <el-tag v-else-if="Number(row.is_vectorized) === 0" type="info" size="small">未向量化</el-tag>
                <el-tag v-else type="warning" size="small">未知</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="70">
              <template #default="{ row }">
                <el-button 
                  type="danger" 
                  size="small" 
                  text
                  @click="handleDelete(row.name)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <div class="pagination-wrapper">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[10, 18, 20]"
              :total="filteredFiles.length"
              layout="total, sizes, prev, pager, next"
              small
            />
          </div>
        </div>
        
        <div class="search-section">
          <div class="section-header">
            <span>知识检索测试</span>
          </div>
          
          <div class="search-input-wrapper">
            <el-input
              v-model="searchQuery"
              placeholder="输入查询内容测试RAG检索"
              @keyup.enter="handleSearch"
              size="small"
            >
              <template #append>
                <el-button @click="handleSearch" :loading="searching" size="small">
                  <el-icon><Search /></el-icon>
                  检索
                </el-button>
              </template>
            </el-input>
          </div>
          
          <div class="search-results">
            <div v-if="searchResults.length === 0" class="empty-tip">
              <p>暂无检索结果</p>
            </div>
            <div 
              v-for="(item, index) in searchResults" 
              :key="index"
              class="result-item clickable"
              @click="handleViewSearchResult(item)"
            >
              <div class="result-header">
                <el-tag size="small" type="primary">{{ item.file_name || item.source }}</el-tag>
                <span class="result-score">相关度: {{ formatRelevance(item.score) }}</span>
              </div>
              <div class="result-content"><MarkdownRenderer :content="item.content.length > 200 ? item.content.slice(0, 200) + '...' : item.content" /></div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <el-dialog 
      v-model="fileDialogVisible" 
      :title="currentFileName"
      width="700px"
      destroy-on-close
    >
      <div class="file-content-viewer">
        <el-scrollbar max-height="500px">
          <MarkdownRenderer v-if="isMarkdownFile" :content="fileContent" />
          <pre v-else>{{ fileContent }}</pre>
        </el-scrollbar>
      </div>
    </el-dialog>
    
    <el-dialog 
      v-model="searchResultDialogVisible" 
      :title="currentSearchResultSource"
      width="700px"
      destroy-on-close
    >
      <div class="file-content-viewer">
        <el-scrollbar max-height="500px">
          <MarkdownRenderer :content="searchResultContent" />
        </el-scrollbar>
      </div>
    </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { getKnowledgeStats, getRawFiles, reloadKnowledge, searchKnowledge, uploadKnowledge, deleteKnowledgeFile, getKnowledgeFileContent, getPendingFilesCount } from '@/api/knowledge'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import { formatSize, formatRelevance } from '@/utils/format'
import { useErrorHandler } from '@/composables/useErrorHandler'

const { handleError } = useErrorHandler()

const pageLoading = ref(true)
const stats = ref({ total_chunks: 0, status: 'empty' })
const rawFiles = ref([])
const searchKeyword = ref('')
const searchQuery = ref('')
const searchResults = ref([])
const searching = ref(false)
const fileDialogVisible = ref(false)
const currentFileName = ref('')
const fileContent = ref('')
const reloading = ref(false)
const currentPage = ref(1)
const pageSize = ref(18)
const searchResultDialogVisible = ref(false)
const currentSearchResultSource = ref('')
const searchResultContent = ref('')
const pendingCount = ref(0)

const isMarkdownFile = computed(() => {
  const ext = currentFileName.value.split('.').pop().toLowerCase()
  return ['md', 'markdown'].includes(ext)
})

const filteredFiles = computed(() => {
  if (!searchKeyword.value) return rawFiles.value
  return rawFiles.value.filter(f => 
    f.name.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
})

const paginatedFiles = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredFiles.value.slice(start, end)
})

const formatTime = (timestamp) => {
  return new Date(timestamp * 1000).toLocaleString('zh-CN')
}


const loadData = async () => {
  try {
    const [statsRes, filesRes, pendingRes] = await Promise.all([
      getKnowledgeStats(),
      getRawFiles(),
      getPendingFilesCount()
    ])
    stats.value = statsRes.data
    rawFiles.value = filesRes.data.files || []
    pendingCount.value = pendingRes.data.pending_count || 0
  } catch (e) {
    handleError(e, { title: '加载数据' })
  }
}

const handleReload = async () => {
  reloading.value = true
  try {
    const res = await reloadKnowledge()
    if (res.data.new_files === 0) {
      ElMessage.info('知识库已是最新，无需重新加载')
    } else {
      ElMessage.success(`知识库加载完成，处理 ${res.data.new_files} 个新文件，跳过 ${res.data.skipped_files} 个已处理文件`)
    }
    loadData()
  } catch (e) {
    handleError(e, { title: '知识库加载' })
  } finally {
    reloading.value = false
  }
}

const handleUpload = async (file) => {
  const allowedExts = ['.txt', '.pdf', '.docx', '.pptx', '.md', '.doc', '.ppt', '.xlsx', '.csv', '.html', '.htm', '.epub', '.rtf', '.odt', '.png', '.jpg', '.jpeg', '.bmp', '.json', '.xml', '.yaml', '.yml', '.log', '.java', '.py', '.js', '.ts', '.go', '.rs', '.c', '.cpp', '.h', '.sql']
  const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase()
  if (!allowedExts.includes(ext)) {
    ElMessage.error(`仅支持以下格式: ${allowedExts.join(', ')}`)
    return false
  }
  try {
    const loadingMsg = ElMessage({
      message: '正在上传并解析文件...',
      type: 'info',
      duration: 0
    })
    const result = await uploadKnowledge(file)
    loadingMsg.close()
    if (result.warning) {
      ElMessage.warning(`文件已上传，但${result.warning}`)
    } else {
      ElMessage.success('文件上传成功，正在自动向量化处理...')
    }
    try {
      const reloadRes = await reloadKnowledge()
      if (reloadRes.data.new_files > 0) {
        ElMessage.success(`向量化完成，处理 ${reloadRes.data.new_files} 个新文件，跳过 ${reloadRes.data.skipped_files} 个已处理文件`)
      }
    } catch (e) {
      handleError(e, { title: '自动向量化' })
      ElMessage.warning('自动向量化失败，请手动点击"重新加载知识库"')
    }
    loadData()
  } catch (e) {
    handleError(e, { title: '文件上传' })
  }
  return false
}

const handleDelete = async (filename) => {
  try {
    await ElMessageBox.confirm(`确定要删除文件 "${filename}" 吗？`, '删除确认', {
      type: 'warning'
    })
    await deleteKnowledgeFile(filename)
    ElMessage.success('文件已删除')
    loadData()
  } catch (e) {
    if (e !== 'cancel') {
      handleError(e, { silent: true })
    }
  }
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) return
  
  searching.value = true
  try {
    const res = await searchKnowledge(searchQuery.value)
    searchResults.value = res.data.results || []
  } catch (e) {
    handleError(e, { silent: true })
  } finally {
    searching.value = false
  }
}

const handleViewFile = async (filename) => {
  try {
    currentFileName.value = filename
    fileContent.value = '加载中...'
    fileDialogVisible.value = true
    
    const res = await getKnowledgeFileContent(filename)
    fileContent.value = res.data.content || '文件内容为空'
  } catch (e) {
    handleError(e, { silent: true })
    fileContent.value = '加载失败: ' + e.message
  }
}

const handleViewSearchResult = async (item) => {
  currentSearchResultSource.value = item.source
  searchResultContent.value = item.content
  searchResultDialogVisible.value = true
}

onMounted(async () => {
  pageLoading.value = true
  try {
    await loadData()
  } catch (e) {
    console.error('加载知识库数据失败', e)
  } finally {
    pageLoading.value = false
  }
})
</script>

<style lang="scss" scoped>
.knowledge-page {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 20px;
  overflow: hidden;
}

.page-header {
  margin-bottom: 16px;
  flex-shrink: 0;
  
  h2 {
    font-size: 22px;
    font-weight: 600;
    color: $text-primary;
    margin-bottom: 4px;
  }
  
  p {
    color: $text-secondary;
    font-size: 14px;
  }
}

.content-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-shrink: 0;
}

.stats-section {
  display: flex;
  gap: 80px;
  
  .stat-item {
    text-align: center;
    min-width: 120px;
    
    .stat-value {
      font-size: 28px;
      font-weight: 600;
      color: $primary-color;
    }
    
    .stat-label {
      font-size: 13px;
      color: $text-secondary;
      margin-top: 6px;
    }
  }
}

.actions-section {
  display: flex;
  gap: 16px;
  align-items: center;
}

.reload-section {
  display: flex;
  align-items: center;
  gap: 12px;
  
  .pending-tip {
    font-size: 13px;
    color: $warning-color;
    background: $warning-lighter-bg;
    padding: 4px 10px;
    border-radius: 4px;
    border: 1px solid $warning-lighter-border;
  }
}

.main-content {
  flex: 1;
  display: flex;
  gap: 16px;
  overflow: hidden;
}

.file-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 8px;
  border: 1px solid $border-color;
  overflow: hidden;
}

.section-header {
  padding: 12px 16px;
  border-bottom: 1px solid $border-color;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
  font-size: 14px;
  flex-shrink: 0;
}

.file-section :deep(.el-table) {
  flex: 1;
  
  .el-table__header th {
    text-align: left;
  }
  
  .el-table__body td {
    text-align: left;
    vertical-align: middle;
  }
}

.file-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  
  &.clickable {
    cursor: pointer;
    
    &:hover {
      color: $primary-color;
    }
  }
}

.pagination-wrapper {
  padding: 12px 16px;
  border-top: 1px solid $border-color;
  display: flex;
  justify-content: flex-end;
  flex-shrink: 0;
}

.search-section {
  width: 400px;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 8px;
  border: 1px solid $border-color;
  overflow: hidden;
}

.search-input-wrapper {
  padding: 12px 16px;
  border-bottom: 1px solid $border-color;
  flex-shrink: 0;
}

.search-results {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  
  .empty-tip {
    text-align: center;
    color: $text-secondary;
    padding: 40px 0;
    font-size: 13px;
  }
  
  .result-item {
    background: $bg-primary;
    border-radius: 6px;
    padding: 12px;
    margin-bottom: 8px;
    
    &.clickable {
      cursor: pointer;
      
      &:hover {
        background: rgba(24, 144, 255, 0.1);
      }
    }
    
    .result-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 6px;
      
      .result-score {
        font-size: 11px;
        color: $text-secondary;
      }
    }
    
    .result-content {
      font-size: 13px;
      line-height: 1.6;
      color: $text-primary;
      white-space: pre-wrap;
    }
  }
}

.file-content-viewer {
  background: $bg-primary;
  border-radius: 8px;
  padding: 16px;

  pre {
    margin: 0;
    white-space: pre-wrap;
    word-wrap: break-word;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 13px;
    line-height: 1.6;
    color: $text-primary;
  }
}

@media (max-width: 768px) {
  .knowledge-page {
    padding: 12px;
  }

  .top-section {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .stats-section {
    gap: 24px;

    .stat-item {
      min-width: 80px;

      .stat-value {
        font-size: 22px;
      }
    }
  }

  .actions-section {
    flex-wrap: wrap;
    gap: 8px;
    width: 100%;
  }

  .main-content {
    flex-direction: column;
  }

  .search-section {
    width: 100%;
  }

  .section-header {
    flex-wrap: wrap;
    gap: 8px;

    .el-input {
      width: 100% !important;
    }
  }

  .file-section {
    :deep(.el-table) {
      .el-table__body-wrapper {
        overflow-x: auto;
      }
    }
  }

  .pagination-wrapper {
    :deep(.el-pagination) {
      flex-wrap: wrap;
      justify-content: center;
    }
  }
}
</style>
