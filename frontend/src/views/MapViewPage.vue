<template>
  <div class="map-view-page">
    <div class="header">
      <h2>地图可视化</h2>
      <p>查看所有已完成分析的数据点在地图上的分布</p>
    </div>
    
    <div class="map-container">
      <!-- 地图组件 -->
      <MapView 
        :dataPoints="allDataPoints" 
        @marker-click="handleMarkerClick" 
      />
    </div>
    
    <!-- 数据点详情对话框 -->
    <el-dialog 
      v-model="detailDialogVisible" 
      title="数据点详情" 
      width="600px"
      destroy-on-close
    >
      <div v-if="selectedDataPoint" class="data-point-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="标题">{{ selectedDataPoint.title }}</el-descriptions-item>
          <el-descriptions-item label="类型">
            {{ selectedDataPoint.type === 'image' ? '图片' : '视频' }}
          </el-descriptions-item>
          <el-descriptions-item label="时间">
            {{ formatDateTime(selectedDataPoint.timestamp) }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(selectedDataPoint.analysisStatus)">
              {{ getStatusText(selectedDataPoint.analysisStatus) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="位置" :span="2">
            {{ selectedDataPoint.latitude.toFixed(6) }}, {{ selectedDataPoint.longitude.toFixed(6) }}
            <el-tag v-if="selectedDataPoint.isDefaultLocation" type="warning" size="small" style="margin-left: 10px">
              默认位置
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
        
        <!-- 分析结果部分 -->
        <div v-if="selectedDataPoint.analysisResult" class="analysis-result">
          <h3>分析结果</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item v-if="selectedDataPoint.analysisResult.detection" label="检测对象">
              {{ selectedDataPoint.analysisResult.detection.boxes?.[0]?.label || '未知' }}
            </el-descriptions-item>
            <el-descriptions-item v-if="selectedDataPoint.analysisResult.detection" label="置信度">
              {{ selectedDataPoint.analysisResult.detection.boxes?.[0]?.confidence 
                ? (selectedDataPoint.analysisResult.detection.boxes[0].confidence * 100).toFixed(2) + '%' 
                : '未知' }}
            </el-descriptions-item>
          </el-descriptions>
          
          <!-- 显示标注后的图片 -->
          <div v-if="selectedDataPoint.analysisResult.annotatedImage" class="annotated-image">
            <h4>标注图片</h4>
            <el-image 
              :src="selectedDataPoint.analysisResult.annotatedImage" 
              fit="cover"
              style="width: 100%; height: 100%; min-height: 400px;"
              :preview-src-list="[selectedDataPoint.analysisResult.annotatedImage]" 
            />
          </div>
        </div>
        
        <!-- 没有分析结果时显示提示 -->
        <div v-else-if="selectedDataPoint.analysisStatus === 'completed'" class="no-result">
          <el-empty description="暂无详细分析结果" />
        </div>
        
        <!-- 正在处理中的数据点 -->
        <div v-else-if="selectedDataPoint.analysisStatus === 'processing'" class="processing">
          <el-result icon="info" title="分析处理中" sub-title="请稍后查看结果" />
        </div>
        
        <!-- 待处理的数据点 -->
        <div v-else-if="selectedDataPoint.analysisStatus === 'pending'" class="pending">
          <el-result icon="warning" title="等待分析" sub-title="该数据尚未开始分析" />
          <div class="action-buttons">
            <el-button type="primary" @click="startAnalysis(selectedDataPoint)">开始分析</el-button>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import MapView from '../components/MapView.vue'
import { useDataStore } from '../store/modules/data'
import { useUserStore } from '../store/modules/user'

const dataStore = useDataStore()
const userStore = useUserStore()

console.log('[MapViewPage] 组件开始初始化:', {
  dataStoreStatus: {
    hasData: !!dataStore.allData,
    dataLength: dataStore.allData?.length || 0,
    lastUpdate: dataStore.lastUpdate
  },
  userStoreStatus: {
    isLoggedIn: !!userStore.userInfo,
    userInfo: userStore.userInfo
  }
})

// 添加模拟数据点
const mockDataPoints = [
  {
    id: 1,
    title: '熊猫栖息地A',
    type: 'image',
    latitude: 35.0000,
    longitude: 105.0000,
    timestamp: new Date().toISOString(),
    analysisStatus: 'completed',
    analysisResult: {
      detection: {
        boxes: [
          {
            label: '大熊猫',
            confidence: 0.95
          }
        ]
      },
      annotatedImage: 'https://example.com/annotated1.jpg'
    }
  },
  {
    id: 2,
    title: '熊猫栖息地B',
    type: 'image',
    latitude: 35.0100,
    longitude: 105.0100,
    timestamp: new Date().toISOString(),
    analysisStatus: 'processing',
    isDefaultLocation: false
  },
  {
    id: 3,
    title: '熊猫栖息地C',
    type: 'video',
    latitude: 34.9900,
    longitude: 104.9900,
    timestamp: new Date().toISOString(),
    analysisStatus: 'pending',
    isDefaultLocation: false
  },
  {
    id: 4,
    title: '熊猫栖息地D',
    type: 'image',
    latitude: 35.0200,
    longitude: 105.0200,
    timestamp: new Date().toISOString(),
    analysisStatus: 'completed',
    analysisResult: {
      detection: {
        boxes: [
          {
            label: '小熊猫',
            confidence: 0.88
          }
        ]
      },
      annotatedImage: 'https://example.com/annotated2.jpg'
    }
  },
  {
    id: 5,
    title: '熊猫栖息地E',
    type: 'image',
    latitude: 34.9800,
    longitude: 104.9800,
    timestamp: new Date().toISOString(),
    analysisStatus: 'failed',
    isDefaultLocation: true
  }
]

// 统一处理所有数据点，确保有latitude和longitude字段
const allDataPoints = computed(() => {
  console.log('[MapViewPage] allDataPoints 计算属性被触发')
  
  // 如果dataStore.allData为空，则使用模拟数据
  const data = (!dataStore.allData || dataStore.allData.length === 0) ? mockDataPoints : dataStore.allData
  
  // 添加数据源详细信息日志
  console.log('[MapViewPage] 数据源详细信息:', {
    source: (!dataStore.allData || dataStore.allData.length === 0) ? '模拟数据' : '真实数据',
    totalPoints: data.length,
    dataSample: data.slice(0, 2).map(item => ({
      id: item.id,
      title: item.title,
      type: item.type,
      location: item.location,
      analysis_status: item.analysis_status
    }))
  })
  
  // 处理数据点，确保每个点都有正确的位置信息
  const processedData = data.map(item => {
    // 检查是否有位置信息
    const hasLocation = item.location && 
                       typeof item.location.latitude === 'number' && 
                       typeof item.location.longitude === 'number'
    
    // 如果没有位置信息，使用默认位置
    const latitude = hasLocation ? item.location.latitude : 35.0000
    const longitude = hasLocation ? item.location.longitude : 105.0000
    
    return {
      id: item.id,
      title: item.title || '未命名位置',
      type: item.type || item.file_type || 'unknown',
      latitude: latitude,
      longitude: longitude,
      timestamp: item.timestamp || item.created_at || new Date().toISOString(),
      analysisStatus: item.analysis_status || 'pending',
      analysisResult: item.analysis_result,
      isDefaultLocation: !hasLocation,
      file_url: item.file_url || item.file
    }
  })
  
  // 添加处理结果日志
  console.log('[MapViewPage] 数据处理结果:', {
    totalProcessed: processedData.length,
    validLocations: processedData.filter(p => !p.isDefaultLocation).length,
    defaultLocations: processedData.filter(p => p.isDefaultLocation).length,
    byType: {
      image: processedData.filter(p => p.type === 'image').length,
      video: processedData.filter(p => p.type === 'video').length,
      unknown: processedData.filter(p => p.type === 'unknown').length
    }
  })
  
  return processedData
})

// 用户信息
const isAdmin = computed(() => {
  const result = userStore.userInfo?.role === 'admin'
  console.log('[MapViewPage] isAdmin 计算属性被触发:', {
    result,
    userInfo: userStore.userInfo,
    computeTime: new Date().toISOString()
  })
  return result
})

const currentUserId = computed(() => {
  const result = userStore.userInfo?.id
  console.log('[MapViewPage] currentUserId 计算属性被触发:', {
    result,
    userInfo: userStore.userInfo,
    computeTime: new Date().toISOString()
  })
  return result
})

// 详情对话框状态
const detailDialogVisible = ref(false)
const selectedDataPoint = ref(null)

// 添加刷新间隔（毫秒）
const REFRESH_INTERVAL = 30000 // 30秒刷新一次

// 添加定时器引用
const refreshTimer = ref(null)

// 添加刷新数据的方法
const refreshData = async () => {
  console.log('[MapViewPage] 开始刷新数据')
  try {
    if (isAdmin.value) {
      console.log('[MapViewPage] 管理员模式刷新数据')
      await dataStore.loadDataFromApi()
    } else if (currentUserId.value) {
      console.log('[MapViewPage] 用户模式刷新数据:', {
        userId: currentUserId.value,
        userInfo: userStore.userInfo
      })
      await dataStore.loadDataFromApi(currentUserId.value)
    } else {
      console.log('[MapViewPage] 未登录模式刷新数据')
      await dataStore.loadDataFromApi()
    }
    console.log('[MapViewPage] 数据刷新成功:', {
      dataCount: dataStore.allData?.length || 0,
      refreshTime: new Date().toISOString(),
      dataStoreStatus: {
        hasData: !!dataStore.allData,
        lastUpdate: dataStore.lastUpdate
      }
    })
  } catch (error) {
    console.error('[MapViewPage] 刷新数据失败:', {
      error,
      isAdmin: isAdmin.value,
      userId: currentUserId.value,
      userInfo: userStore.userInfo,
      errorTime: new Date().toISOString()
    })
  }
}

// 处理标记点击事件
const handleMarkerClick = (dataPoint) => {
  console.log('[MapViewPage] 标记被点击，详细信息:', {
    id: dataPoint.id,
    title: dataPoint.title,
    type: dataPoint.type,
    position: [dataPoint.longitude, dataPoint.latitude],
    status: dataPoint.analysisStatus || dataPoint.analysis_status,
    analysisResult: dataPoint.analysisResult,
    timestamp: dataPoint.timestamp,
    isDefaultLocation: dataPoint.isDefaultLocation,
    clickTime: new Date().toISOString()
  })
  selectedDataPoint.value = dataPoint
  detailDialogVisible.value = true
}

// 开始分析
const startAnalysis = (dataPoint) => {
  console.log('[MapViewPage] 开始分析数据点:', {
    id: dataPoint.id,
    title: dataPoint.title,
    type: dataPoint.type
  })
  
  if (!dataPoint || !dataPoint.id) {
    console.error('[MapViewPage] 数据点无效:', dataPoint)
    ElMessage.error('数据点无效')
    return
  }
  
  // 调用数据存储中的方法创建分析任务
  dataStore.createAnalysisTask({
    media_file_id: dataPoint.id,
    task_type: 'detection'
  })
    .then(() => {
      console.log('[MapViewPage] 分析任务创建成功:', dataPoint.id)
      ElMessage.success('已创建分析任务')
      detailDialogVisible.value = false
    })
    .catch(error => {
      console.error('[MapViewPage] 创建分析任务失败:', {
        error,
        dataPoint
      })
      ElMessage.error(`创建分析任务失败: ${error.message || '未知错误'}`)
    })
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
    minute: '2-digit'
  })
}

// 获取状态类型（用于标签颜色）
const getStatusType = (status) => {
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
  const statusMap = {
    'pending': '等待分析',
    'processing': '分析中',
    'completed': '已完成',
    'failed': '失败',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

// 初始化数据
const initData = async () => {
  console.log('[MapViewPage] 开始初始化数据')
  try {
    if (userStore.userInfo?.isAdmin) {
      console.log('[MapViewPage] 管理员模式加载数据')
      await dataStore.loadDataFromApi()
    } else {
      console.log('[MapViewPage] 用户模式加载数据:', {
        userId: userStore.userInfo?.id
      })
      await dataStore.loadDataFromApi(userStore.userInfo?.id)
    }
    
    console.log('[MapViewPage] 数据加载完成:', {
      dataCount: dataStore.allData?.length || 0,
      firstItem: dataStore.allData?.[0],
      lastItem: dataStore.allData?.[dataStore.allData?.length - 1]
    })
  } catch (error) {
    console.error('[MapViewPage] 数据加载失败:', error)
    ElMessage.error('数据加载失败，将使用模拟数据')
  }
}

// 组件挂载时初始化数据
onMounted(async () => {
  console.log('[MapViewPage] 组件开始挂载')
  await initData()
})

// 组件卸载时清理定时器
onUnmounted(() => {
  console.log('[MapViewPage] 组件卸载')
  if (refreshTimer.value) {
    console.log('[MapViewPage] 清理定时器')
    clearInterval(refreshTimer.value)
    refreshTimer.value = null
  }
})
</script>

<style scoped>
.map-view-page {
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 20px;
}

.header {
  margin-bottom: 20px;
}

.header h2 {
  margin: 0 0 8px 0;
  font-size: 24px;
  color: #303133;
}

.header p {
  margin: 0;
  color: #606266;
  font-size: 14px;
}

.map-container {
  flex: 1;
  min-height: 600px;
  border-radius: 4px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.data-point-detail {
  margin-top: 20px;
}

.analysis-result {
  margin-top: 20px;
}

.analysis-result h3 {
  margin-bottom: 15px;
  font-size: 18px;
  font-weight: 500;
}

.annotated-image {
  margin-top: 20px;
  width: 100%;
  min-height: 400px;
}

.annotated-image h4 {
  margin-bottom: 10px;
  font-size: 16px;
  font-weight: 500;
}

.annotated-image :deep(.el-image__inner) {
  width: 100% !important;
  height: 100% !important;
  min-height: 400px;
  object-fit: cover;
}

.action-buttons {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.no-result, .processing, .pending {
  margin-top: 20px;
  padding: 20px;
  background-color: #f8f8f8;
  border-radius: 4px;
  text-align: center;
}
</style> 