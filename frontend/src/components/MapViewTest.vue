<!-- 地图距离分析测试组件 -->
<template>
  <div class="map-test-container">
    <h2>地图距离分析功能测试</h2>
    
    <div class="test-controls">
      <el-button @click="testDistanceCalculation" type="primary">
        测试距离计算
      </el-button>
      <el-button @click="testColorMapping" type="success">
        测试颜色映射
      </el-button>
      <el-button @click="testDataFiltering" type="warning">
        测试数据过滤
      </el-button>
    </div>
    
    <div class="test-results" v-if="testResults.length > 0">
      <h3>测试结果:</h3>
      <ul>
        <li v-for="(result, index) in testResults" :key="index" :class="result.success ? 'success' : 'error'">
          {{ result.message }}
        </li>
      </ul>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'

export default {
  name: 'MapViewTest',
  setup() {
    const testResults = ref([])
    
    const addTestResult = (message, success = true) => {
      testResults.value.push({
        message,
        success,
        timestamp: new Date().toLocaleTimeString()
      })
    }
    
    // 测试距离计算
    const testDistanceCalculation = () => {
      try {
        // 测试Haversine距离计算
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
        
        // 测试已知距离的两个点
        const distance = haversineDistance(35.0000, 105.0000, 35.0100, 105.0100)
        const expectedDistance = 1.4 // 大约1.4公里
        
        if (Math.abs(distance - expectedDistance) < 0.5) {
          addTestResult(`✅ 距离计算正确: ${distance.toFixed(2)}km (期望: ${expectedDistance}km)`)
        } else {
          addTestResult(`❌ 距离计算错误: ${distance.toFixed(2)}km (期望: ${expectedDistance}km)`, false)
        }
      } catch (error) {
        addTestResult(`❌ 距离计算测试失败: ${error.message}`, false)
      }
    }
    
    // 测试颜色映射
    const testColorMapping = () => {
      try {
        const getDistanceColor = (distance, minDist, maxDist) => {
          const range = maxDist - minDist
          if (range === 0) return '#44ff44'
          
          const ratio = (distance - minDist) / range
          
          if (ratio >= 0.8) return '#ff4444' // 红色 - 远距离
          if (ratio >= 0.5) return '#ff8800' // 橙色 - 中距离
          return '#44ff44' // 绿色 - 近距离
        }
        
        const minDist = 0
        const maxDist = 5
        
        const testCases = [
          { distance: 1, expected: '#44ff44' },
          { distance: 3, expected: '#ff8800' },
          { distance: 4.5, expected: '#ff4444' }
        ]
        
        let allPassed = true
        testCases.forEach(({ distance, expected }) => {
          const color = getDistanceColor(distance, minDist, maxDist)
          if (color !== expected) {
            addTestResult(`❌ 颜色映射错误: 距离${distance}km 得到${color} 期望${expected}`, false)
            allPassed = false
          }
        })
        
        if (allPassed) {
          addTestResult('✅ 颜色映射测试通过')
        }
      } catch (error) {
        addTestResult(`❌ 颜色映射测试失败: ${error.message}`, false)
      }
    }
    
    // 测试数据过滤
    const testDataFiltering = () => {
      try {
        const mockData = [
          { id: 1, latitude: 35.0000, longitude: 105.0000, analysis_status: 'completed' },
          { id: 2, latitude: 35.0100, longitude: 105.0100, analysis_status: 'completed' },
          { id: 3, latitude: 35.0200, longitude: 105.0200, analysis_status: 'pending' },
          { id: 4, latitude: 35.0300, longitude: 105.0300, analysis_status: 'completed' }
        ]
        
        const filteredData = mockData.filter(item => 
          item.analysis_status === 'completed' && 
          item.latitude && 
          item.longitude
        )
        
        if (filteredData.length === 3) {
          addTestResult('✅ 数据过滤正确: 过滤出3个已分析的数据点')
        } else {
          addTestResult(`❌ 数据过滤错误: 期望3个，实际${filteredData.length}个`, false)
        }
      } catch (error) {
        addTestResult(`❌ 数据过滤测试失败: ${error.message}`, false)
      }
    }
    
    return {
      testResults,
      testDistanceCalculation,
      testColorMapping,
      testDataFiltering
    }
  }
}
</script>

<style scoped>
.map-test-container {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.test-controls {
  margin: 20px 0;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.test-results {
  margin-top: 20px;
  padding: 15px;
  background: #f5f5f5;
  border-radius: 8px;
}

.test-results ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.test-results li {
  padding: 5px 0;
  border-bottom: 1px solid #eee;
}

.test-results li.success {
  color: #67c23a;
}

.test-results li.error {
  color: #f56c6c;
}
</style>
