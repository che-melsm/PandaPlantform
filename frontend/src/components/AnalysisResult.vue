<!-- AnalysisResult.vue -->
<template>
  <div class="analysis-result">
    <el-tabs v-model="activeTab" class="result-tabs">
      <el-tab-pane label="对象检测" name="detection">
        <div class="result-content" v-if="hasDetectionResult">
          <!-- 图像切换选项 -->
          <div v-if="annotatedImageUrl" class="image-switch">
            <el-radio-group v-model="showAnnotatedImage" size="small">
              <el-radio-button :label="true">标注图像</el-radio-button>
              <el-radio-button :label="false">原始图像</el-radio-button>
            </el-radio-group>
          </div>

          <div class="result-image-container">
            <!-- 如果有标注图像且选择显示标注图像，则显示标注图像 -->
            <el-image 
              v-if="showAnnotatedImage && annotatedImageUrl"
              :src="annotatedImageUrl" 
              fit="cover" 
              class="result-image"
              :preview-src-list="[annotatedImageUrl]"
            >
              <template #error>
                <div class="image-error">
                  <el-icon>
                    <Failed />
                  </el-icon>
                  <span>加载失败</span>
                </div>
              </template>
            </el-image>
            
            <!-- 否则显示原始图像（带手动检测框） -->
            <template v-else>
              <el-image :src="data.file || data.url || data.file_url" fit="cover" class="result-image">
                <template #error>
                  <div class="image-error">
                    <el-icon>
                      <Failed />
                    </el-icon>
                    <span>加载失败</span>
                  </div>
                </template>
              </el-image>

              <!-- 检测框（仅在显示原始图像时显示） -->
              <div v-for="(box, index) in detectionBoxes" :key="index" class="detection-box" :style="getBoxStyle(box)">
                <div class="box-label">{{ box.class_name || box.label }} {{ formatConfidence(box.confidence) }}</div>
              </div>
            </template>
          </div>

          <div class="detection-summary">
            <h3>检测结果摘要</h3>
            <el-table :data="detectionSummary" stripe style="width: 100%">
              <el-table-column prop="label" label="对象类别" />
              <el-table-column prop="count" label="数量" width="80" />
              <el-table-column prop="confidence" label="平均置信度" width="120">
                <template #default="scope">
                  {{ (scope.row.confidence * 100).toFixed(1) }}%
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
        <el-empty v-else description="暂无对象检测结果" />
      </el-tab-pane>

      <el-tab-pane label="分类结果" name="classification">
        <div class="result-content" v-if="hasClassificationResult">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-image :src="data.file || data.url || data.file_url" fit="cover" class="result-image" />
            </el-col>
            <el-col :span="12">
              <h3>分类结果</h3>
              <div class="classification-chart" ref="classificationChart"></div>
            </el-col>
          </el-row>
        </div>
        <el-empty v-else description="暂无分类结果" />
      </el-tab-pane>

      <el-tab-pane label="分割结果" name="segmentation">
        <div class="result-content" v-if="hasSegmentationResult">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-image :src="data.file || data.url || data.file_url" fit="cover" class="result-image" />
            </el-col>
            <el-col :span="12">
              <el-image :src="segmentationImageUrl" fit="cover" class="result-image" />
            </el-col>
          </el-row>
          <div class="segmentation-legend">
            <div v-for="(item, index) in segmentationClasses" :key="index" class="legend-item">
              <div class="color-box" :style="{ backgroundColor: item.color }"></div>
              <span>{{ item.label }}</span>
            </div>
          </div>
        </div>
        <el-empty v-else description="暂无分割结果" />
      </el-tab-pane>

      <el-tab-pane label="原始数据" name="raw">
        <div class="result-content">
          <el-input type="textarea" :rows="15" v-model="rawResultJson" readonly class="raw-result" />
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { Failed } from '@element-plus/icons-vue'
import * as echarts from 'echarts/core'
import { BarChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, TitleComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

// 注册必要的组件
echarts.use([BarChart, PieChart, GridComponent, TooltipComponent, TitleComponent, LegendComponent, CanvasRenderer])

export default {
  name: 'AnalysisResult',
  components: {
    Failed
  },
  props: {
    data: {
      type: Object,
      default: () => ({})
    }
  },
  setup(props) {
    const activeTab = ref('detection')
    const classificationChart = ref(null)
    const showAnnotatedImage = ref(true) // 默认显示标注图像
    let chart = null

    // 解析分析结果
    const parsedResult = computed(() => {
      const raw = props.data?.analysisResult ?? props.data?.analysis_result
      if (!raw) return {}

      try {
        if (typeof raw === 'string') {
          return JSON.parse(raw)
        }
        return raw
      } catch (e) {
        console.error('解析分析结果失败:', e)
        return {}
      }
    })

    // 获取标注图像的URL
    const annotatedImageUrl = computed(() => {
      // 优先从解析结果中获取
      const annotatedPath = parsedResult.value?.annotated_image || parsedResult.value?.annotatedImage
      if (!annotatedPath) return null

      // 如果已经是完整URL，直接返回
      if (annotatedPath.startsWith('http://') || annotatedPath.startsWith('https://')) {
        return annotatedPath
      }

      // 如果是相对路径，转换为完整URL
      // 移除开头的 media/ 或 /media/，因为Django会自动处理
      let path = annotatedPath.replace(/^\/?media\//, '')
      
      // 获取API base URL
      const baseURL = process.env.VUE_APP_API_BASE_URL || 'http://127.0.0.1:8000'
      // 移除 /api 后缀（如果有）
      const apiBase = baseURL.replace(/\/api\/?$/, '')
      
      // 确保路径不以 / 开头（因为 /media/ 已经包含了前导斜杠）
      if (path.startsWith('/')) {
        path = path.substring(1)
      }
      
      // 构建完整URL
      return `${apiBase}/media/${path}`
    })

    // 原始JSON结果
    const rawResultJson = computed(() => {
      return JSON.stringify(parsedResult.value, null, 2)
    })

    // 检测结果
    const hasDetectionResult = computed(() => {
      return parsedResult.value && parsedResult.value.detection &&
        Array.isArray(parsedResult.value.detection.boxes) &&
        parsedResult.value.detection.boxes.length > 0
    })

    const detectionBoxes = computed(() => {
      if (!hasDetectionResult.value) return []
      return parsedResult.value.detection.boxes
    })

    const detectionSummary = computed(() => {
      if (!hasDetectionResult.value) return []

      const summary = {}
      detectionBoxes.value.forEach(box => {
        if (!summary[box.label]) {
          summary[box.label] = {
            label: box.label,
            count: 0,
            totalConfidence: 0
          }
        }
        summary[box.label].count++
        summary[box.label].totalConfidence += box.confidence
      })

      return Object.values(summary).map(item => ({
        label: item.label,
        count: item.count,
        confidence: item.totalConfidence / item.count
      }))
    })

    // 分类结果
    const hasClassificationResult = computed(() => {
      return parsedResult.value && parsedResult.value.classification &&
        Array.isArray(parsedResult.value.classification.classes) &&
        parsedResult.value.classification.classes.length > 0
    })

    // 分割结果
    const hasSegmentationResult = computed(() => {
      return parsedResult.value && parsedResult.value.segmentation &&
        parsedResult.value.segmentation.image_url
    })

    const segmentationImageUrl = computed(() => {
      if (!hasSegmentationResult.value) return ''
      return parsedResult.value.segmentation.image_url
    })

    const segmentationClasses = computed(() => {
      if (!hasSegmentationResult.value || !parsedResult.value.segmentation.classes) return []
      return parsedResult.value.segmentation.classes
    })

    // 获取检测框样式
    const getBoxStyle = (box) => {
      // 假设box包含x, y, width, height (相对于图像的百分比)
      return {
        left: `${box.x * 100}%`,
        top: `${box.y * 100}%`,
        width: `${box.width * 100}%`,
        height: `${box.height * 100}%`,
        borderColor: getRandomColor(box.label)
      }
    }

    // 为不同类别生成一致的颜色
    const getRandomColor = (label) => {
      const colors = {
        person: '#FF5733',
        car: '#33A8FF',
        dog: '#33FF57',
        cat: '#F033FF',
        bird: '#FFFC33'
      }

      if (colors[label]) return colors[label]

      // 如果没有预定义颜色，则根据标签生成一个
      let hash = 0
      for (let i = 0; i < label.length; i++) {
        hash = label.charCodeAt(i) + ((hash << 5) - hash)
      }

      let color = '#'
      for (let i = 0; i < 3; i++) {
        const value = (hash >> (i * 8)) & 0xFF
        color += ('00' + value.toString(16)).substr(-2)
      }

      return color
    }

    // 初始化分类图表
    const initClassificationChart = () => {
      if (!classificationChart.value || !hasClassificationResult.value) return

      chart = echarts.init(classificationChart.value)
      updateClassificationChart()
    }

    // 更新分类图表
    const updateClassificationChart = () => {
      if (!chart || !hasClassificationResult.value) return

      const classes = parsedResult.value.classification.classes
      const data = classes.map(c => ({
        name: c.label,
        value: c.confidence
      }))

      const option = {
        title: {
          text: '分类置信度',
          left: 'center'
        },
        tooltip: {
          trigger: 'item',
          formatter: '{b}: {c} ({d}%)'
        },
        legend: {
          orient: 'vertical',
          left: 'left',
          data: classes.map(c => c.label)
        },
        series: [
          {
            name: '分类结果',
            type: 'pie',
            radius: '60%',
            center: ['50%', '60%'],
            data: data,
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            },
            label: {
              formatter: '{b}: {d}%'
            }
          }
        ]
      }

      chart.setOption(option)
    }

    // 监听数据变化
    watch(() => props.data, () => {
      if (activeTab.value === 'classification') {
        setTimeout(() => {
          initClassificationChart()
        }, 100)
      }
    }, { deep: true })

    // 监听标签页切换
    watch(() => activeTab.value, (newVal) => {
      if (newVal === 'classification') {
        setTimeout(() => {
          initClassificationChart()
        }, 100)
      }
    })

    // 挂载后初始化图表
    onMounted(() => {
      // 调试代码，输出接收到的数据和解析结果
      console.log('AnalysisResult组件接收到的原始数据:', props.data);
      console.log('解析后的分析结果:', parsedResult.value);

      if (hasClassificationResult.value) {
        initClassificationChart()
      }

      // 响应窗口大小变化
      window.addEventListener('resize', () => {
        if (chart) chart.resize()
      })
    })

    // 格式化置信度
    const formatConfidence = (confidence) => {
      if (confidence === undefined || confidence === null) return '0%';
      return `${(confidence * 100).toFixed(2)}%`;
    };

    return {
      activeTab,
      classificationChart,
      parsedResult,
      rawResultJson,
      hasDetectionResult,
      detectionBoxes,
      detectionSummary,
      hasClassificationResult,
      hasSegmentationResult,
      segmentationImageUrl,
      segmentationClasses,
      getBoxStyle,
      formatConfidence,
      annotatedImageUrl,
      showAnnotatedImage
    }
  }
}
</script>

<style scoped>
.analysis-result {
  width: 100%;
}

.result-tabs {
  width: 100%;
}

.result-content {
  padding: 15px 0;
}

.result-image-container {
  position: relative;
  margin-bottom: 20px;
  width: 100%;
  min-height: 400px;
}

.result-image {
  width: 100%;
  height: 100%;
  min-height: 400px;
  border-radius: 8px;
  overflow: hidden;
}

.result-image :deep(.el-image__inner) {
  width: 100% !important;
  height: 100% !important;
  object-fit: cover;
}

.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: #909399;
}

.detection-box {
  position: absolute;
  border: 2px solid;
  box-sizing: border-box;
  pointer-events: none;
}

.box-label {
  position: absolute;
  top: -20px;
  left: 0;
  background-color: inherit;
  color: white;
  padding: 2px 5px;
  font-size: 12px;
  border-radius: 2px;
  white-space: nowrap;
}

.detection-summary {
  margin-top: 20px;
}

.image-switch {
  margin-bottom: 15px;
  display: flex;
  justify-content: flex-end;
}

.classification-chart {
  height: 300px;
  width: 100%;
}

.segmentation-legend {
  display: flex;
  flex-wrap: wrap;
  margin-top: 15px;
  gap: 10px;
}

.legend-item {
  display: flex;
  align-items: center;
  margin-right: 15px;
}

.color-box {
  width: 15px;
  height: 15px;
  margin-right: 5px;
  border-radius: 3px;
}

.raw-result {
  font-family: monospace;
  font-size: 14px;
}
</style>