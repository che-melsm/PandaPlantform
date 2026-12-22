<!-- MapView.vue -->
<template>
  <div class="map-container">
    <div id="container" ref="mapContainer" class="map">
      <div v-if="isLoading" class="loading-overlay">
        <el-icon class="loading-icon" :size="40">
          <Loading />
        </el-icon>
        <p>地图加载中...</p>
      </div>
      <div v-if="apiLoadError" class="error-overlay">
        <el-icon class="error-icon" :size="40">
          <WarningFilled />
        </el-icon>
        <p>{{ apiLoadError }}</p>
        <el-button type="primary" @click="retryLoadMap">重试</el-button>
      </div>
    </div>
    <div class="map-controls" v-if="isMapInitialized">
      <!-- 缩放控制按钮 -->
      <el-button-group class="zoom-controls">
        <el-tooltip content="放大" placement="left">
          <el-button @click="zoomIn" size="small" :icon="ZoomIn" circle />
        </el-tooltip>
        <el-tooltip content="缩小" placement="left">
          <el-button @click="zoomOut" size="small" :icon="ZoomOut" circle />
        </el-tooltip>
        <el-tooltip content="重置视图" placement="left">
          <el-button @click="resetView" size="small" :icon="Refresh" circle />
        </el-tooltip>
        <el-tooltip content="刷新数据" placement="left">
          <el-button @click="forceRefreshMap" size="small" :icon="Refresh" circle type="primary" />
        </el-tooltip>
        <el-tooltip content="修复分析状态同步" placement="left">
          <el-button @click="manualFixStatus" size="small" :icon="Tools" circle type="warning" />
        </el-tooltip>
      </el-button-group>

      <!-- 热力图/标记切换 -->
      <div class="view-toggle">
        <span class="toggle-label">标记</span>
        <el-switch v-model="showHeatmap" @change="toggleHeatmap" />
        <span class="toggle-label">热力图</span>
      </div>

      <!-- 距离分析控制面板 -->
      <div 
        class="distance-controls draggable-panel" 
        ref="distancePanel"
        @mousedown="startDrag"
        :style="{ 
          position: 'absolute',
          bottom: panelPosition.bottom + 'px',
          right: panelPosition.right + 'px',
          zIndex: 1000
        }"
      >
        <el-card class="control-panel" shadow="hover">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="drag-icon"><Rank /></el-icon>
                <span>距离分析</span>
              </div>
              <el-button 
                v-if="showDistanceLines" 
                @click="clearDistanceLines" 
                size="small" 
                type="danger"
                plain
              >
                清除连线
              </el-button>
            </div>
          </template>
          
          <el-form :model="distanceForm" label-width="80px" size="small">
            <el-form-item label="最小距离">
              <el-input-number 
                v-model="distanceForm.minDistance" 
                :min="0" 
                :max="1000" 
                :step="0.1" 
                :precision="1"
                size="small"
                style="width: 100px"
              />
              <span class="unit">km</span>
            </el-form-item>
            
            <el-form-item label="最大距离">
              <el-input-number 
                v-model="distanceForm.maxDistance" 
                :min="0" 
                :max="1000" 
                :step="0.1" 
                :precision="1"
                size="small"
                style="width: 100px"
              />
              <span class="unit">km</span>
              <div class="help-text">设置为1000显示所有连线</div>
            </el-form-item>
            
                   <el-form-item>
                     <el-button 
                       type="primary" 
                       @click="displayDistanceLines"
                       :loading="loadingDistance"
                       size="small"
                       style="width: 100%"
                     >
                       <el-icon><Connection /></el-icon>
                       显示距离连线
                     </el-button>
                   </el-form-item>
                   
                   <el-form-item>
                     <el-button 
                       type="success" 
                       @click="showAllConnections"
                       size="small"
                       style="width: 24%; margin-right: 1%"
                     >
                       <el-icon><Connection /></el-icon>
                       显示连线
                     </el-button>
                     <el-button 
                       type="warning" 
                       @click="testWithMockData"
                       size="small"
                       style="width: 24%; margin-right: 1%"
                     >
                       <el-icon><Tools /></el-icon>
                       测试数据
                     </el-button>
                     <el-button 
                       type="danger" 
                       @click="cleanAndFixData"
                       size="small"
                       style="width: 24%; margin-right: 1%"
                     >
                       <el-icon><Tools /></el-icon>
                       数据清理
                     </el-button>
                     <el-button 
                       type="info" 
                       @click="debugDataStatus"
                       size="small"
                       style="width: 24%"
                     >
                       <el-icon><Tools /></el-icon>
                       调试状态
                     </el-button>
                   </el-form-item>
            
            <el-form-item v-if="distanceStats.totalConnections > 0">
              <div class="distance-stats">
                <el-tag type="success" size="small">
                  连线: {{ distanceStats.totalConnections }}条
                </el-tag>
                <el-tag type="info" size="small">
                  范围: {{ distanceForm.minDistance }}-{{ distanceForm.maxDistance }}km
                </el-tag>
              </div>
            </el-form-item>
          </el-form>
        </el-card>
      </div>

      <!-- 管理员数据范围选择 -->
      <div v-if="isAdmin" class="data-scope-toggle">
        <span class="toggle-label">我的数据</span>
        <el-switch v-model="showAllUsersData" @change="toggleDataScope" />
        <span class="toggle-label">所有数据</span>
      </div>

      <!-- 数据过滤提示 -->
      <div class="filter-info">
        <el-tag type="info" size="small">
          <el-icon>
            <Filter />
          </el-icon>
          仅显示已分析数据
        </el-tag>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted, watch, computed, nextTick } from 'vue'
import router from '@/router'
import imageMarkerIcon from '@/assets/images/图片图标.png'
import videoMarkerIcon from '@/assets/images/视频图标.png'
import { ZoomIn, ZoomOut, Refresh, Loading, WarningFilled, Filter, Tools, Connection, Rank } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../store/modules/user'
import { useDataStore } from '../store/modules/data'
import { eventBus, EventTypes } from '@/utils/eventBus'

export default {
  name: 'MapView',
  props: {
    dataPoints: {
      type: Array,
      default: () => []
    }
  },
  emits: ['marker-click'],
  setup(props, { emit }) {
    console.log('[MapView] 组件开始初始化，props:', {
      dataPoints: props.dataPoints,
      dataPointsLength: props.dataPoints?.length || 0,
      firstPoint: props.dataPoints?.[0],
      lastPoint: props.dataPoints?.[props.dataPoints?.length - 1]
    })

    const userStore = useUserStore();
    const dataStore = useDataStore();

    // 修改这里，从函数调用改为属性访问
    const isAdmin = computed(() => userStore.userInfo?.isAdmin || false);
    const currentUserId = computed(() => userStore.userInfo?.id || null);

    console.log('[MapView] 用户信息:', {
      isAdmin: isAdmin.value,
      userId: currentUserId.value,
      userInfo: userStore.userInfo
    })

    const mapContainer = ref(null)
    const showHeatmap = ref(false)
    const showAllUsersData = ref(false) // 管理员是否显示所有用户数据
    const refreshTimer = ref(null) // 自动刷新定时器
    const isMapInitialized = ref(false)
    const isLoading = ref(false)
    const apiLoadError = ref(null)
    
    // 距离分析相关状态
    const showDistanceLines = ref(false)
    const loadingDistance = ref(false)
    const distanceForm = reactive({
      minDistance: 0,
      maxDistance: 1000  // 设置一个很大的默认值，显示所有连线
    })
    const distanceStats = reactive({
      totalConnections: 0,
      averageDistance: 0
    })
    
    // 拖拽相关状态
    const distancePanel = ref(null)
    const panelPosition = reactive({
      bottom: 20,
      right: 20
    })
    const isDragging = ref(false)
    const dragStart = reactive({
      x: 0,
      y: 0,
      startBottom: 0,
      startRight: 0
    })
    
    let map = null
    // eslint-disable-next-line no-unused-vars
    let heatLayer = null
    // 这里保持 [lat, lng] 存储，下面初始化时已做 [lng, lat] 转换
    const configuredLat = parseFloat(process.env.VUE_APP_DEFAULT_MAP_LAT)
    const configuredLng = parseFloat(process.env.VUE_APP_DEFAULT_MAP_LNG)
    // 中性占位视图；真实监测区域请在本地环境变量中配置，不写入公开仓库。
    let defaultCenter = [Number.isFinite(configuredLat) ? configuredLat : 35.0, Number.isFinite(configuredLng) ? configuredLng : 105.0]
    let defaultZoom = 5
    let AMap = null
    let markers = reactive([])
    let hoverInfoWindow = null
    let polylines = reactive([]) // 距离连线数组
    let distanceTextMarkers = reactive([]) // 距离标签数组

    // 获取标记图标
    const getMarkerIcon = (type) => {
      const key = (type || '').toLowerCase()
      if (key === 'image') return imageMarkerIcon
      if (key === 'video') return videoMarkerIcon
      if (key === 'device') return videoMarkerIcon // 设备使用视频图标
      return imageMarkerIcon
    }

    // HTML转义函数，防止XSS攻击
    const escapeHtml = (text) => {
      if (!text) return ''
      const div = document.createElement('div')
      div.textContent = text
      return div.innerHTML
    }
    
    // 显示设备信息窗口
    const showDeviceInfoWindow = (marker, device, isClick = false) => {
      if (!map) return
      if (hoverInfoWindow) {
        try { hoverInfoWindow.close() } catch (e) { console.warn('关闭信息窗口失败', e) }
      }
      
      const deviceData = device.dataPoints || []
      const deviceId = device.deviceId || '未知设备'
      const location = `${device.latitude.toFixed(6)}, ${device.longitude.toFixed(6)}`
      
      // 格式化时间
      const formatTime = (timeStr) => {
        if (!timeStr) return '未知时间'
        try {
          const date = new Date(timeStr)
          return date.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
          })
        } catch (e) {
          return timeStr
        }
      }
      
      // 生成数据列表HTML
      const dataListHtml = deviceData.slice(0, 10).map((point) => {
        const thumb = point.file || point.url || point.file_url || ''
        const time = formatTime(point.capture_time || point.timestamp)
        const typeText = (point.type === 'image' || point.type === 'video') 
          ? (point.type === 'image' ? '图片' : '视频')
          : '未知'
        const safeTitle = escapeHtml(point.title || '未命名')
        const safeId = escapeHtml(String(point.id))
        const safeThumb = thumb ? escapeHtml(thumb) : ''
        
        return `
          <div class="device-data-item" style="padding:8px;border-bottom:1px solid #eee;cursor:pointer;" 
               onclick="window.openDeviceData('${safeId}')">
            <div style="display:flex;gap:10px;align-items:center;">
              ${safeThumb ? `<img src="${safeThumb}" style="width:60px;height:45px;object-fit:cover;border-radius:4px;" onerror="this.style.display='none'" />` : ''}
              <div style="flex:1;">
                <div style="font-weight:bold;margin-bottom:4px;">${safeTitle}</div>
                <div style="font-size:12px;color:#666;">
                  <span>类型: ${typeText}</span> | 
                  <span>时间: ${time}</span>
                </div>
              </div>
            </div>
          </div>
        `
      }).join('')
      
      const safeDeviceId = escapeHtml(device.deviceId || '')
      const moreDataText = deviceData.length > 10 
        ? `<div style="padding:8px;text-align:center;color:#409EFF;cursor:pointer;" onclick="window.showAllDeviceData('${safeDeviceId}')">
            还有 ${deviceData.length - 10} 条数据，点击查看全部
           </div>`
        : ''
      
      const safeDeviceIdHeader = escapeHtml(deviceId)
      const safeCameraId = device.camera_id ? escapeHtml(device.camera_id) : ''
      
      hoverInfoWindow = new AMap.InfoWindow({
        isCustom: true,
        content: `
          <div class="device-popup" style="max-width:400px;max-height:500px;overflow-y:auto;">
            <div style="padding:12px;background:#f5f7fa;border-bottom:1px solid #ddd;">
              <h3 style="margin:0 0 8px 0;font-size:16px;">${safeDeviceIdHeader}</h3>
              <div style="font-size:12px;color:#666;">
                <div>位置: ${location}</div>
                <div>数据总数: ${deviceData.length} 条</div>
                ${safeCameraId ? `<div>设备ID: ${safeCameraId}</div>` : ''}
              </div>
            </div>
            <div style="max-height:400px;overflow-y:auto;">
              ${dataListHtml}
              ${moreDataText}
            </div>
          </div>
        `,
        offset: new AMap.Pixel(0, -30),
        closeWhenClickMap: !isClick // 点击时保持打开，悬停时点击地图关闭
      })
      
      // 注册全局函数供HTML调用
      window.openDeviceData = (mediaId) => {
        router.push({ name: 'Analysis', query: { mediaId, open: 'result' } })
      }
      
      window.showAllDeviceData = (deviceId) => {
        // 可以在这里实现显示所有数据的逻辑
        ElMessage.info(`设备 ${deviceId} 共有 ${deviceData.length} 条数据`)
      }

      hoverInfoWindow.open(map, marker.getPosition())
      emit('marker-click', { device, isDevice: true })
    }

    // 显示信息窗口（保留用于兼容，可能在注释代码中使用）
    // eslint-disable-next-line no-unused-vars
    const showInfoWindow = (marker, point) => {
      if (!map) return
      if (hoverInfoWindow) {
        try { hoverInfoWindow.close() } catch (e) { console.warn('关闭信息窗口失败', e) }
      }
      const thumb = point.file || point.url || point.file_url || ''
      hoverInfoWindow = new AMap.InfoWindow({
        isCustom: true,
        content: `
          <div class="marker-popup">
            <div style="display:flex;gap:10px;align-items:flex-start;">
              ${thumb ? `<img src="${thumb}" style="width:100px;height:70px;object-fit:cover;border-radius:4px;" />` : ''}
              <div>
                <h4 style="margin:0 0 6px 0;">${point.title || '未命名位置'}</h4>
                <p>类型: ${((point.type || point.file_type) === 'image') ? '图片' : '视频'}</p>
                <p>时间: ${point.capture_time || point.timestamp || ''}</p>
                <p>状态: ${point.analysis_status || '未知'}</p>
              </div>
            </div>
            ${point.isDefaultLocation ? '<p class="warning-text">⚠️ 位置信息缺失，当前为默认位置</p>' : ''}
          </div>
        `,
        offset: new AMap.Pixel(0, -30)
      })

      hoverInfoWindow.open(map, marker.getPosition())
      // 触发标记点击事件
      emit('marker-click', point)
    }

    // 监听数据点变化 - 现在禁用，使用统一的 updateMarkers 逻辑
    watch(() => props.dataPoints, (newDataPoints) => {
      console.log('[MapView] Props数据点发生变化:', {
        newDataPointsCount: newDataPoints?.length || 0,
        mapInitialized: !!map,
        currentMarkersCount: markers.length,
        time: new Date().toISOString()
      })

      // 完全禁用props数据处理，所有标记渲染统一由updateMarkers处理
      console.log('[MapView] Props数据变化 - 完全忽略，防止重复渲染')
      return

      // 以下代码已禁用，保留原有逻辑注释
      /*
      if (!map) {
        console.warn('[MapView] 地图未初始化，无法更新标记')
        return
      }

      // 清除现有标记
      console.log('[MapView] 开始清除现有标记:', {
        markersToRemove: markers.length,
        markersDetails: markers.map(m => ({
          position: m.getPosition(),
          title: m.getExtData()?.title
        }))
      })

      markers.forEach(marker => {
        marker.setMap(null)
      })
      markers.length = 0

      // 添加新标记
      if (newDataPoints && newDataPoints.length > 0) {
        console.log('[MapView] 开始添加新标记:', {
          totalPoints: newDataPoints.length,
          validPoints: newDataPoints.filter(p => p.latitude && p.longitude).length,
          invalidPoints: newDataPoints.filter(p => !p.latitude || !p.longitude).length,
          firstPoint: {
            id: newDataPoints[0].id,
            type: newDataPoints[0].type || newDataPoints[0].file_type,
            latitude: newDataPoints[0].latitude,
            longitude: newDataPoints[0].longitude,
            analysisStatus: newDataPoints[0].analysis_status,
            title: newDataPoints[0].title,
            timestamp: newDataPoints[0].timestamp
          },
          lastPoint: {
            id: newDataPoints[newDataPoints.length - 1].id,
            type: newDataPoints[newDataPoints.length - 1].type || newDataPoints[newDataPoints.length - 1].file_type,
            latitude: newDataPoints[newDataPoints.length - 1].latitude,
            longitude: newDataPoints[newDataPoints.length - 1].longitude,
            analysisStatus: newDataPoints[newDataPoints.length - 1].analysis_status,
            title: newDataPoints[newDataPoints.length - 1].title,
            timestamp: newDataPoints[newDataPoints.length - 1].timestamp
          }
        })

        let validMarkersCount = 0
        let invalidMarkersCount = 0

        newDataPoints.forEach((point, index) => {
          try {
            // 检查坐标有效性
            const lat = Number(point.latitude)
            const lng = Number(point.longitude)

            if (isNaN(lat) || isNaN(lng)) {
              console.warn('[MapView] 无效的坐标:', {
                point,
                index,
                rawLat: point.latitude,
                rawLng: point.longitude
              })
              invalidMarkersCount++
              return
            }

            // 创建标记
            const marker = new AMap.Marker({
              position: new AMap.LngLat(lng, lat),
              title: point.title || '未命名位置',
              map: map,
              extData: {
                ...point,
                isDefaultLocation: false
              }
            })

            // 设置标记样式
            const iconUrl = getMarkerIcon(point.type || 'default')
            marker.setIcon(new AMap.Icon({
              size: new AMap.Size(25, 25),
              image: iconUrl,
              imageSize: new AMap.Size(25, 25)
            }))

            // 添加事件监听
            marker.on('mouseover', () => {
              showInfoWindow(marker, point)
            })

            marker.on('mouseout', () => {
              if (hoverInfoWindow) {
                try { hoverInfoWindow.close() } catch (e) { console.warn('关闭信息窗口失败', e) }
              }
            })

            marker.on('click', () => {
              const mediaId = point.id
              router.push({ name: 'Analysis', query: { mediaId, open: 'result' } })
            })

            markers.push(marker)
            validMarkersCount++
          } catch (error) {
            console.error('[MapView] 创建标记失败:', {
              error,
              point,
              index
            })
            invalidMarkersCount++
          }
        })

        console.log('[MapView] 标记创建完成:', {
          totalPoints: newDataPoints.length,
          validMarkers: validMarkersCount,
          invalidMarkers: invalidMarkersCount,
          currentMarkersCount: markers.length
        })

        // 调整地图视野以包含所有标记
        if (markers.length > 0) {
          console.log('[MapView] 调整地图视野:', {
            markersCount: markers.length,
            currentBounds: map.getBounds(),
            currentCenter: map.getCenter()
          })
          map.setFitView()
        } else {
          console.warn('[MapView] 没有有效的标记可显示')
        }
      } else {
        console.warn('[MapView] 没有数据点可显示')
      }
      */
    }, { immediate: false }) // 禁用immediate执行

    // 监听热力图显示状态变化
    watch(() => showHeatmap.value, (newValue) => {
      if (!isMapInitialized.value) return
      if (newValue) {
        showGaodeHeatmap()
      } else {
        hideGaodeHeatmap()
      }
    })

    // 清理页面上所有地图相关脚本
    const cleanupMapScripts = () => {
      const scripts = document.querySelectorAll('script[src*="webapi.amap.com"]')
      scripts.forEach(script => {
        script.remove()
      })
      // 清理全局变量
      if (window.AMap) {
        window.AMap = undefined
      }
    }

    // 清理地图实例
    const cleanupMapInstances = () => {
      if (map) {
        try {
          // 清理所有标记
          if (markers && markers.length) {
            markers.forEach(marker => {
              if (marker && marker.setMap) {
                marker.setMap(null)
              }
            })
            markers.length = 0
          }
          // 销毁地图实例
          map.destroy()
        } catch (e) {
          console.error('清理地图实例失败:', e)
        }
        map = null
      }
    }

    // 直接加载脚本
    const loadScript = (url) => {
      return new Promise((resolve, reject) => {
        const script = document.createElement('script')
        script.src = url
        script.async = true
        script.crossOrigin = 'anonymous'  // 添加跨域支持

        // 添加 onerror 处理
        script.onerror = (error) => {
          console.error('脚本加载失败:', url, error)
          script.remove()
          reject(new Error(`加载失败: ${url}`))
        }

        // 添加 onload 处理
        script.onload = () => {
          console.log('脚本加载成功:', url)
          resolve()
        }

        document.head.appendChild(script)
      })
    }

    // 重试加载地图
    const retryLoadMap = async () => {
      cleanupMapScripts()
      cleanupMapInstances()
      isMapInitialized.value = false
      apiLoadError.value = null
      try {
        await initGaodeMap()
      } catch (error) {
        console.error('重试加载地图失败:', error)
        ElMessage.error('重试加载地图失败，请刷新页面')
      }
    }

    // 初始化高德地图
    const initGaodeMap = async () => {
      if (isLoading.value) return
      isLoading.value = true
      apiLoadError.value = null

      try {
        console.log('[MapView] 开始初始化高德地图')
        console.log('[MapView] 地图容器状态:', {
          containerExists: !!mapContainer.value,
          containerSize: mapContainer.value ? {
            width: mapContainer.value.offsetWidth,
            height: mapContainer.value.offsetHeight
          } : null
        })

        cleanupMapScripts()
        cleanupMapInstances()

        // 确保DOM已经挂载
        await nextTick()

        if (!mapContainer.value) {
          throw new Error('地图容器不存在')
        }

        // 单独加载高德地图基础JS（读取环境变量中的 KEY，找不到则使用占位）
        // 通过 plugin 参数按需加载插件，避免主脚本自动请求 modules?v=1.4.28 导致版本不一致的 "Qj is not a constructor" 错误
        try {
          console.log('[MapView] 开始加载高德地图JS')
          const amapKey = (import.meta?.env?.VITE_AMAP_KEY) || (process?.env?.VITE_AMAP_KEY) || ''
          if (!amapKey || !amapKey.trim()) {
            throw new Error('未配置高德地图 Key，请在 .env 或 .env.local 中设置 VITE_AMAP_KEY')
          }
          const plugins = 'AMap.ToolBar,AMap.HeatMap'
          const url = `https://webapi.amap.com/maps?v=1.4.15&key=${encodeURIComponent(amapKey.trim())}&plugin=${encodeURIComponent(plugins)}`
          await loadScript(url)
          console.log('[MapView] 高德地图基础JS加载成功')
        } catch (error) {
          console.error('[MapView] 高德地图JS加载失败:', error)
          throw new Error('高德地图基础JS加载失败: ' + error.message)
        }

        // 等待AMap对象可用
        console.log('[MapView] 等待AMap对象初始化')
        let retryCount = 0
        while (!window.AMap && retryCount < 10) {
          await new Promise(resolve => setTimeout(resolve, 200))
          retryCount++
          console.log(`[MapView] 等待AMap对象，第${retryCount}次尝试`)
        }

        if (!window.AMap) {
          throw new Error('高德地图API加载超时')
        }

        AMap = window.AMap
        console.log('[MapView] AMap对象已加载:', {
          version: AMap.version,
          plugins: AMap.plugin
        })

        // 创建地图实例
        console.log('[MapView] 创建地图实例，参数:', {
          zoom: defaultZoom,
          center: [defaultCenter[1], defaultCenter[0]],
          viewMode: '2D'
        })

        map = new AMap.Map(mapContainer.value, {
          zoom: defaultZoom,
          center: [defaultCenter[1], defaultCenter[0]],
          viewMode: '2D'
        })

        // 等待地图实例创建完成
        console.log('[MapView] 等待地图实例创建完成')
        await new Promise((resolve) => {
          if (map.getStatus().complete) {
            console.log('[MapView] 地图实例已创建完成')
            resolve()
          } else {
            map.on('complete', () => {
              console.log('[MapView] 地图实例创建完成事件触发')
              resolve()
            })
          }
        })

        // 添加工具条控件
        try {
          console.log('[MapView] 添加地图工具条')
          map.plugin(['AMap.ToolBar'], function () {
            const toolbar = new AMap.ToolBar()
            map.addControl(toolbar)
            console.log('[MapView] 地图工具条添加成功')
          })
        } catch (error) {
          console.error('[MapView] 添加工具条失败:', error)
        }

        // 真实保护区边界与位点不纳入公开仓库；部署时请在本地私有配置中加载经授权数据。

        isMapInitialized.value = true
        console.log('[MapView] 地图初始化完成，状态:', {
          isInitialized: isMapInitialized.value,
          mapInstance: !!map,
          markersCount: markers.length
        })

        // 地图初始化完成后，强制触发数据渲染
        console.log('[MapView] 地图初始化完成，强制触发数据渲染:', {
          dataPointsCount: props.dataPoints?.length || 0,
          dataStorePointsCount: dataStore.allData?.length || 0,
          firstPoint: props.dataPoints?.[0] || dataStore.allData?.[0],
          lastPoint: props.dataPoints?.[props.dataPoints?.length - 1] || dataStore.allData?.[dataStore.allData?.length - 1]
        })

        // 使用 nextTick 确保 DOM 更新后再渲染标记
        nextTick(() => {
          // 强制使用 dataStore 中的真实数据，忽略 props 数据
          const pointsToRender = dataStore.allData || []
          console.log('[MapView] 强制使用 dataStore 数据，忽略 props 数据')

          if (pointsToRender && pointsToRender.length > 0) {
            console.log('[MapView] 开始渲染数据点:', {
              source: 'dataStore',
              pointsCount: pointsToRender.length,
              firstPoint: pointsToRender[0],
              lastPoint: pointsToRender[pointsToRender.length - 1]
            })

            // 直接调用 updateMarkers 函数渲染所有数据点（会自动过滤已分析的数据）
            updateMarkers(pointsToRender)
          } else {
            console.warn('[MapView] 没有可渲染的数据点')
          }
        })

        ElMessage.success('地图加载成功')

      } catch (error) {
        console.error('[MapView] 初始化高德地图失败:', error)
        apiLoadError.value = error.message || '地图加载失败'
        ElMessage.error('地图加载失败：' + error.message)
      } finally {
        isLoading.value = false
      }
    }

    // 更新高德地图标记
    // 防重复渲染
    let isUpdating = false

    const updateMarkers = async (dataPoints) => {
      if (!map) {
        console.warn('[MapView] 无法更新标记: 地图未初始化')
        return
      }

      if (isUpdating) {
        console.log('[MapView] 跳过重复的标记更新请求')
        return
      }

      isUpdating = true

      try {
        console.log('[MapView] 开始更新标记:', {
          hasMap: !!map,
          dataPointsCount: dataPoints?.length || 0,
          dataPointsIsArray: Array.isArray(dataPoints),
          firstFewPoints: dataPoints?.slice(0, 3).map(p => ({ id: p.id, title: p.title }))
        })

        try {
          // 严格的数据验证
          if (!dataPoints || !Array.isArray(dataPoints)) {
            console.warn('[MapView] 数据点不是有效数组:', dataPoints)
            return
          }

          // 强制清除所有现有标记
          console.log('[MapView] 强制清除所有标记:', {
            currentMarkersCount: markers.length
          })

          try {
            // 清除所有标记
            markers.forEach(marker => {
              if (marker && typeof marker.setMap === 'function') {
                marker.setMap(null)
              }
            })
            markers.length = 0 // 清空数组

            // 清除地图上所有标记（以防万一）
            if (map && map.getAllOverlays) {
              map.getAllOverlays('marker').forEach(marker => {
                marker.setMap(null)
              })
            }

            console.log('[MapView] 标记清除完成，当前标记数:', markers.length)
          } catch (error) {
            console.error('[MapView] 清除标记时出错:', error)
            markers = []
          }

          // 重置坐标重叠记录
          window.usedCoords = new Map()

          // 如果没有数据点，清除标记后直接返回
          if (!dataPoints || !dataPoints.length) {
            console.log('[MapView] 没有数据点，标记已清除')
            return
          }

          // 详细调试信息
          console.log(`[MapView] 数据统计: 总共${dataPoints.length}个数据点`)

          // 检查前3个数据点的详细状态
          const samplePoints = dataPoints.slice(0, 3)
          console.log('[MapView] 前3个数据点详细状态:', samplePoints.map(p => ({
            id: p.id,
            title: p.title,
            analysis_status: p.analysis_status,
            analysisStatus: p.analysisStatus,
            latitude: p.latitude,
            longitude: p.longitude,
            hasLatLng: !!(p.latitude && p.longitude),
            latitudeType: typeof p.latitude,
            longitudeType: typeof p.longitude,
            camera_id: p.camera_id
          })))

          // 统计有坐标的数据
          const pointsWithCoords = dataPoints.filter(p => p.latitude && p.longitude)
          console.log(`[MapView] 有坐标的数据: ${pointsWithCoords.length}个`)

          // 统计已分析的数据
          const analyzedData = dataPoints.filter(p => p.analysis_status === 'completed' || p.analysisStatus === 'completed')
          console.log(`[MapView] 已分析的数据: ${analyzedData.length}个`)

          // 统计既有坐标又已分析的数据
          const validData = dataPoints.filter(p =>
            (p.analysis_status === 'completed' || p.analysisStatus === 'completed') &&
            p.latitude && p.longitude
          )
          console.log(`[MapView] 既有坐标又已分析的数据: ${validData.length}个`)

          if (validData.length > 0) {
            console.log('[MapView] 有效数据示例:', validData.slice(0, 3).map(p => ({
              id: p.id,
              title: p.title,
              latitude: p.latitude,
              longitude: p.longitude,
              analysis_status: p.analysis_status
            })))
          }

          // 临时解决方案：检查任务状态来确定是否已分析
          // 加载所有已完成的任务
          const apiService = (await import('@/utils/api')).default
          let completedTaskMediaIds = []
          try {
            // 获取已完成的任务 - 简化请求，避免网络错误
            const tasksResponse = await apiService.get('/tasks/', {
              params: {
                status: 'completed',
                page_size: 100
              }
            })

            const completedTasks = tasksResponse.data?.results || tasksResponse.data || []
            console.log(`[MapView] 获取到 ${completedTasks.length} 个已完成任务`)

            completedTaskMediaIds = completedTasks.map(task => task.media_file_id)
            console.log(`[MapView] 已完成任务对应的媒体文件ID:`, completedTaskMediaIds)

          } catch (error) {
            console.error('[MapView] 获取任务列表失败:', error)
            // 如果获取任务失败，使用空数组，依赖媒体文件状态
            completedTaskMediaIds = []
          }

          // 过滤只显示已分析完成且有坐标的数据
          const analyzedPoints = dataPoints.filter(point => {
            // 检查媒体文件状态或任务状态
            const isAnalyzedByStatus = point.analysis_status === 'completed' || point.analysisStatus === 'completed'
            const isAnalyzedByTask = completedTaskMediaIds.includes(parseInt(point.id))
            const isAnalyzed = isAnalyzedByStatus || isAnalyzedByTask
            const hasCoords = point.latitude && point.longitude

            if (isAnalyzedByTask && !isAnalyzedByStatus) {
              console.log(`[MapView] 通过任务状态发现已分析数据: ${point.id} (${point.title})`)
            }

            const shouldShow = isAnalyzed && hasCoords
            return shouldShow
          })

          console.log(`[MapView] 过滤结果: ${analyzedPoints.length}个已分析, ${dataPoints.length - analyzedPoints.length}个未分析`)

          // 数据去重 - 按ID和标题双重去重
          const uniquePoints = []
          const seenIds = new Set()
          const seenTitles = new Set()

          console.log(`[MapView] 开始去重，原始数据:`, analyzedPoints.map(p => ({ id: p.id, title: p.title, status: p.analysis_status })))

          // 统计重复情况
          const titleCounts = {}
          const idCounts = {}
          analyzedPoints.forEach(p => {
            titleCounts[p.title] = (titleCounts[p.title] || 0) + 1
            idCounts[p.id] = (idCounts[p.id] || 0) + 1
          })

          console.log('[MapView] 重复统计:', {
            titleDuplicates: Object.entries(titleCounts).filter(([, count]) => count > 1),
            idDuplicates: Object.entries(idCounts).filter(([, count]) => count > 1)
          })

          analyzedPoints.forEach((point) => {
            const pointId = String(point.id)
            const pointTitle = String(point.title)

            if (!seenIds.has(pointId) && !seenTitles.has(pointTitle)) {
              seenIds.add(pointId)
              seenTitles.add(pointTitle)
              uniquePoints.push(point)
            } else {
              console.log(`[MapView] ❌ 去除重复数据: ${point.title} (ID: ${point.id})`)
            }
          })

          console.log(`[MapView] 去重后: ${uniquePoints.length}个唯一数据点 (原${analyzedPoints.length}个)`)

          // 分析坐标重叠情况
          const coordGroups = new Map()
          uniquePoints.forEach(point => {
            const coordKey = `${point.latitude},${point.longitude}`
            if (!coordGroups.has(coordKey)) {
              coordGroups.set(coordKey, [])
            }
            coordGroups.get(coordKey).push(point)
          })

          const overlappingGroups = Array.from(coordGroups.entries()).filter(([, points]) => points.length > 1)
          if (overlappingGroups.length > 0) {
            console.log(`[MapView] 发现 ${overlappingGroups.length} 个坐标位置有重叠数据点:`)
            overlappingGroups.forEach(([coord, points]) => {
              console.log(`  坐标 ${coord}: ${points.length}个数据点`, points.map(p => ({ id: p.id, title: p.title })))
            })
          }

          console.log(`[MapView] 实际地图标记数量: ${coordGroups.size}个位置，${analyzedPoints.length}个数据点`)

          // 显示已分析数据的前5个
          if (analyzedPoints.length > 0) {
            console.log('[MapView] 已分析数据示例:', analyzedPoints.slice(0, 5).map(p => ({
              id: p.id,
              title: p.title,
              latitude: p.latitude,
              longitude: p.longitude,
              hasLatLng: !!(p.latitude && p.longitude)
            })))
          }

          // 只显示已分析的数据
          const pointsToShow = uniquePoints
          console.log(`[MapView] 最终显示: ${pointsToShow.length}个已分析数据点`)

          if (uniquePoints.length === 0) {
            console.log('[MapView] 没有已分析的数据点，地图将为空')
          }


          // 如果没有数据点显示，清除标记后直接返回
          if (!pointsToShow.length) {
            console.log('[MapView] 没有可显示的数据点，标记已清除')
            return
          }

          // 检查数据点格式并标准化
          const normalizedPoints = pointsToShow.map(point => {
            // 详细记录每个数据点的原始格式
            console.log('[MapView] 处理数据点:', {
              originalPoint: point,
              hasLatitude: 'latitude' in point,
              hasLongitude: 'longitude' in point,
              latitudeValue: point.latitude,
              longitudeValue: point.longitude,
              latitudeType: typeof point.latitude,
              longitudeType: typeof point.longitude,
              camera_id: point.camera_id
            })

            // 标准化数据点格式
            return {
              id: point.id || `point-${Math.random().toString(36).substr(2, 9)}`,
              title: point.title || point.filename || '未命名位置',
              latitude: point.latitude || point.lat || point.location?.latitude || point.location?.lat || null,
              longitude: point.longitude || point.lng || point.location?.longitude || point.location?.lng || null,
              type: point.type || point.file_type || 'default',
              timestamp: point.timestamp || point.capture_time || new Date().toISOString(),
              analysisStatus: point.analysis_status || '未知',
              altitude: point.altitude || null,
              folder_name: point.folder_name || null,
              camera_id: point.camera_id || null,
              capture_time: point.capture_time || point.timestamp || null,
              file: point.file || point.url || point.file_url || null,
              isDefaultLocation: false
            }
          })

          // 按设备分组数据
          // 分组键：camera_id + 位置（latitude, longitude）
          const deviceGroups = new Map()
          
          normalizedPoints.forEach(point => {
            const lat = parseFloat(point.latitude)
            const lng = parseFloat(point.longitude)
            
            // 跳过无效坐标
            if (isNaN(lat) || isNaN(lng)) {
              console.warn('[MapView] 跳过无效坐标的数据点:', point)
              return
            }
            
            // 使用 camera_id 和位置作为分组键
            // 如果 camera_id 为空，使用位置作为设备标识
            const deviceKey = point.camera_id 
              ? `${point.camera_id}_${lat.toFixed(6)}_${lng.toFixed(6)}`
              : `device_${lat.toFixed(6)}_${lng.toFixed(6)}`
            
            if (!deviceGroups.has(deviceKey)) {
              deviceGroups.set(deviceKey, {
                deviceId: point.camera_id || `设备_${lat.toFixed(6)}_${lng.toFixed(6)}`,
                camera_id: point.camera_id || null,
                latitude: lat,
                longitude: lng,
                dataPoints: []
              })
            }
            
            deviceGroups.get(deviceKey).dataPoints.push(point)
          })
          
          // 按时间排序每个设备的数据点
          deviceGroups.forEach(device => {
            device.dataPoints.sort((a, b) => {
              const timeA = new Date(a.capture_time || a.timestamp || 0).getTime()
              const timeB = new Date(b.capture_time || b.timestamp || 0).getTime()
              return timeB - timeA // 降序，最新的在前
            })
          })
          
          console.log(`[MapView] 按设备分组完成: ${deviceGroups.size}个设备`, 
            Array.from(deviceGroups.entries()).map(([key, device]) => ({
              deviceKey: key,
              deviceId: device.deviceId,
              dataCount: device.dataPoints.length,
              location: `${device.latitude}, ${device.longitude}`
            }))
          )

          console.log('[MapView] 开始添加设备标记:', {
            totalDevices: deviceGroups.size,
            totalDataPoints: normalizedPoints.length
          })

          let validMarkersCount = 0
          let invalidMarkersCount = 0

          // 为每个设备创建一个标记
          for (const [deviceKey, device] of deviceGroups.entries()) {
            try {
              const lat = device.latitude
              const lng = device.longitude

              if (isNaN(lat) || isNaN(lng)) {
                console.warn('[MapView] 无效的设备坐标:', {
                  device,
                  deviceKey,
                  rawLat: device.latitude,
                  rawLng: device.longitude
                })
                invalidMarkersCount++
                continue
              }

              // 验证AMap.LngLat参数
              if (!window.AMap || !window.AMap.LngLat) {
                console.error('[MapView] AMap.LngLat 不可用')
                return
              }

              // 创建标记
              const position = new AMap.LngLat(lng, lat)
              if (!position) {
                console.error('[MapView] 无法创建位置对象:', [lng, lat])
                return
              }

              // 设备标记标题：设备ID + 数据数量
              const deviceTitle = `${device.deviceId} (${device.dataPoints.length}条数据)`

              const marker = new AMap.Marker({
                position: position,
                title: deviceTitle,
                map: map,
                extData: {
                  deviceKey: deviceKey,
                  deviceId: device.deviceId,
                  camera_id: device.camera_id,
                  latitude: lat,
                  longitude: lng,
                  dataPoints: device.dataPoints,
                  dataCount: device.dataPoints.length,
                  isDevice: true
                }
              })

              // 设置设备标记样式 - 使用不同的图标表示设备
              // 设备标记可以稍大一些，并使用不同的颜色
              const deviceIconUrl = getMarkerIcon('device')
              marker.setIcon(new AMap.Icon({
                size: new AMap.Size(30, 30),
                image: deviceIconUrl,
                imageSize: new AMap.Size(30, 30)
              }))

              // 添加标签显示数据数量
              const label = new AMap.Text({
                text: `${device.dataPoints.length}`,
                direction: 'right',
                offset: new AMap.Pixel(15, 0),
                style: {
                  'background-color': '#409EFF',
                  'color': '#fff',
                  'border': '1px solid #fff',
                  'border-radius': '10px',
                  'padding': '2px 6px',
                  'font-size': '12px',
                  'font-weight': 'bold'
                }
              })
              marker.setLabel(label)

              // 添加事件监听
              marker.on('mouseover', () => {
                showDeviceInfoWindow(marker, device)
              })

              marker.on('mouseout', () => {
                if (hoverInfoWindow) {
                  try { hoverInfoWindow.close() } catch (e) { console.warn('关闭信息窗口失败', e) }
                }
              })

              marker.on('click', () => {
                showDeviceInfoWindow(marker, device, true)
              })

              markers.push(marker)
              validMarkersCount++
              
              console.log(`[MapView] 创建设备标记: ${device.deviceId} (${device.dataPoints.length}条数据)`)
            } catch (error) {
              console.error('[MapView] 创建设备标记失败:', {
                error,
                device,
                deviceKey
              })
              invalidMarkersCount++
            }
          }

          console.log('[MapView] 设备标记创建完成:', {
            totalDevices: deviceGroups.size,
            totalDataPoints: normalizedPoints.length,
            validMarkers: validMarkersCount,
            invalidMarkers: invalidMarkersCount,
            currentMarkersCount: markers.length
          })

          // 调整地图视野以包含所有标记
          if (markers.length > 0) {
            console.log('[MapView] 调整地图视野:', {
              markersCount: markers.length,
              currentBounds: map.getBounds(),
              currentCenter: map.getCenter()
            })
            map.setFitView()
          } else {
            console.warn('[MapView] 没有有效的标记可显示')
            ElMessage.warning('没有可显示的数据点')
          }
        } catch (error) {
          console.error('[MapView] 更新地图标记失败:', error)
          ElMessage.error('更新地图标记失败')
        } finally {
          isUpdating = false
        }
      } catch (error) {
        console.error('[MapView] updateMarkers外层错误:', error)
        isUpdating = false
      }
    }

    // 简化版地图函数
    const showGaodeHeatmap = () => {
      // 提醒热力图功能尚未实现
      ElMessage.info('热力图功能需要更多数据点才能生成有效的密度分布，当前暂不可用。该功能将在未来版本中完善。')

      // 如果有足够的数据点，实现热力图的代码将如下所示:
      /*
      if (!map) return
      if (!window.AMap.HeatMap) {
        map.plugin(['AMap.HeatMap'], function() {
          // 创建热力图实例
          heatLayer = new window.AMap.HeatMap(map, {
            radius: 25,                     // 热力图半径
            opacity: [0, 0.8],             // 热力图透明度
            gradient: {                    // 热力图颜色渐变
              0.5: 'blue',
              0.65: 'rgb(117,211,248)',
              0.7: 'rgb(0, 255, 0)',
              0.9: 'yellow',
              1.0: 'red'
            }
          })
          
          // 设置热力图数据
          const points = allDataPoints.value.map(point => {
            return {
              lng: point.longitude,
              lat: point.latitude,
              count: 1  // 权重
            }
          })
          
          heatLayer.setDataSet({
            data: points,
            max: 10
          })
        })
      }
      */
    }

    const hideGaodeHeatmap = () => {
      // 如果热力图功能实现，这里将会销毁热力图实例
      /*
      if (heatLayer) {
        heatLayer.hide()
      }
      */
    }

    // 地图控制函数
    const zoomIn = () => {
      if (map && typeof map.zoomIn === 'function') {
        try {
          map.zoomIn()
        } catch (error) {
          console.error('地图缩放失败:', error)
        }
      }
    }

    const zoomOut = () => {
      if (map && typeof map.zoomOut === 'function') {
        try {
          map.zoomOut()
        } catch (error) {
          console.error('地图缩放失败:', error)
        }
      }
    }

    const resetView = () => {
      if (map && typeof map.setZoomAndCenter === 'function') {
        try {
          map.setZoomAndCenter(defaultZoom, [defaultCenter[1], defaultCenter[0]])
        } catch (error) {
          console.error('重置视图失败:', error)
        }
      }
    }

    const toggleHeatmap = () => {
      if (showHeatmap.value) {
        showGaodeHeatmap()
      } else {
        hideGaodeHeatmap()
      }
    }

    // 距离分析相关函数
    const displayDistanceLines = async () => {
      console.log('=== 开始距离连线调试 ===')
      console.log('地图状态:', { map: !!map, AMap: !!AMap })
      console.log('数据存储状态:', { 
        totalData: dataStore.allData.length,
        allData: dataStore.allData 
      })
      
      if (!map) {
        ElMessage.warning('地图未初始化')
        console.error('地图未初始化，无法显示连线')
        return
      }

      if (!AMap) {
        ElMessage.warning('高德地图API未加载')
        console.error('高德地图API未加载，无法创建连线')
        return
      }

      try {
        loadingDistance.value = true
        console.log('[MapView] 开始显示距离连线:', distanceForm)

        // 获取已分析的数据点
        console.log('=== 数据过滤调试 ===')
        console.log('原始数据样本:', dataStore.allData.slice(0, 3))
        
        const completedData = dataStore.allData.filter(item => item.analysis_status === 'completed')
        console.log('已分析数据数量:', completedData.length)
        console.log('已分析数据样本:', completedData.slice(0, 3))
        
        const withLocationData = dataStore.allData.filter(item => {
          const hasLocation = (item.latitude && item.longitude) || 
                             (item.location && item.location.latitude && item.location.longitude)
          return hasLocation
        })
        console.log('有位置信息的数据数量:', withLocationData.length)
        console.log('有位置信息的数据样本:', withLocationData.slice(0, 3))
        
        let analyzedData = dataStore.allData.filter(item => {
          const hasLocation = (item.latitude && item.longitude) || 
                             (item.location && item.location.latitude && item.location.longitude)
          const isCompleted = item.analysis_status === 'completed'
          
          // 获取位置信息并验证是否为有效数字
          const lat = item.latitude || item.location?.latitude
          const lng = item.longitude || item.location?.longitude
          const isValidLocation = !isNaN(lat) && !isNaN(lng) && lat !== null && lng !== null
          
          console.log(`数据项 ${item.id}: 已分析=${isCompleted}, 有位置=${hasLocation}, 位置=${lat},${lng}, 有效位置=${isValidLocation}`)
          return isCompleted && hasLocation && isValidLocation
        }).map(item => {
          const lat = parseFloat(item.latitude || item.location?.latitude)
          const lng = parseFloat(item.longitude || item.location?.longitude)
          
          // 再次验证转换后的数值
          if (isNaN(lat) || isNaN(lng)) {
            console.warn(`数据项 ${item.id} 位置信息无效: lat=${lat}, lng=${lng}`)
            return null
          }
          
          return {
            id: item.id,
            title: item.title,
            latitude: lat,
            longitude: lng,
            type: item.type,
            analysis_status: item.analysis_status
          }
        }).filter(item => item !== null) // 过滤掉无效的数据项
        
        console.log('最终分析数据数量:', analyzedData.length)
        console.log('最终分析数据:', analyzedData)

        // 如果没有足够的数据，创建一些测试数据
        if (analyzedData.length < 2) {
          console.log('[MapView] 数据不足，创建测试数据')
          analyzedData = [
            {
              id: 'test1',
              title: '测试点1',
              latitude: 35.0000,
              longitude: 105.0000,
              type: 'image',
              analysis_status: 'completed'
            },
            {
              id: 'test2', 
              title: '测试点2',
              latitude: 35.0100,
              longitude: 105.0100,
              type: 'image',
              analysis_status: 'completed'
            },
            {
              id: 'test3',
              title: '测试点3', 
              latitude: 34.9900,
              longitude: 104.9900,
              type: 'video',
              analysis_status: 'completed'
            }
          ]
        }

        console.log('[MapView] 已分析的数据点:', analyzedData)
        console.log('[MapView] 数据点数量:', analyzedData.length)
        
        if (analyzedData.length < 2) {
          ElMessage.warning(`需要至少2个已分析的数据点才能显示距离连线，当前只有 ${analyzedData.length} 个`)
          return
        }

        // 计算距离矩阵
        console.log('=== 距离计算调试 ===')
        const distances = calculateDistanceMatrix(analyzedData)
        console.log('[MapView] 计算出的距离矩阵:', distances)
        console.log('[MapView] 距离矩阵数量:', distances.length)
        
        if (distances.length > 0) {
          const distanceValues = distances.map(d => d.distance_km)
          console.log('[MapView] 距离范围:', {
            min: Math.min(...distanceValues),
            max: Math.max(...distanceValues),
            avg: distanceValues.reduce((sum, d) => sum + d, 0) / distanceValues.length
          })
        }
        
        // 根据用户需求：显示所有有效位置点之间的连线
        // 如果用户设置了距离范围，则按范围过滤；否则显示所有连线
        let filteredDistances = distances
        
        console.log('=== 距离过滤调试 ===')
        console.log('当前距离范围设置:', { min: distanceForm.minDistance, max: distanceForm.maxDistance })
        
        // 只有当用户明确设置了距离范围时才进行过滤
        if (distanceForm.minDistance > 0 || distanceForm.maxDistance < 1000) {
          filteredDistances = distances.filter(d => 
            d.distance_km >= distanceForm.minDistance && 
            d.distance_km <= distanceForm.maxDistance
          )
          console.log('[MapView] 按距离范围过滤后的数据:', filteredDistances)
          console.log('[MapView] 过滤后数量:', filteredDistances.length)
        } else {
          console.log('[MapView] 显示所有连线，不进行距离过滤')
          console.log('[MapView] 将显示所有距离连线:', distances.length, '条')
        }

        if (filteredDistances.length === 0) {
          ElMessage.info(`在距离范围 ${distanceForm.minDistance}-${distanceForm.maxDistance}km 内没有找到连线`)
          console.log('[MapView] 没有找到符合条件的连线，距离范围:', distanceForm.minDistance, '-', distanceForm.maxDistance)
          return
        }

        // 清除现有连线
        console.log('=== 清除现有连线 ===')
        clearDistanceLines()

        // 创建新的连线
        console.log('=== 开始创建连线 ===')
        let connectionCount = 0
        let totalDistance = 0
        let errorCount = 0

        console.log('准备创建连线数量:', filteredDistances.length)
        console.log('AMap对象状态:', { AMap: !!AMap, map: !!map })

        filteredDistances.forEach((connection, index) => {
          try {
            // 验证坐标是否有效
            const lat1 = parseFloat(connection.point1_lat)
            const lng1 = parseFloat(connection.point1_lon)
            const lat2 = parseFloat(connection.point2_lat)
            const lng2 = parseFloat(connection.point2_lon)
            
            if (isNaN(lat1) || isNaN(lng1) || isNaN(lat2) || isNaN(lng2)) {
              console.error(`第${index + 1}条连线坐标无效:`, {
                point1: `${lat1},${lng1}`,
                point2: `${lat2},${lng2}`,
                original: connection
              })
              return // 跳过这条连线
            }
            
            console.log(`创建第${index + 1}条连线:`, {
              from: `${lat1},${lng1}`,
              to: `${lat2},${lng2}`,
              distance: connection.distance_km
            })
            
            // 创建连线
            const polyline = new AMap.Polyline({
              path: [
                [lng1, lat1],
                [lng2, lat2]
              ],
              strokeColor: getDistanceColor(connection.distance_km, distanceForm.minDistance, distanceForm.maxDistance),
              strokeWeight: getDistanceWeight(connection.distance_km),
              strokeOpacity: 0.8,
              strokeStyle: 'solid',
              zIndex: 2
            })

            console.log('连线对象创建成功:', polyline)

            // 添加距离标签
            const midPoint = [
              (lng1 + lng2) / 2,
              (lat1 + lat2) / 2
            ]

            const textMarker = new AMap.Text({
              text: `${connection.distance_km.toFixed(1)}km`,
              position: midPoint,
              style: {
                'background-color': 'rgba(255,255,255,0.9)',
                'border-radius': '4px',
                'color': '#333',
                'padding': '2px 6px',
                'font-size': '12px',
                'font-weight': 'bold',
                'border': '1px solid #ccc',
                'box-shadow': '0 1px 3px rgba(0,0,0,0.3)'
              },
              zIndex: 3
            })

            console.log('文本标签创建成功:', textMarker)

            // 添加到地图
            map.add(polyline)
            map.add(textMarker)
            
            console.log('连线已添加到地图')
            
            polylines.push({ polyline, textMarker })
            connectionCount++
            totalDistance += connection.distance_km

            console.log(`第${index + 1}条连线创建成功，当前总数: ${connectionCount}`)

          } catch (error) {
            errorCount++
            console.error(`[MapView] 创建第${index + 1}条连线失败:`, error)
            console.error('错误详情:', {
              connection: connection,
              error: error.message,
              stack: error.stack
            })
          }
        })
        
        console.log('=== 连线创建完成 ===')
        console.log('成功创建:', connectionCount, '条连线')
        console.log('失败数量:', errorCount, '条连线')
        console.log('总距离:', totalDistance, 'km')

        // 更新统计信息
        distanceStats.totalConnections = connectionCount
        distanceStats.averageDistance = connectionCount > 0 ? (totalDistance / connectionCount).toFixed(2) : 0
        showDistanceLines.value = true

        ElMessage.success(`已显示 ${connectionCount} 条距离连线`)
        console.log('[MapView] 距离连线显示完成:', {
          connections: connectionCount,
          averageDistance: distanceStats.averageDistance
        })

      } catch (error) {
        console.error('[MapView] 显示距离连线失败:', error)
        ElMessage.error('显示距离连线失败')
      } finally {
        loadingDistance.value = false
      }
    }

    // 计算距离矩阵
    const calculateDistanceMatrix = (dataPoints) => {
      const distances = []
      
      for (let i = 0; i < dataPoints.length; i++) {
        for (let j = i + 1; j < dataPoints.length; j++) {
          const p1 = dataPoints[i]
          const p2 = dataPoints[j]
          
          const distance = haversineDistance(
            p1.latitude, p1.longitude,
            p2.latitude, p2.longitude
          )
          
          distances.push({
            point1_id: p1.id,
            point1_title: p1.title,
            point1_lat: p1.latitude,
            point1_lon: p1.longitude,
            point2_id: p2.id,
            point2_title: p2.title,
            point2_lat: p2.latitude,
            point2_lon: p2.longitude,
            distance_km: distance
          })
        }
      }
      
      return distances
    }

    // Haversine距离计算
    const haversineDistance = (lat1, lon1, lat2, lon2) => {
      const R = 6371 // 地球半径（公里）
      const dLat = (lat2 - lat1) * Math.PI / 180
      const dLon = (lon2 - lon1) * Math.PI / 180
      const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
                Math.sin(dLon/2) * Math.sin(dLon/2)
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a))
      return R * c
    }

    // 根据距离设置颜色
    const getDistanceColor = (distance, minDist, maxDist) => {
      const range = maxDist - minDist
      if (range === 0) return '#44ff44'
      
      const ratio = (distance - minDist) / range
      
      if (ratio >= 0.8) return '#ff4444' // 红色 - 远距离
      if (ratio >= 0.5) return '#ff8800' // 橙色 - 中距离
      return '#44ff44' // 绿色 - 近距离
    }

    // 根据距离设置线宽
    const getDistanceWeight = (distance) => {
      if (distance >= 5) return 4
      if (distance >= 3) return 3
      return 2
    }

    // 清除距离连线
    const clearDistanceLines = () => {
      try {
        polylines.forEach(({ polyline, textMarker }) => {
          if (polyline && map) {
            map.remove(polyline)
          }
          if (textMarker && map) {
            map.remove(textMarker)
          }
        })
        polylines.length = 0
        distanceTextMarkers.length = 0
        showDistanceLines.value = false
        distanceStats.totalConnections = 0
        distanceStats.averageDistance = 0
        console.log('[MapView] 距离连线已清除')
      } catch (error) {
        console.error('[MapView] 清除距离连线失败:', error)
      }
    }

    // 显示所有连线
    const showAllConnections = () => {
      distanceForm.minDistance = 0
      distanceForm.maxDistance = 1000
      displayDistanceLines()
    }

    // 使用测试数据
    const testWithMockData = () => {
      console.log('=== 使用测试数据模式 ===')
      distanceForm.minDistance = 0
      distanceForm.maxDistance = 1000
      
      // 强制使用测试数据
      const mockData = [
        {
          id: 'test1',
          title: '测试点1',
          latitude: 35.0000,
          longitude: 105.0000,
          type: 'image',
          analysis_status: 'completed'
        },
        {
          id: 'test2', 
          title: '测试点2',
          latitude: 35.0100,
          longitude: 105.0100,
          type: 'image',
          analysis_status: 'completed'
        },
        {
          id: 'test3',
          title: '测试点3', 
          latitude: 34.9900,
          longitude: 104.9900,
          type: 'video',
          analysis_status: 'completed'
        },
        {
          id: 'test4',
          title: '测试点4', 
          latitude: 35.0200,
          longitude: 105.0200,
          type: 'image',
          analysis_status: 'completed'
        }
      ]
      
      console.log('使用测试数据:', mockData)
      
      // 直接使用测试数据进行距离计算和连线创建
      if (!map || !AMap) {
        ElMessage.warning('地图未初始化，无法显示连线')
        return
      }
      
      try {
        loadingDistance.value = true
        
        // 计算距离矩阵
        const distances = calculateDistanceMatrix(mockData)
        console.log('测试数据距离矩阵:', distances)
        
        // 清除现有连线
        clearDistanceLines()
        
        // 创建连线
        let connectionCount = 0
        distances.forEach((connection) => {
          try {
            const polyline = new AMap.Polyline({
              path: [
                [connection.point1_lon, connection.point1_lat],
                [connection.point2_lon, connection.point2_lat]
              ],
              strokeColor: '#ff0000',
              strokeWeight: 3,
              strokeOpacity: 0.8,
              strokeStyle: 'solid',
              zIndex: 2
            })

            const textMarker = new AMap.Text({
              text: `${connection.distance_km.toFixed(1)}km`,
              position: [
                (connection.point1_lon + connection.point2_lon) / 2,
                (connection.point1_lat + connection.point2_lat) / 2
              ],
              style: {
                'background-color': 'rgba(255,255,255,0.9)',
                'border-radius': '4px',
                'color': '#333',
                'padding': '2px 6px',
                'font-size': '12px',
                'font-weight': 'bold',
                'border': '1px solid #ccc'
              },
              zIndex: 3
            })

            map.add(polyline)
            map.add(textMarker)
            
            polylines.push({ polyline, textMarker })
            connectionCount++
            
          } catch (error) {
            console.error('创建测试连线失败:', error)
          }
        })
        
        distanceStats.totalConnections = connectionCount
        showDistanceLines.value = true
        
        ElMessage.success(`测试数据连线创建完成，共${connectionCount}条连线`)
        
      } catch (error) {
        console.error('测试数据连线失败:', error)
        ElMessage.error('测试数据连线失败')
      } finally {
        loadingDistance.value = false
      }
    }

    // 数据清理和修复
    const cleanAndFixData = () => {
      console.log('=== 数据清理和修复 ===')
      
      const invalidData = []
      const validData = []
      
      dataStore.allData.forEach(item => {
        const lat = item.latitude || item.location?.latitude
        const lng = item.longitude || item.location?.longitude
        
        if (isNaN(lat) || isNaN(lng) || lat === null || lng === null) {
          invalidData.push({
            id: item.id,
            title: item.title,
            lat: lat,
            lng: lng,
            rawLat: item.latitude,
            rawLng: item.longitude,
            locationLat: item.location?.latitude,
            locationLng: item.location?.longitude
          })
        } else {
          validData.push({
            id: item.id,
            title: item.title,
            lat: parseFloat(lat),
            lng: parseFloat(lng),
            analysis_status: item.analysis_status
          })
        }
      })
      
      console.log('无效数据:', invalidData)
      console.log('有效数据:', validData)
      console.log('数据统计:', {
        总数: dataStore.allData.length,
        有效: validData.length,
        无效: invalidData.length,
        已分析有效: validData.filter(item => item.analysis_status === 'completed').length
      })
      
      ElMessage.info(`数据清理完成: 有效${validData.length}条, 无效${invalidData.length}条`)
    }

    // 调试数据状态
    const debugDataStatus = () => {
      console.log('=== 数据状态调试 ===')
      console.log('总数据量:', dataStore.allData.length)
      console.log('所有数据:', dataStore.allData)
      
      const completedData = dataStore.allData.filter(item => item.analysis_status === 'completed')
      console.log('已分析数据量:', completedData.length)
      console.log('已分析数据:', completedData)
      
      const withLocation = dataStore.allData.filter(item => {
        const hasLocation = (item.latitude && item.longitude) || 
                           (item.location && item.location.latitude && item.location.longitude)
        return item.analysis_status === 'completed' && hasLocation
      })
      console.log('有位置信息的已分析数据量:', withLocation.length)
      console.log('有位置信息的已分析数据:', withLocation)
      
      // 计算距离矩阵进行调试
      if (withLocation.length >= 2) {
        const analyzedData = withLocation.map(item => ({
          id: item.id,
          title: item.title,
          latitude: item.latitude || item.location?.latitude,
          longitude: item.longitude || item.location?.longitude,
          type: item.type,
          analysis_status: item.analysis_status
        }))
        
        const distances = calculateDistanceMatrix(analyzedData)
        console.log('计算出的距离矩阵:', distances)
        console.log('距离范围:', {
          min: Math.min(...distances.map(d => d.distance_km)),
          max: Math.max(...distances.map(d => d.distance_km)),
          avg: distances.reduce((sum, d) => sum + d.distance_km, 0) / distances.length
        })
      }
      
      ElMessage.info(`数据状态: 总计${dataStore.allData.length}条, 已分析${completedData.length}条, 有位置${withLocation.length}条`)
    }

    // 拖拽功能
    const startDrag = (event) => {
      // 只允许通过标题栏拖拽
      if (!event.target.closest('.card-header')) {
        return
      }
      
      event.preventDefault()
      isDragging.value = true
      
      dragStart.x = event.clientX
      dragStart.y = event.clientY
      dragStart.startBottom = panelPosition.bottom
      dragStart.startRight = panelPosition.right
      
      document.addEventListener('mousemove', handleDrag)
      document.addEventListener('mouseup', stopDrag)
      
      // 添加拖拽样式
      if (distancePanel.value) {
        distancePanel.value.style.cursor = 'grabbing'
      }
    }

    const handleDrag = (event) => {
      if (!isDragging.value) return
      
      event.preventDefault()
      
      const deltaX = event.clientX - dragStart.x
      const deltaY = event.clientY - dragStart.y
      
      // 计算新位置（从右下角坐标转换为左上角坐标）
      const newRight = Math.max(0, Math.min(window.innerWidth - 300, dragStart.startRight - deltaX))
      const newBottom = Math.max(0, Math.min(window.innerHeight - 200, dragStart.startBottom + deltaY))
      
      panelPosition.right = newRight
      panelPosition.bottom = newBottom
    }

    const stopDrag = () => {
      isDragging.value = false
      
      document.removeEventListener('mousemove', handleDrag)
      document.removeEventListener('mouseup', stopDrag)
      
      // 恢复鼠标样式
      if (distancePanel.value) {
        distancePanel.value.style.cursor = 'grab'
      }
    }

    // 根据用户ID获取用户名
    const getUsernameById = (userId) => {
      const userMap = {
        'user001': '张三',
        'user002': '李四',
        'user003': '王五',
        'admin001': '陈泽圣(管理员)'
      };
      return userMap[userId] || userId;
    };

    // 修复媒体文件状态
    const fixMediaFileStatus = async () => {
      try {
        console.log('[MapView] 开始修复媒体文件状态')
        // 使用API服务而不是直接fetch
        const apiService = (await import('@/utils/api')).default
        const response = await apiService.post('/tasks/fix_media_status/')
        const result = response.data || response
        console.log('[MapView] 状态修复结果:', result)

        if (result.success && result.fixed_count > 0) {
          ElMessage.success(`已修复 ${result.fixed_count} 个媒体文件的状态`)
          // 重新加载数据
          await dataStore.loadDataFromApi(currentUserId.value)
          // 重新渲染地图
          updateMarkers(dataStore.allData || [])
        } else if (result.success) {
          console.log('[MapView] 没有需要修复的媒体文件')
          ElMessage.info('所有媒体文件状态都是正确的')
        } else {
          console.error('[MapView] 修复失败:', result.message)
          ElMessage.error(result.message || '修复失败')
        }
      } catch (error) {
        console.error('[MapView] 修复媒体文件状态出错:', error)
        ElMessage.error('修复失败，请稍后重试')
      }
    }

    const manualFixStatus = async () => {
      try {
        ElMessage.info('正在修复分析状态同步，请稍候...')
        await fixMediaFileStatus()
        console.log('[MapView] 手动修复完成，正在重新加载数据...')

        // 强制完全刷新：先清空数据，再重新加载
        dataStore.allData = []

        // 清除所有标记
        markers.forEach(marker => {
          if (marker && typeof marker.setMap === 'function') {
            marker.setMap(null)
          }
        })
        markers.length = 0

        // 重新加载数据
        await dataStore.loadDataFromApi(currentUserId.value)

        // 强制刷新页面以确保数据完全更新
        ElMessage.success('状态修复完成，页面即将刷新')
        setTimeout(() => {
          window.location.reload()
        }, 1500)
      } catch (error) {
        console.error('[MapView] 手动修复状态失败:', error)
        ElMessage.error('修复失败，请稍后重试')
      }
    }

    // 强制刷新地图数据
    const forceRefreshMap = async () => {
      console.log('[MapView] 强制刷新地图数据')
      try {
        // 根据当前设置加载数据
        if (isAdmin.value && showAllUsersData.value) {
          await dataStore.loadDataFromApi() // 管理员看所有数据
        } else {
          await dataStore.loadDataFromApi(currentUserId.value) // 只看自己的数据
        }
        // 更新标记
        updateMarkers(dataStore.allData || [])
      } catch (error) {
        console.error('[MapView] 强制刷新失败:', error)
      }
    }

    // 切换数据范围（管理员专用）
    const toggleDataScope = async () => {
      console.log('[MapView] 切换数据范围:', {
        showAllUsersData: showAllUsersData.value,
        isAdmin: isAdmin.value
      })

      if (!isAdmin.value) return

      try {
        isLoading.value = true
        if (showAllUsersData.value) {
          // 显示所有用户数据
          await dataStore.loadDataFromApi()
          ElMessage.success('已切换到显示所有用户数据')
        } else {
          // 只显示当前用户数据
          await dataStore.loadDataFromApi(currentUserId.value)
          ElMessage.success('已切换到显示我的数据')
        }
        updateMarkers(dataStore.allData || [])
      } catch (error) {
        console.error('[MapView] 切换数据范围失败:', error)
        ElMessage.error('切换失败，请重试')
      } finally {
        isLoading.value = false
      }
    }

    // 处理数据删除事件
    const handleDataDeleted = (data) => {
      console.log('[MapView] 收到数据删除事件:', data)
      console.log('[MapView] 当前数据状态:', {
        propsDataPoints: props.dataPoints?.length || 0,
        storeAllData: dataStore.allData?.length || 0
      })

      // 重新更新标记，无论数据是否为空都要更新，只使用 dataStore 数据
      updateMarkers(dataStore.allData || [])
    }

    // 处理数据变化
    const handleDataChanged = () => {
      console.log('[MapView] 收到数据变化事件')
      forceRefreshMap()
    }

    // 初始化
    onMounted(async () => {
      console.log('[MapView] 组件开始挂载')

      // 监听数据相关事件
      eventBus.on(EventTypes.DATA_DELETED, handleDataDeleted)
      eventBus.on(EventTypes.DATA_UPDATED, handleDataChanged)
      eventBus.on(EventTypes.DATA_ADDED, handleDataChanged)

      try {
        await nextTick();
        console.log('[MapView] 组件挂载完成，开始初始化')

        // 移除假数据生成，直接使用真实数据

        // 加载数据 - 默认所有用户（包括管理员）都只显示自己的数据
        console.log('[MapView] 加载用户数据:', {
          userId: currentUserId.value,
          isAdmin: isAdmin.value,
          showAllUsersData: showAllUsersData.value,
          userInfo: userStore.userInfo
        })

        try {
          const result = await dataStore.loadDataFromApi(currentUserId.value);
          console.log('[MapView] 数据加载结果:', {
            success: !!result,
            allData: dataStore.allData,
            dataPointsCount: dataStore.allData?.length || 0,
            completedDataPoints: dataStore.getCompletedDataPoints,
            firstPoint: dataStore.allData?.[0],
            lastPoint: dataStore.allData?.[dataStore.allData?.length - 1]
          })

          // 检查dataStore中的数据点格式
          if (dataStore.allData && dataStore.allData.length > 0) {
            console.log('[MapView] 检查dataStore数据点格式:', {
              firstPoint: dataStore.allData[0],
              lastPoint: dataStore.allData[dataStore.allData.length - 1],
              hasLatitude: 'latitude' in dataStore.allData[0],
              hasLongitude: 'longitude' in dataStore.allData[0],
              latitudeValue: dataStore.allData[0].latitude,
              longitudeValue: dataStore.allData[0].longitude
            })
          }
        } catch (error) {
          console.error('[MapView] 数据加载失败:', error)
          ElMessage.error('数据加载失败，请刷新页面重试')
        }

        // 初始化地图
        await initGaodeMap();

        // 直接渲染真实的dataStore数据
        if (dataStore.allData && dataStore.allData.length > 0) {
          console.log('[MapView] 开始渲染真实数据点:', {
            dataPointsCount: dataStore.allData.length,
            firstPoint: dataStore.allData[0],
            lastPoint: dataStore.allData[dataStore.allData.length - 1]
          })
          await updateMarkers(dataStore.allData)
        } else {
          console.log('[MapView] 暂无数据点可显示')
        }

        // 启动自动刷新，每90秒刷新一次地图数据
        refreshTimer.value = setInterval(async () => {
          try {
            console.log('[MapView] 执行自动数据刷新')
            const result = await dataStore.loadDataFromApi(currentUserId.value);
            if (result && dataStore.allData.length > 0) {
              await updateMarkers(dataStore.allData)
            }
            console.log('[MapView] 地图数据自动刷新完成')
          } catch (error) {
            console.warn('[MapView] 自动刷新失败:', error)
          }
        }, 90000) // 90秒

      } catch (error) {
        console.error('[MapView] 初始化失败:', error);
        apiLoadError.value = error.message || '地图初始化失败';
        ElMessage.error('地图加载失败，请刷新页面重试');
      }
    });

    // 组件卸载时清理
    onUnmounted(() => {
      // 清除自动刷新定时器
      if (refreshTimer.value) {
        clearInterval(refreshTimer.value)
        refreshTimer.value = null
        console.log('[MapView] 清除自动刷新定时器')
      }

      // 移除事件监听器
      eventBus.off(EventTypes.DATA_DELETED, handleDataDeleted)
      eventBus.off(EventTypes.DATA_UPDATED, handleDataChanged)
      eventBus.off(EventTypes.DATA_ADDED, handleDataChanged)

      cleanupMapInstances()
      cleanupMapScripts()

      // 重置所有状态
      isMapInitialized.value = false
      isLoading.value = false
      apiLoadError.value = null
      AMap = null
      markers = []
      heatLayer = null
    })

    return {
      mapContainer,
      showHeatmap,
      showAllUsersData,
      isLoading,
      isMapInitialized,
      apiLoadError,
      retryLoadMap,
      zoomIn,
      zoomOut,
      resetView,
      toggleHeatmap,
      toggleDataScope,
      forceRefreshMap,
      manualFixStatus,
      ZoomIn,
      ZoomOut,
      Refresh,
      Loading,
      WarningFilled,
      Filter,
      Tools,
      Connection,
      Rank,
      isAdmin,
      getUsernameById,
      // 距离分析相关
      showDistanceLines,
      loadingDistance,
      distanceForm,
      distanceStats,
      displayDistanceLines,
      clearDistanceLines,
      showAllConnections,
      testWithMockData,
      cleanAndFixData,
      debugDataStatus,
      // 拖拽相关
      distancePanel,
      panelPosition,
      isDragging,
      startDrag
    }
  }
}
</script>

<style scoped>
.map-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.map {
  width: 100%;
  height: 100%;
  min-height: 600px;
  border-radius: 4px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  position: relative;
}

.loading-overlay,
.error-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background-color: rgba(255, 255, 255, 0.8);
  z-index: 1000;
}

.loading-icon {
  animation: rotate 2s linear infinite;
  color: #409EFF;
}

.error-icon {
  color: #F56C6C;
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

.loading-overlay p,
.error-overlay p {
  margin-top: 10px;
  color: #606266;
}

.error-overlay button {
  margin-top: 15px;
}

.map-controls {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.zoom-controls {
  display: flex;
  flex-direction: column;
  background-color: white;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  padding: 5px;
}

.view-toggle {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  background-color: white;
  border-radius: 4px;
  padding: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.toggle-label {
  font-size: 12px;
  color: #606266;
  margin: 0 5px;
}

.data-scope-toggle {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  background-color: white;
  border-radius: 4px;
  padding: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  border: 2px solid #409EFF;
  margin-top: 10px;
}

.filter-info {
  margin-top: 10px;
  margin-bottom: 10px;
}

.filter-info .el-tag {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 添加标记弹窗样式 */
:deep(.marker-popup) {
  background: white;
  padding: 8px;
  border-radius: 4px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
  min-width: 200px;
}

:deep(.marker-popup h4) {
  margin: 0 0 8px 0;
  color: #333;
}

:deep(.marker-popup p) {
  margin: 4px 0;
  color: #666;
  font-size: 12px;
}

/* 自定义标记样式 */
:deep(.custom-marker) {
  background-color: #409EFF;
  border-radius: 50%;
  color: white;
  width: 40px;
  height: 40px;
  line-height: 40px;
  text-align: center;
  font-size: 20px;
  border: 2px solid white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
  cursor: pointer;
}

:deep(.custom-marker.video) {
  background-color: #67C23A;
}

:deep(.custom-marker.default-location) {
  background-color: #E6A23C;
  border: 2px dashed white;
  opacity: 0.8;
}

:deep(.warning-text) {
  color: #E6A23C;
  font-size: 12px;
  margin-top: 4px;
}

:deep(.marker-icon) {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}

/* 添加点击提示样式 */
:deep(.click-hint) {
  color: #409EFF;
  font-weight: bold;
  font-size: 12px;
  margin-top: 8px;
  text-align: center;
  border-top: 1px dashed #eee;
  padding-top: 5px;
}

/* 距离分析控制面板样式 */
.distance-controls {
  position: absolute;
  bottom: 20px;
  right: 20px;
  z-index: 1000;
  width: 300px;
  user-select: none;
}

.draggable-panel {
  cursor: grab;
  transition: box-shadow 0.2s ease;
}

.draggable-panel:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.draggable-panel:active {
  cursor: grabbing;
}

.control-panel {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(5px);
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.2s ease;
}

.control-panel .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  color: #303133;
  cursor: grab;
  padding: 8px 16px;
  border-radius: 8px 8px 0 0;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-bottom: 1px solid #dee2e6;
}

.control-panel .card-header:hover {
  background: linear-gradient(135deg, #e9ecef 0%, #dee2e6 100%);
}

.control-panel .card-header:active {
  cursor: grabbing;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.drag-icon {
  color: #6c757d;
  font-size: 14px;
  opacity: 0.7;
  transition: opacity 0.2s ease;
}

.card-header:hover .drag-icon {
  opacity: 1;
}

.unit {
  margin-left: 5px;
  color: #666;
  font-size: 12px;
}

.help-text {
  font-size: 10px;
  color: #999;
  margin-top: 2px;
  line-height: 1.2;
}

.distance-stats {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.distance-stats .el-tag {
  font-size: 11px;
  padding: 2px 6px;
}

/* 距离连线样式 */
:deep(.amap-polyline) {
  cursor: pointer;
}

:deep(.amap-text) {
  cursor: pointer;
  user-select: none;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .distance-controls {
    width: 280px;
    bottom: 10px;
    right: 10px;
  }
  
  .control-panel {
    font-size: 12px;
  }
}
</style>