<!-- Dashboard.vue -->
<template>
  <div class="dashboard-view">
    <!-- 统计卡片 -->
    <el-row :gutter="20">
      <el-col :span="8" v-for="(stat, index) in stats" :key="index">
        <el-card class="stat-card" :class="stat.color">
          <div class="stat-icon">
            <el-icon>
              <component :is="stat.icon"></component>
            </el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.label }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 趋势图表 -->
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>数据上传趋势</span>
          <el-select v-model="timeRange" placeholder="选择时间范围" size="small">
            <el-option label="最近7天" value="7days" />
            <el-option label="最近30天" value="30days" />
            <el-option label="全部" value="all" />
          </el-select>
        </div>
      </template>
      <div class="chart-container" ref="chartContainer"></div>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import {
  Picture as IconPicture,
  VideoCamera as IconVideo,
  DataAnalysis
} from '@element-plus/icons-vue'
import * as echarts from 'echarts/core'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, TitleComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { useDataStore } from '../store/modules/data'
import { useUserStore } from '../store/modules/user'

// 注册必要的组件
echarts.use([LineChart, GridComponent, TooltipComponent, TitleComponent, LegendComponent, CanvasRenderer])

export default {
  name: 'DashboardView',
  components: {
    IconPicture,
    IconVideo,
    DataAnalysis
  },
  setup() {
    const dataStore = useDataStore()
    const userStore = useUserStore()
    const currentUserId = computed(() => userStore.userInfo?.id || null)
    const isAdmin = computed(() => userStore.userInfo?.isAdmin || false)

    const chartContainer = ref(null)
    const timeRange = ref('7days')
    let chart = null

    // 计算统计数据
    const stats = computed(() => {
      // 过滤出当前用户的数据
      const filteredData = isAdmin.value
        ? dataStore.allData
        : dataStore.getUserData(currentUserId.value)

      return [
        {
          label: '图片数量',
          value: filteredData.filter(p => p.type === 'image').length,
          icon: 'IconPicture',
          color: 'blue'
        },
        {
          label: '视频数量',
          value: filteredData.filter(p => p.type === 'video').length,
          icon: 'IconVideo',
          color: 'green'
        },
        {
          label: '已分析',
          value: filteredData.filter(p => p.analysis_status === 'completed').length,
          icon: 'DataAnalysis',
          color: 'orange'
        }
      ]
    })

    // 初始化图表
    const initChart = () => {
      if (!chartContainer.value) return

      chart = echarts.init(chartContainer.value)
      updateChart()
    }

    // 更新图表数据
    const updateChart = () => {
      if (!chart) return

      const days = timeRange.value === '7days' ? 7 : timeRange.value === '30days' ? 30 : 90

      // 获取上传统计数据
      const uploadStats = dataStore.getUploadStats(days)
      console.log('上传统计数据:', uploadStats);

      // 设置图表选项
      const option = {
        tooltip: {
          trigger: 'axis'
        },
        legend: {
          data: ['图片', '视频']
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: uploadStats.dates.map(date => {
            const d = new Date(date)
            return `${d.getMonth() + 1}/${d.getDate()}`
          })
        },
        yAxis: {
          type: 'value'
        },
        series: [
          {
            name: '图片',
            type: 'line',
            data: uploadStats.images,
            smooth: true,
            lineStyle: {
              color: '#409EFF'
            },
            areaStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                  { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
                  { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
                ]
              }
            }
          },
          {
            name: '视频',
            type: 'line',
            data: uploadStats.videos,
            smooth: true,
            lineStyle: {
              color: '#67C23A'
            },
            areaStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                  { offset: 0, color: 'rgba(103, 194, 58, 0.5)' },
                  { offset: 1, color: 'rgba(103, 194, 58, 0.1)' }
                ]
              }
            }
          }
        ]
      }

      chart.setOption(option)
    }

    // 监听数据变化
    watch(() => [dataStore.allData, timeRange.value], updateChart, { deep: true })

    // 初始化
    onMounted(async () => {
      try {
        console.log('仪表盘初始化，用户信息:', userStore.userInfo);

        // 确保用户信息已加载
        if (!userStore.userInfo) {
          await userStore.getUserInfo();
          console.log('加载用户信息完成:', userStore.userInfo);
        }

        // 根据用户权限加载数据
        console.log('用户角色:', {
          isAdmin: isAdmin.value,
          userId: currentUserId.value
        });

        // 加载数据并同步任务，确保“已分析”统计正确
        await dataStore.loadDataFromApi(isAdmin.value ? null : currentUserId.value);
        await dataStore.loadTasksFromApi(isAdmin.value ? null : currentUserId.value)
        console.log('数据加载完成');

        // 初始化图表
        initChart();
      } catch (error) {
        console.error('仪表盘初始化失败:', error);
      }

      // 响应窗口大小变化
      window.addEventListener('resize', () => {
        if (chart) chart.resize();
      });
    });

    return {
      stats,
      chartContainer,
      timeRange
    }
  }
}
</script>

<style scoped>
.dashboard-view {
  padding: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 15px;
  margin-bottom: 20px;
  border-radius: 8px;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  font-size: 2.5rem;
  margin-right: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 1.8rem;
  font-weight: bold;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 0.9rem;
  color: #606266;
}

.blue {
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.1), rgba(64, 158, 255, 0.2));
  border-left: 4px solid #409EFF;
}

.green {
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.1), rgba(103, 194, 58, 0.2));
  border-left: 4px solid #67C23A;
}

.orange {
  background: linear-gradient(135deg, rgba(230, 162, 60, 0.1), rgba(230, 162, 60, 0.2));
  border-left: 4px solid #E6A23C;
}

.chart-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-container {
  height: 300px;
  width: 100%;
}
</style>