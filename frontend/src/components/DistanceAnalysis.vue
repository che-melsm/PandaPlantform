<template>
  <div class="distance-analysis">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span>数据点距离分析</span>
          <el-button type="primary" :loading="analyzing" @click="startAnalysis">
            开始分析
          </el-button>
        </div>
      </template>

      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="最小距离" prop="minDistance">
              <el-input-number v-model="form.minDistance" :min="0" :max="10" :step="0.1" :precision="1"
                controls-position="right" style="width: 100%" />
              <span class="unit">km</span>
            </el-form-item>
          </el-col>

          <el-col :span="12">
            <el-form-item label="最大距离" prop="maxDistance">
              <el-input-number v-model="form.maxDistance" :min="0" :max="10" :step="0.1" :precision="1"
                controls-position="right" style="width: 100%" />
              <span class="unit">km</span>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="输出目录" prop="outputDir">
          <el-input v-model="form.outputDir" placeholder="输出文件目录名称" />
        </el-form-item>

        <el-form-item label="分析说明">
          <el-alert title="分析功能说明" type="info" :closable="false" show-icon>
            <template #default>
              <p>• 计算每个月数据点之间的直线距离（基于经纬度）</p>
              <p>• 生成两个CSV文件：完整距离数据 + 指定范围内的过滤数据</p>
              <p>• 生成地图可视化图片，根据您设置的距离范围动态调整颜色</p>
              <p>• 图片中数据点旁显示的是海拔高度（单位：米），无海拔数据显示"N/A"</p>
              <p>• 可视化只显示在您指定距离范围内的连线</p>
            </template>
          </el-alert>
        </el-form-item>
      </el-form>

      <!-- 分析结果 -->
      <div v-if="analysisResult" class="analysis-result">
        <el-divider>分析结果</el-divider>

        <el-descriptions :column="2" border>
          <el-descriptions-item label="分析状态">
            <el-tag :type="analysisResult.success ? 'success' : 'danger'">
              {{ analysisResult.success ? '成功' : '失败' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="输出目录">
            {{ analysisResult.output_dir || analysisResult.data?.output_directory || '未知' }}
          </el-descriptions-item>
          <el-descriptions-item label="距离范围">
            {{ analysisResult.parameters?.min_distance || analysisResult.data?.min_distance || 0 }} -
            {{ analysisResult.parameters?.max_distance || analysisResult.data?.max_distance || 0 }} km
          </el-descriptions-item>
          <el-descriptions-item label="处理时间">
            {{ formatDateTime(analysisResult.timestamp) }}
          </el-descriptions-item>
          <el-descriptions-item label="数据点总数" v-if="analysisResult.data?.total_data_points">
            {{ analysisResult.data.total_data_points }} 个
          </el-descriptions-item>
          <el-descriptions-item label="处理月份数" v-if="analysisResult.data?.processed_months !== undefined">
            {{ analysisResult.data.processed_months }} 个月
          </el-descriptions-item>
          <el-descriptions-item label="跳过月份数" v-if="analysisResult.data?.skipped_months_count > 0">
            <el-tag type="warning">{{ analysisResult.data.skipped_months_count }} 个月</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="已处理数据点" v-if="analysisResult.data?.processed_data_points">
            {{ analysisResult.data.processed_data_points }} / {{ analysisResult.data.total_data_points }} 个
          </el-descriptions-item>
        </el-descriptions>

        <!-- 显示每月分析结果 -->
        <div v-if="analysisResult.data?.results && analysisResult.data.results.length > 0" style="margin-top: 20px;">
          <h4>各月分析结果</h4>
          <el-table :data="analysisResult.data.results" stripe>
            <el-table-column prop="month" label="月份" width="120" />
            <el-table-column prop="data_points" label="数据点数" width="100" />
            <el-table-column prop="valid_connections" label="有效连线" width="100" />
            <el-table-column prop="csv_file" label="CSV文件" min-width="200" />
            <el-table-column prop="png_file" label="可视化图片" min-width="200" />
          </el-table>
        </div>

        <!-- 显示跳过的月份 -->
        <div v-if="analysisResult.data?.skipped_months && analysisResult.data.skipped_months.length > 0"
          style="margin-top: 20px;">
          <el-alert title="部分月份未处理" type="warning" :closable="false" show-icon>
            <template #default>
              <p style="margin-bottom: 10px;">以下月份的数据点不足2个，无法进行距离分析：</p>
              <ul style="margin: 0; padding-left: 20px;">
                <li v-for="skipped in analysisResult.data.skipped_months" :key="skipped.month">
                  <strong>{{ skipped.month }}</strong>：{{ skipped.data_points }} 个数据点
                  <span style="color: #E6A23C;">（{{ skipped.reason }}）</span>
                </li>
              </ul>
            </template>
          </el-alert>
        </div>

        <!-- 显示调试信息 -->
        <div v-if="analysisResult.debug_info" class="debug-info" style="margin-top: 20px;">
          <el-alert title="诊断信息" type="warning" :closable="false" show-icon>
            <template #default>
              <p><strong>数据总数：</strong>{{ analysisResult.debug_info.total }} 个</p>
              <p><strong>有坐标：</strong>{{ analysisResult.debug_info.with_coordinates }} 个</p>
              <p><strong>已分析：</strong>{{ analysisResult.debug_info.analyzed }} 个</p>
              <p><strong>符合条件：</strong>{{ analysisResult.debug_info.valid_for_distance_analysis }} 个</p>
              <p style="margin-top: 10px; color: #E6A23C;">
                💡 提示：请在"数据管理"页面对数据点击"分析"按钮执行AI分析后，再进行距离分析。
              </p>
            </template>
          </el-alert>
        </div>

        <div v-if="analysisResult.command_output" class="command-output">
          <h4>处理日志</h4>
          <el-input v-model="analysisResult.command_output" type="textarea" :rows="6" readonly
            style="font-family: monospace;" />
        </div>
      </div>

      <!-- 历史记录 -->
      <div v-if="analysisHistory.length > 0" class="analysis-history">
        <el-divider>分析历史</el-divider>

        <el-table :data="analysisHistory" stripe>
          <el-table-column prop="timestamp" label="时间" width="180">
            <template #default="scope">
              {{ formatDateTime(scope.row.timestamp) }}
            </template>
          </el-table-column>
          <el-table-column prop="parameters.min_distance" label="最小距离(km)" width="120" />
          <el-table-column prop="parameters.max_distance" label="最大距离(km)" width="120" />
          <el-table-column prop="output_dir" label="输出目录" width="150" />
          <el-table-column prop="success" label="状态" width="80">
            <template #default="scope">
              <el-tag :type="scope.row.success ? 'success' : 'danger'" size="small">
                {{ scope.row.success ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="scope">
              <el-button size="small" @click="viewDetails(scope.row)" :disabled="!scope.row.success">
                查看
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="分析详情" width="800px">
      <div v-if="selectedResult">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="分析时间">
            {{ formatDateTime(selectedResult.timestamp) }}
          </el-descriptions-item>
          <el-descriptions-item label="距离范围">
            {{ selectedResult.parameters?.min_distance || 0 }} - {{ selectedResult.parameters?.max_distance || 0 }} km
          </el-descriptions-item>
          <el-descriptions-item label="输出目录">
            {{ selectedResult.output_dir }}
          </el-descriptions-item>
        </el-descriptions>

        <div v-if="selectedResult.command_output" style="margin-top: 20px;">
          <h4>处理详情</h4>
          <el-input v-model="selectedResult.command_output" type="textarea" :rows="10" readonly
            style="font-family: monospace; font-size: 12px;" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'DistanceAnalysis',
  setup() {
    const analyzing = ref(false)
    const analysisResult = ref(null)
    const analysisHistory = ref([])
    const detailVisible = ref(false)
    const selectedResult = ref(null)
    const formRef = ref(null)

    const form = reactive({
      minDistance: 0,
      maxDistance: 10,
      outputDir: 'distance_analysis'
    })

    const rules = {
      minDistance: [
        { required: true, message: '请输入最小距离', trigger: 'blur' },
        { type: 'number', min: 0, max: 10, message: '距离必须在0-10km之间', trigger: 'blur' }
      ],
      maxDistance: [
        { required: true, message: '请输入最大距离', trigger: 'blur' },
        { type: 'number', min: 0, max: 10, message: '距离必须在0-10km之间', trigger: 'blur' }
      ],
      outputDir: [
        { required: true, message: '请输入输出目录', trigger: 'blur' },
        { min: 1, max: 50, message: '目录名长度在1-50个字符', trigger: 'blur' }
      ]
    }

    const startAnalysis = async () => {
      try {
        // 表单验证
        const valid = await formRef.value.validate()
        if (!valid) return

        // 参数验证
        if (form.minDistance >= form.maxDistance) {
          ElMessage.error('最小距离必须小于最大距离')
          return
        }

        analyzing.value = true

        ElMessage.info('开始分析，请稍候...')

        const response = await api.post('/media/media-files/distance_analysis/', {
          minDistance: form.minDistance,
          maxDistance: form.maxDistance,
          outputDir: form.outputDir
        })

        if (response.data.success) {
          const result = {
            ...response.data,
            timestamp: new Date().toISOString()
          }

          analysisResult.value = result
          analysisHistory.value.unshift(result)

          // 保存到本地存储
          localStorage.setItem('distanceAnalysisHistory', JSON.stringify(analysisHistory.value))

          ElMessage.success('距离分析完成！')
        } else {
          throw new Error(response.data.message || '分析失败')
        }

      } catch (error) {
        console.error('距离分析失败:', error)
        console.error('错误详情:', error.response?.data)
        console.error('错误状态码:', error.response?.status)
        console.error('完整响应:', error.response)

        // 提取错误信息和调试信息
        const errorMessage = error.response?.data?.message || error.message || '分析失败'
        const debugInfo = error.response?.data?.debug_info

        const errorResult = {
          success: false,
          message: errorMessage,
          timestamp: new Date().toISOString(),
          parameters: {
            min_distance: form.minDistance,
            max_distance: form.maxDistance
          },
          output_dir: form.outputDir,
          debug_info: debugInfo
        }

        analysisResult.value = errorResult
        analysisHistory.value.unshift(errorResult)

        // 显示更详细的错误信息
        if (debugInfo) {
          ElMessage({
            type: 'error',
            message: errorMessage,
            duration: 5000,
            dangerouslyUseHTMLString: true
          })
        } else {
          ElMessage.error(errorMessage)
        }
      } finally {
        analyzing.value = false
      }
    }

    const viewDetails = (result) => {
      selectedResult.value = result
      detailVisible.value = true
    }

    const loadHistory = () => {
      try {
        const saved = localStorage.getItem('distanceAnalysisHistory')
        if (saved) {
          analysisHistory.value = JSON.parse(saved)
        }
      } catch (error) {
        console.error('加载分析历史失败:', error)
      }
    }

    onMounted(() => {
      loadHistory()
    })

    return {
      analyzing,
      analysisResult,
      analysisHistory,
      detailVisible,
      selectedResult,
      formRef,
      form,
      rules,
      startAnalysis,
      viewDetails,
      formatDateTime
    }
  }
}
</script>

<style scoped>
.distance-analysis {
  padding: 20px;
}

.analysis-card {
  max-width: 1200px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.unit {
  margin-left: 8px;
  color: #666;
  font-size: 14px;
}

.analysis-result,
.analysis-history {
  margin-top: 20px;
}

.command-output {
  margin-top: 20px;
}

.command-output h4 {
  margin-bottom: 10px;
  color: #303133;
}

:deep(.el-form-item__content) {
  display: flex;
  align-items: center;
}

:deep(.el-input-number) {
  flex: 1;
}
</style>
