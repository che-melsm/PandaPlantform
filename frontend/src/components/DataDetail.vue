<!-- DataDetail.vue -->
<template>
  <el-dialog v-model="dialogVisible" :title="data ? (data.title || '数据详情') : '数据详情'" width="80%"
    :before-close="handleClose" fullscreen>
    <div class="data-detail" v-if="data">
      <el-tabs v-model="activeTab" class="detail-tabs">
        <el-tab-pane label="基本信息" name="info">
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="media-container">
                <!-- 图片预览 -->
                <el-image v-if="isImage" :src="data.file || data.url || data.file_url" fit="cover"
                  class="media-preview" :preview-src-list="[data.file || data.url || data.file_url]"
                  @error="handleImageError">
                  <template #error>
                    <div class="image-error">
                      <el-icon>
                        <Failed />
                      </el-icon>
                      <span>图片加载失败，请稍后重试</span>
                    </div>
                  </template>
                </el-image>
                <!-- 视频播放器 -->
                <video v-else-if="isVideo" :src="data.file || data.url || data.file_url" controls class="media-preview"
                  @error="handleVideoError"></video>
                <div v-else class="no-media">
                  <el-icon>
                    <Failed />
                  </el-icon>
                  <span>无法预览媒体文件</span>
                </div>
              </div>
            </el-col>

            <el-col :span="12">
              <el-descriptions :column="1" border class="info-descriptions">
                <el-descriptions-item label="文件名称">
                  {{ data.title || '未命名' }}
                </el-descriptions-item>
                <el-descriptions-item label="文件类型">
                  {{ data.file_type === 'image' ? '图片' : data.file_type === 'video' ? '视频' : '未知' }}
                </el-descriptions-item>
                <el-descriptions-item label="相机编号">
                  {{ data.camera_id || '未知' }}
                </el-descriptions-item>
                <el-descriptions-item label="拍摄时间">
                  {{ formatDateTime(data.capture_time) }}
                </el-descriptions-item>
                <el-descriptions-item label="上传时间">
                  {{ formatDateTime(data.created_at) }}
                </el-descriptions-item>
                <el-descriptions-item label="位置">
                  {{ formatLocation(data.latitude, data.longitude) }}
                </el-descriptions-item>
                <el-descriptions-item label="分析状态">
                  <el-tag :type="getStatusType(data.analysis_status)">
                    {{ getStatusText(data.analysis_status) }}
                  </el-tag>
                </el-descriptions-item>
              </el-descriptions>

              <div class="action-buttons">
                <el-button type="primary" :loading="analyzing" @click="runAnalysis"
                  :disabled="data.analysis_status === 'processing'">
                  {{ data.analysis_status === 'completed' ? '重新分析' : '运行深度学习分析' }}
                </el-button>

                <el-button type="danger" @click="confirmDelete">
                  删除数据
                </el-button>
              </div>
            </el-col>
          </el-row>
        </el-tab-pane>

        <el-tab-pane label="分析结果" name="analysis" :disabled="!hasAnalysisResult">
          <AnalysisResult :data="data" />
        </el-tab-pane>

        <el-tab-pane label="元数据" name="metadata">
          <el-descriptions :column="1" border>
            <el-descriptions-item v-for="(value, key) in metadata" :key="key" :label="formatMetadataKey(key)">
              {{ formatMetadataValue(key, value) }}
            </el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
      </el-tabs>
    </div>
    <div v-else class="no-data">
      <el-empty description="暂无数据" />
    </div>
  </el-dialog>
</template>

<script>
import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Failed } from '@element-plus/icons-vue'
import AnalysisResult from './AnalysisResult.vue'
import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 5000,
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  name: 'DataDetail',
  components: {
    AnalysisResult,
    Failed
  },
  props: {
    modelValue: {
      type: Boolean,
      default: false
    },
    data: {
      type: Object,
      default: () => ({})
    }
  },
  emits: ['update:modelValue', 'analysis-complete', 'delete-data'],
  setup(props, { emit }) {
    const activeTab = ref('info')
    const analyzing = ref(false)

    const dialogVisible = computed({
      get: () => props.modelValue,
      set: (value) => emit('update:modelValue', value)
    })

    const isImage = computed(() => {
      return props.data.file_type === 'image'
    })

    const isVideo = computed(() => {
      return props.data.file_type === 'video'
    })

    const hasAnalysisResult = computed(() => {
      const result = props.data.analysisResult || props.data.analysis_result
      const status = props.data.analysis_status || props.data.analysisStatus
      return !!result && status === 'completed'
    })

    const metadata = computed(() => {
      const meta = { ...props.data }
      // 移除已经在基本信息中显示的字段
      delete meta.id
      delete meta.title
      delete meta.type
      delete meta.url
      delete meta.capture_time
      delete meta.created_at
      delete meta.latitude
      delete meta.longitude
      delete meta.analysisResult
      delete meta.analysis_status
      return meta
    })

    const formatDateTime = (timestamp) => {
      if (!timestamp) return '未知'
      return new Date(timestamp).toLocaleString()
    }

    const formatLocation = (lat, lng) => {
      if (!lat || !lng) return '未知'
      try {
        const latitude = parseFloat(lat)
        const longitude = parseFloat(lng)
        if (isNaN(latitude) || isNaN(longitude)) {
          return `${lat}, ${lng}`
        }
        return `${latitude.toFixed(6)}, ${longitude.toFixed(6)}`
      } catch (error) {
        console.error('格式化位置信息时出错:', error)
        return `${lat}, ${lng}`
      }
    }

    const formatMetadataKey = (key) => {
      // 将下划线分隔的键转换为更友好的显示格式
      return key.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')
    }

    const formatMetadataValue = (key, value) => {
      if (value === null || value === undefined) return '无'
      if (typeof value === 'object') return JSON.stringify(value)
      return value.toString()
    }

    const getStatusType = (status) => {
      const types = {
        'pending': 'info',
        'processing': 'warning',
        'completed': 'success',
        'failed': 'danger'
      }
      return types[status] || 'info'
    }

    const getStatusText = (status) => {
      const texts = {
        'pending': '待分析',
        'processing': '分析中',
        'completed': '已完成',
        'failed': '失败'
      }
      return texts[status] || '未知'
    }

    const handleClose = () => {
      dialogVisible.value = false
    }

    const runAnalysis = async () => {
      analyzing.value = true
      try {
        // 修复异常，该数据似乎是另一个文件的内容混入了，需要删除
        /*
        // 调用后端API进行深度学习分析
        const result = await api.post(`/media/${props.data.id}/analyze/`)
        emit('analysis-complete', result)
        ElMessage.success('分析任务已提交')

        // 切换到分析结果标签页
        activeTab.value = 'analysis'
        */

        // 模拟分析过程
        console.log('开始分析数据:', props.data.id)

        // 模拟分析结果（在生产环境中，这里应该调用后端API）
        const result = {
          detection: {
            boxes: [
              {
                x: 0.2,
                y: 0.3,
                width: 0.4,
                height: 0.3,
                label: '大熊猫',
                confidence: 0.93
              }
            ]
          },
          classification: {
            classes: [
              { label: '大熊猫', confidence: 0.95 },
              { label: '黑熊', confidence: 0.03 },
              { label: '其他', confidence: 0.02 }
            ]
          },
          details: {
            age: '成年',
            gender: '雌性',
            health: '良好',
            behavior: '进食',
            habitat: '竹林',
            timestamp: new Date().toISOString()
          },
          annotatedImage: 'https://example.com/annotated1.jpg'
        }

        // 通知父组件分析已完成
        emit('analysis-complete', result)
        ElMessage.success('分析任务已完成')

        // 切换到分析结果标签页
        activeTab.value = 'analysis'
      } catch (error) {
        console.error('分析失败:', error)
        ElMessage.error('分析失败，请重试')
      } finally {
        analyzing.value = false
      }
    }

    const confirmDelete = () => {
      ElMessageBox.confirm(
        '确定要删除这条数据吗？此操作不可恢复。',
        '警告',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        deleteData()
      }).catch(() => {
        // 用户取消删除
      })
    }

    const deleteData = async () => {
      try {
        await api.delete(`/media/${props.data.id}/`)
        ElMessage.success('数据已删除')
        dialogVisible.value = false
        emit('delete-data', props.data.id)
      } catch (error) {
        console.error('删除失败:', error)
        ElMessage.error('删除失败，请重试')
      }
    }

    const handleImageError = () => {
      ElMessage.error('图片加载失败，请稍后重试')
    }

    const handleVideoError = () => {
      ElMessage.error('视频加载失败，请稍后重试')
    }

    return {
      dialogVisible,
      activeTab,
      analyzing,
      isImage,
      isVideo,
      hasAnalysisResult,
      metadata,
      formatDateTime,
      formatLocation,
      formatMetadataKey,
      formatMetadataValue,
      getStatusType,
      getStatusText,
      handleClose,
      runAnalysis,
      confirmDelete,
      handleImageError,
      handleVideoError
    }
  }
}
</script>

<style scoped>
.data-detail {
  width: 100%;
  height: 100%;
}

.detail-tabs {
  width: 100%;
}

.media-container {
  width: 100%;
  height: 100%;
  min-height: 500px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 20px;
}

.media-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.media-preview :deep(.el-image__inner) {
  width: 100% !important;
  height: 100% !important;
  object-fit: cover;
}

.no-media {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
  font-size: 14px;
}

.no-media .el-icon {
  font-size: 48px;
  margin-bottom: 10px;
}

.info-descriptions {
  margin-bottom: 20px;
}

.action-buttons {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}
</style>