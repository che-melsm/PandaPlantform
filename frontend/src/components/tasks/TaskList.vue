<template>
  <div class="task-list">
    <div class="task-header">
      <h2>分析任务列表</h2>
      <div>
        <el-button type="primary" @click="$router.push('/tasks/create')">
          创建任务
        </el-button>
        <el-button type="danger" @click="handleClearTasks" style="margin-left: 10px;">
          清空任务
        </el-button>
      </div>
    </div>
    <div class="task-filters">
      <el-select v-model="statusFilter" placeholder="任务状态" @change="handleStatusChange">
        <el-option label="全部" value=""></el-option>
        <el-option label="等待中" value="pending"></el-option>
        <el-option label="处理中" value="processing"></el-option>
        <el-option label="已完成" value="completed"></el-option>
        <el-option label="已失败" value="failed"></el-option>
        <el-option label="已取消" value="cancelled"></el-option>
      </el-select>
    </div>
    
    <el-table :data="taskList" style="width: 100%">
      <el-table-column prop="id" label="任务ID" width="80"></el-table-column>
      <el-table-column prop="media_file.name" label="文件名称"></el-table-column>
      <el-table-column prop="task_type" label="任务类型" width="100">
        <template #default="scope">
          {{ getTaskTypeName(scope.row.task_type) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ getStatusName(scope.row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="progress" label="进度" width="200">
        <template #default="scope">
          <el-progress 
            :percentage="scope.row.progress"
            :status="getProgressStatus(scope.row.status)"
          ></el-progress>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="scope">
          {{ formatDate(scope.row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button 
            v-if="scope.row.status === 'processing'"
            size="small" 
            type="danger" 
            @click="cancelTask(scope.row)"
          >取消</el-button>
          <el-button 
            v-if="scope.row.status === 'completed'"
            size="small" 
            type="primary" 
            @click="handleViewResult(scope.row)"
          >查看结果</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- 任务结果对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="分析结果"
      width="70%"
    >
      <div v-if="currentTask">
        <h3>检测结果统计</h3>
        <div class="result-summary">
          <p>总目标数：{{ currentTask.result?.summary?.total_objects || 0 }}</p>
          <p>检测到的类别：{{ currentTask.result?.summary?.classes_detected?.join(', ') || '无' }}</p>
          <p>平均置信度：{{ calculateAverageConfidence(getParsedResult(currentTask.result)) }}%</p>
        </div>
        
        <h3>标注图像</h3>
        <div style="width: 100%; min-height: 500px; margin-bottom: 20px;">
          <el-image 
            v-if="annotatedImageUrl"
            :src="annotatedImageUrl"
            fit="cover"
            style="width: 100%; height: 100%; min-height: 500px;"
            :preview-src-list="[annotatedImageUrl]"
          />
          <el-empty v-else description="暂无标注图像" />
        </div>
        
        <h3>详细检测结果</h3>
        <el-table :data="currentTask.result?.detection?.boxes || []" style="width: 100%">
          <el-table-column prop="class_name" label="类别"></el-table-column>
          <el-table-column prop="confidence" label="置信度">
            <template #default="scope">
              {{ (scope.row.confidence * 100).toFixed(2) }}%
            </template>
          </el-table-column>
          <el-table-column prop="bbox" label="边界框">
            <template #default="scope">
              [{{ scope.row.bbox.map(v => v.toFixed(2)).join(', ') }}]
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useDataStore } from '@/store/modules/data'
import { ElMessage } from 'element-plus'
import { formatDate } from '@/utils/date'

export default {
  name: 'TaskList',
  setup() {
    console.log('TaskList setup 执行');
    const dataStore = useDataStore()
    const loading = ref(false)
    const taskList = ref([])
    const total = ref(0)
    const currentPage = ref(1)
    const pageSize = ref(10)
    const statusFilter = ref('')
    const dialogVisible = ref(false)
    const currentTask = ref(null)
    const refreshTimer = ref(null)

    const loadTasks = async () => {
      if (loading.value) return // 避免重复加载
      
      loading.value = true
      try {
        const params = {
          page: currentPage.value,
          page_size: pageSize.value
        }
        if (statusFilter.value) {
          params.status = statusFilter.value
        }
        await dataStore.loadTasksFromApi()
        taskList.value = dataStore.analysisTasks
        total.value = dataStore.analysisTasks.length
      } catch (error) {
        ElMessage.error('加载任务列表失败')
      } finally {
        loading.value = false
      }
    }

    const handleStatusChange = () => {
      currentPage.value = 1
      loadTasks()
    }

    const handlePageChange = (page) => {
      currentPage.value = page
      loadTasks()
    }

    const handleSizeChange = (size) => {
      pageSize.value = size
      currentPage.value = 1
      loadTasks()
    }

    const handleViewResult = (task) => {
      alert('handleViewResult 被调用');
      console.log('handleViewResult 被调用', task);
      currentTask.value = task
      dialogVisible.value = true
      // 调试输出
      console.log('handleViewResult: currentTask.result =', task.result, '类型:', typeof task.result)
    }

    // 获取任务类型名称
    const getTaskTypeName = (type) => {
      const types = {
        'detection': '目标检测',
        'classification': '图像分类',
        'segmentation': '图像分割'
      }
      return types[type] || type
    }
    
    // 获取状态名称
    const getStatusName = (status) => {
      const statuses = {
        'pending': '等待中',
        'processing': '处理中',
        'completed': '已完成',
        'failed': '已失败',
        'cancelled': '已取消'
      }
      return statuses[status] || status
    }
    
    // 获取状态类型
    const getStatusType = (status) => {
      const types = {
        'pending': 'info',
        'processing': 'warning',
        'completed': 'success',
        'failed': 'danger',
        'cancelled': 'info'
      }
      return types[status] || ''
    }
    
    // 获取进度状态
    const getProgressStatus = (status) => {
      if (status === 'failed') return 'exception'
      if (status === 'completed') return 'success'
      return ''
    }

    // 计算平均置信度
    const calculateAverageConfidence = (result) => {
      console.log('calculateAverageConfidence 输入:', result)
      if (!result || !result.detection || !result.detection.boxes || result.detection.boxes.length === 0) {
        return 0;
      }
      const confidences = result.detection.boxes.map(box => box.confidence || 0);
      const sum = confidences.reduce((acc, curr) => acc + curr, 0);
      const average = sum / confidences.length;
      console.log('calculateAverageConfidence 置信度数组:', confidences, '平均:', average)
      return (average * 100).toFixed(2);
    };

    // 新增：解析 result 字段
    const getParsedResult = (result) => {
      console.log('getParsedResult 输入:', result, '类型:', typeof result)
      if (!result) return {};
      if (typeof result === 'string') {
        try {
          const parsed = JSON.parse(result);
          console.log('getParsedResult 解析后:', parsed)
          return parsed;
        } catch (e) {
          console.error('getParsedResult 解析失败:', e)
          return {};
        }
      }
      return result;
    };

    // 获取标注图像的URL
    const annotatedImageUrl = computed(() => {
      if (!currentTask.value || !currentTask.value.result) return null;
      
      // 解析result（可能是字符串）
      const result = getParsedResult(currentTask.value.result);
      
      // 尝试多种可能的字段名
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

    // 新增清空任务方法
    const handleClearTasks = () => {
      dataStore.clearAnalysisTasks()
      taskList.value = []
      total.value = 0
      ElMessage.success('已清空所有分析任务')
    }

    onMounted(() => {
      loadTasks()
      // 每30秒刷新一次任务列表
      refreshTimer.value = setInterval(() => {
        loadTasks()
      }, 30000)
    })

    onUnmounted(() => {
      // 组件卸载时清除定时器
      if (refreshTimer.value) {
        clearInterval(refreshTimer.value)
        refreshTimer.value = null
      }
    })

    // setup末尾加全局log，确认setup被执行
    console.log('TaskList setup 执行，handleViewResult 注册:', typeof handleViewResult);

    return {
      loading,
      taskList,
      total,
      currentPage,
      pageSize,
      statusFilter,
      dialogVisible,
      currentTask,
      handleStatusChange,
      handlePageChange,
      handleSizeChange,
      handleViewResult,
      formatDate,
      getTaskTypeName,
      getStatusName,
      getStatusType,
      getProgressStatus,
      calculateAverageConfidence,
      getParsedResult,
      annotatedImageUrl,
      cancelTask: async (task) => {
        try {
          console.log('开始取消任务:', task.id)
          await dataStore.cancelTask(task.id)
          ElMessage.success('任务已取消')
          await loadTasks()
          console.log('任务取消成功')
        } catch (error) {
          console.error('取消任务失败:', error)
          ElMessage.error('取消任务失败')
        }
      },
      handleClearTasks
    }
  }
}
</script>

<style scoped>
.task-list {
  padding: 20px;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.task-filters {
  margin-bottom: 20px;
}

.result-summary {
  margin: 20px 0;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.annotated-image {
  width: 100%;
  height: 100%;
  min-height: 500px;
  margin: 20px 0;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
}

.annotated-image :deep(.el-image__inner) {
  width: 100% !important;
  height: 100% !important;
  object-fit: cover;
}
</style> 