<!-- AnalysisView.vue -->
<template>
  <div class="analysis-view">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span>分析任务</span>
          <div class="header-buttons">
            <el-button type="danger" size="small" @click="handleClearTasks">清空任务</el-button>
          </div>
        </div>
      </template>

      <!-- 批量操作栏 -->
      <div v-if="hasSelection" class="batch-actions">
        <span class="selection-info">已选择 {{ selectedRows.length }} 项</span>
        <el-button type="danger" @click="handleBatchDelete">
          <el-icon>
            <Delete />
          </el-icon>
          批量删除
        </el-button>
      </div>

      <!-- 任务列表 -->
      <el-table :data="filteredTasks" style="width: 100%" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="任务ID" width="80" />
        <el-table-column label="数据文件" min-width="150">
          <template #default="scope">
            {{ getMediaTitle(scope.row.media_file_id) }}
          </template>
        </el-table-column>
        <el-table-column label="任务类型" width="120">
          <template #default="scope">
            {{ getTaskTypeText(scope.row.task_type) }}
          </template>
        </el-table-column>
        <el-table-column v-if="isAdmin" label="所有者" width="120">
          <template #default="scope">
            <el-tag type="info">
              {{ getUsernameById(scope.row.userId) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" width="180">
          <template #default="scope">
            <el-progress :percentage="scope.row.progress" :status="getProgressStatus(scope.row.status)" />
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button type="primary" size="small" @click="viewTaskDetail(scope.row)">查看结果</el-button>
            <el-button v-if="scope.row.status === 'processing'" type="danger" size="small"
              @click="cancelTask(scope.row)">取消</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper" :total="totalTasks" @size-change="handleSizeChange"
          @current-change="handleCurrentChange" />
      </div>
    </el-card>

    <!-- 结果详情对话框 -->
    <el-dialog v-model="detailVisible" title="分析结果" width="1000px" destroy-on-close>
      <template v-if="selectedTask">
        <!-- 原始媒体文件预览（可选显示） -->
        <div v-if="selectedMedia && !annotatedImageUrl" style="margin-bottom: 16px; width: 100%; min-height: 400px;">
          <el-image v-if="(selectedMedia.file_type || '') === 'image'"
            :src="selectedMedia.file || selectedMedia.url || selectedMedia.file_url" fit="cover"
            style="width: 100%; height: 100%; min-height: 400px;"
            :preview-src-list="[selectedMedia.file || selectedMedia.url || selectedMedia.file_url]" />
          <video v-else-if="(selectedMedia.file_type || '') === 'video'"
            :src="selectedMedia.file || selectedMedia.url || selectedMedia.file_url" controls
            style="width:100%;max-height:360px"></video>
        </div>
        
        <!-- 如果有标注图像，优先显示标注图像 -->
        <div v-if="annotatedImageUrl" style="margin-bottom: 16px; width: 100%; min-height: 500px;">
          <h4 style="margin-bottom: 10px;">算法标注结果</h4>
          <el-image :src="annotatedImageUrl" fit="cover"
            style="width: 100%; height: 100%; min-height: 500px;"
            :preview-src-list="[annotatedImageUrl]" />
        </div>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务ID">
            {{ selectedTask.id }}
          </el-descriptions-item>
          <el-descriptions-item label="数据文件">
            {{ getMediaTitle(selectedTask.media_file_id) }}
          </el-descriptions-item>
          <el-descriptions-item label="任务类型">
            {{ getTaskTypeText(selectedTask.task_type) }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDateTime(selectedTask.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedTask.status)">
              {{ getStatusText(selectedTask.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="完成时间" v-if="selectedTask.completed_at">
            {{ formatDateTime(selectedTask.completed_at) }}
          </el-descriptions-item>
        </el-descriptions>

        <!-- 分析结果展示 -->
        <div v-if="selectedTask.result" class="analysis-result">
          <h3>检测结果</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="检测对象">
              {{ selectedTask.result.detection }}
            </el-descriptions-item>
            <el-descriptions-item label="置信度">
              {{ averageConfidence(selectedTask.result) }}%
            </el-descriptions-item>
            <el-descriptions-item label="类别统计" v-if="getClassCounts(selectedTask.result)">
              <span v-for="(count, cls) in getClassCounts(selectedTask.result)" :key="cls">
                {{ cls }}: {{ count }}&nbsp;
              </span>
            </el-descriptions-item>
          </el-descriptions>

          <!-- 详细信息 -->
          <div v-if="selectedTask.result.details" class="result-details">
            <h4>详细信息</h4>
            <el-descriptions :column="1" border>
              <el-descriptions-item v-for="(value, key) in selectedTask.result.details" :key="key"
                :label="formatDetailKey(key)">
                {{ value }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { useUserStore } from '../store/modules/user'
import { useDataStore } from '../store/modules/data'

// 组件更名为TaskAnalysis
const userStore = useUserStore()
const dataStore = useDataStore()
const route = useRoute()

// 计算属性：当前用户是否为管理员
const isAdmin = computed(() => userStore.userInfo?.role === 'admin')
const currentUserId = computed(() => userStore.userInfo?.id)

// 分页相关
const currentPage = ref(1)
const pageSize = ref(10)
const totalTasks = computed(() => allFilteredTasks.value.length)

// 批量选择相关
const selectedRows = ref([])
const hasSelection = computed(() => selectedRows.value.length > 0)

// 任务详情对话框
const detailVisible = ref(false)
const selectedTask = ref(null)
const selectedMedia = ref(null)

// 获取所有任务
const allFilteredTasks = computed(() => {
  // 获取数据存储中的分析任务，确保是数组
  const allTasks = Array.isArray(dataStore.analysisTasks) ? dataStore.analysisTasks : []

  // 如果是管理员，显示所有任务，否则只显示当前用户的任务
  return isAdmin.value
    ? allTasks
    : allTasks.filter(task => task.userId === currentUserId.value)
})

// 保持当前页有效
watch(totalTasks, (n) => {
  const maxPage = Math.max(1, Math.ceil(n / pageSize.value))
  if (currentPage.value > maxPage) currentPage.value = maxPage
})

// 根据分页过滤任务
const filteredTasks = computed(() => {
  // 获取起始和结束索引
  const startIndex = (currentPage.value - 1) * pageSize.value
  const endIndex = startIndex + pageSize.value
  return allFilteredTasks.value.slice(startIndex, endIndex)
})

// 初始化并加载数据
onMounted(() => {
  // 确保加载分析任务数据
  if (isAdmin.value) {
    dataStore.loadTasksFromApi()
  } else if (currentUserId.value) {
    dataStore.loadTasksFromApi(currentUserId.value)
  } else {
    dataStore.loadTasksFromApi()
  }

  // 等数据返回后，分页自动根据 totalTasks 计算
  // 支持路由入参打开指定媒体的任务详情
  const tryOpenByRoute = () => {
    const mediaId = route.query.mediaId
    const open = route.query.open
    if (!mediaId) return

    // 找到媒体与其任务（优先展示完成的最新任务）
    selectedMedia.value = dataStore.allData?.find(m => String(m.id) === String(mediaId)) || null
    const tasks = (Array.isArray(dataStore.analysisTasks) ? dataStore.analysisTasks : [])
      .filter(t => String(t.media_file_id) === String(mediaId))
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    if (tasks.length > 0) {
      selectedTask.value = tasks[0]
      detailVisible.value = true
    } else if (selectedMedia.value) {
      // 没有任务也打开对话框，让用户看到图片
      selectedTask.value = {
        id: '-',
        media_file_id: selectedMedia.value.id,
        task_type: 'detection',
        status: selectedMedia.value.analysis_status || 'pending',
        created_at: selectedMedia.value.created_at,
        result: selectedMedia.value.analysis_result || null
      }
      detailVisible.value = true
    }
    if (open === 'result') {
      // 保持当前行为即可（对话框展示结果）
    }
  }

  // 初次尝试
  tryOpenByRoute()

  // 任务或数据加载完成后再次尝试（避免数据尚未就绪）
  watch(() => [dataStore.analysisTasks, dataStore.allData], () => tryOpenByRoute(), { deep: true })
})

// 当数据发生变化时更新总数
// 无需手动更新 total，使用计算属性

// 获取媒体文件标题
const getMediaTitle = (mediaId) => {
  if (!mediaId) return '未知文件'

  const media = dataStore.allData?.find(entry => entry.id === mediaId)
  return media ? media.title : '未知文件'
}

// 获取任务类型文本
const getTaskTypeText = (type) => {
  if (!type) return '未知类型'

  const typeMap = {
    'species_detection': '物种检测',
    'behavior_analysis': '行为分析',
    'count': '数量统计',
    'habitat_analysis': '栖息地分析',
    'object_detection': '目标检测',
    'classification': '分类',
    'segmentation': '分割'
  }
  return typeMap[type] || type
}

// 获取用户名
const getUsernameById = (userId) => {
  if (!userId) return '未知用户'

  // 这里应该从用户存储中获取用户信息
  // 简单处理，返回用户ID
  return userId === userStore.userInfo?.id ? '当前用户' : `用户 ${userId}`
}

// 获取状态类型（用于标签颜色）
const getStatusType = (status) => {
  if (!status) return 'info'

  const statusMap = {
    'pending': 'info',
    'processing': 'warning',
    'completed': 'success',
    'failed': 'danger',
    'cancelled': 'info'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  if (!status) return '未知状态'

  const statusMap = {
    'pending': '等待中',
    'processing': '处理中',
    'completed': '已完成',
    'failed': '失败',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

// 获取进度条状态
const getProgressStatus = (status) => {
  if (status === 'completed') return 'success'
  if (status === 'failed') return 'exception'
  if (status === 'cancelled') return 'warning'
  return ''
}

// 格式化日期时间
const formatDateTime = (dateTime) => {
  if (!dateTime) return '未知时间'

  const date = new Date(dateTime)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 格式化详情键名
const formatDetailKey = (key) => {
  if (!key) return ''

  const keyMap = {
    'count': '数量',
    'age': '年龄',
    'gender': '性别',
    'activity': '活动状态',
    'health': '健康状况',
    'location': '位置信息',
    'time': '时间'
  }
  return keyMap[key] || key
}

// 查看任务详情
const viewTaskDetail = (task) => {
  // alert('TaskAnalysis.vue viewTaskDetail 被调用');
  // console.log('TaskAnalysis.vue viewTaskDetail 被调用', task);
  selectedTask.value = task
  selectedMedia.value = dataStore.allData?.find(entry => entry.id === task.media_file_id) || null
  detailVisible.value = true
}

// 取消任务
const cancelTask = (task) => {
  ElMessageBox.confirm('确定要取消该任务吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      // 使用数据存储取消任务
      await dataStore.cancelAnalysisTask(task.id)
      ElMessage({
        type: 'success',
        message: '任务已取消'
      })
      // 重新加载任务列表
      await dataStore.loadTasksFromApi()
    } catch (error) {
      ElMessage({
        type: 'error',
        message: '取消任务失败: ' + (error.message || '未知错误')
      })
    }
  }).catch(() => {
    // 用户取消操作
  })
}

// 处理分页大小变化
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

// 处理当前页变化
const handleCurrentChange = (page) => {
  currentPage.value = page
}

// 计算平均置信度
const averageConfidence = (result) => {
  if (!result || !result.detection || !Array.isArray(result.detection.boxes) || result.detection.boxes.length === 0) {
    return 0;
  }
  const confidences = result.detection.boxes.map(box => box.confidence || 0);
  const sum = confidences.reduce((acc, curr) => acc + curr, 0);
  return (sum / confidences.length * 100).toFixed(2);
};

// 兼容 class_counts 既可能为对象也可能为字符串
const getClassCounts = (result) => {
  if (!result || !result.detection || !result.detection.class_counts) return null;
  const cc = result.detection.class_counts;
  if (typeof cc === 'string') {
    try {
      return JSON.parse(cc);
    } catch {
      return null;
    }
  }
  return cc;
};

// 获取标注图像的URL
const annotatedImageUrl = computed(() => {
  if (!selectedTask.value || !selectedTask.value.result) return null;
  
  // 尝试多种可能的字段名
  const result = selectedTask.value.result;
  const annotatedPath = result.annotated_image || result.annotatedImage || result.annotatedImageUrl;
  
  if (!annotatedPath) return null;

  // 如果已经是完整URL，直接返回
  if (annotatedPath.startsWith('http://') || annotatedPath.startsWith('https://')) {
    return annotatedPath;
  }

  // 如果是相对路径，转换为完整URL
  // 移除开头的 media/ 或 /media/，因为Django会自动处理
  let path = annotatedPath.replace(/^\/?media\//, '');
  
  // 获取API base URL
  const baseURL = process.env.VUE_APP_API_BASE_URL || 'http://127.0.0.1:8000';
  // 移除 /api 后缀（如果有）
  const apiBase = baseURL.replace(/\/api\/?$/, '');
  
  // 确保路径不以 / 开头（因为 /media/ 已经包含了前导斜杠）
  if (path.startsWith('/')) {
    path = path.substring(1);
  }
  
  // 构建完整URL
  return `${apiBase}/media/${path}`;
});


// 处理表格选择变化
const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

// 批量删除任务
const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要删除的任务')
    return
  }

  ElMessageBox.confirm(
    `确定要删除选中的 ${selectedRows.value.length} 个任务吗？此操作不可恢复。`,
    '批量删除警告',
    {
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
      type: 'warning',
      distinguishCancelAndClose: true
    }
  ).then(async () => {
    try {
      const taskIds = selectedRows.value.map(task => task.id)

      // 调用批量删除API
      await dataStore.batchDeleteTasks(taskIds)

      ElMessage.success(`成功删除 ${taskIds.length} 个任务`)

      // 清空选中状态
      selectedRows.value = []

      // 重新加载任务数据
      await dataStore.loadTasksFromApi(currentUserId.value)

      // 如果当前页没有数据了，跳转到上一页
      if (filteredTasks.value.length === 0 && currentPage.value > 1) {
        currentPage.value--
      }
    } catch (error) {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败：' + (error.message || '未知错误'))
    }
  }).catch((action) => {
    // 用户取消删除或关闭对话框
    if (action === 'cancel') {
      ElMessage.info('已取消删除')
    }
  })
}

// 新增清空任务方法
const handleClearTasks = async () => {
  ElMessageBox.confirm('确定要清空所有分析任务吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await dataStore.clearAnalysisTasksFromBackend()
      // totalTasks 为计算属性，无需手动更新
      ElMessage.success('已清空所有分析任务')
    } catch (e) {
      ElMessage.error('清空任务失败')
    }
  })
}
</script>

<style scoped>
.analysis {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-buttons {
  display: flex;
  gap: 10px;
}

.batch-actions {
  margin: 15px 0;
  padding: 10px 15px;
  background-color: #f0f9ff;
  border: 1px solid #bfdbfe;
  border-radius: 4px;
  display: flex;
  align-items: center;
  gap: 15px;
}

.selection-info {
  font-size: 14px;
  color: #1e40af;
  font-weight: 500;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.analysis-result {
  margin-top: 20px;
}

.analysis-result h3 {
  margin-bottom: 15px;
}

.annotated-image {
  margin-top: 20px;
}

.annotated-image h4 {
  margin-bottom: 10px;
}

.result-details {
  margin-top: 20px;
}

.result-details h4 {
  margin-bottom: 10px;
}
</style>