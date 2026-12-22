import { defineStore } from 'pinia'
import apiService, { getTaskList } from '@/utils/api'
import { triggerDataSync, EventTypes } from '@/utils/eventBus'

export const useDataStore = defineStore('data', {
  state: () => ({
    allData: [],
    loading: false,
    error: null,
    analysisTasks: []
  }),

  getters: {
    imageCount: (state) => {
      const count = state.allData.filter(item => item.file_type === 'image').length
      console.log('图片数量统计:', count, '数据:', state.allData)
      return count
    },
    videoCount: (state) => {
      const count = state.allData.filter(item => item.file_type === 'video').length
      console.log('视频数量统计:', count, '数据:', state.allData)
      return count
    },
    analyzedCount: (state) => state.allData.filter(item => item.analysis_status === 'completed').length,
    getCompletedDataPoints: (state) => {
      return state.allData
        .filter(item => 
          item.analysis_status === 'completed' && 
          item.location && 
          item.location.latitude && 
          item.location.longitude
        )
        .map(item => ({
          id: item.id,
          title: item.title,
          type: item.type,
          location: item.location,
          description: item.description,
          analysis_result: item.analysis_result,
          file_url: item.file_url
        }));
    }
  },

  actions: {
    async loadDataFromApi(userId = null) {
      try {
        this.loading = true

        // 累计拉取所有分页（按 next 链接判断）
        const aggregated = []
        let page = 1
        const pageSize = 100
        // 第一页
        const timestamp = Date.now()
        let resp = await apiService.get('/media/media-files/', {
          params: userId
            ? { user: userId, page, page_size: pageSize, ordering: '-created_at', _t: timestamp }
            : { page, page_size: pageSize, ordering: '-created_at', _t: timestamp }
        })
        if (resp && resp.data) {
          const first = resp.data.results || resp.data
          aggregated.push(...first)
          // 后续页
          while (resp.data && resp.data.next) {
            page += 1
            resp = await apiService.get('/media/media-files/', {
              params: userId
                ? { user: userId, page, page_size: pageSize, ordering: '-created_at', _t: timestamp }
                : { page, page_size: pageSize, ordering: '-created_at', _t: timestamp }
            })
            const more = resp.data.results || []
            aggregated.push(...more)
          }
        }

        if (aggregated.length) {
          // 先处理数据
          const processedData = aggregated.map(item => {
            console.log('处理数据项:', {
              id: item.id,
              file_type: item.file_type,
              analysis_status: item.analysis_status,
              raw_data: item
            })
            
            const fileType = item.file_type || 'unknown'
            const normalizedType = typeof fileType === 'string'
              ? (fileType.startsWith('image') ? 'image' : (fileType.startsWith('video') ? 'video' : fileType))
              : fileType

            return {
              id: item.id || Date.now().toString(),
              title: item.title || item.filename || '',
              type: normalizedType,
              file_type: fileType,
              size: item.size || 0,
              // 兼容多种经纬度字段来源
              latitude: item.latitude || item.lat || item.location?.latitude || item.location?.lat || null,
              longitude: item.longitude || item.lng || item.location?.longitude || item.location?.lng || null,
              location: item.location || null,
              description: item.description || '',
              timestamp: item.created_at || new Date().toISOString(),
              // 同时提供下划线与驼峰，便于各处使用
              analysis_status: item.analysis_status || 'pending',
              analysisStatus: item.analysis_status || 'pending',
              analysis_result: item.analysis_result || null,
              analysisResult: item.analysis_result || null,
              // 统一文件URL字段
              url: item.file || item.file_url || '',
              file_url: item.file || item.file_url || '',
              userId: item.user || '',
              capture_time: item.capture_time || null,
              camera_id: item.camera_id || ''
            }
          })
          
          // 数据去重 - 按ID去重
          const uniqueData = []
          const seenIds = new Set()
          
          processedData.forEach(item => {
            const itemId = String(item.id)
            if (!seenIds.has(itemId)) {
              seenIds.add(itemId)
              uniqueData.push(item)
            } else {
              console.log(`[DataStore] 去除重复数据: ${item.title} (ID: ${item.id})`)
            }
          })
          
          this.allData = uniqueData
          console.log(`[DataStore] 数据去重: ${processedData.length} -> ${uniqueData.length}`)
          console.log('数据加载成功:', this.allData)
          
          // 简化调试信息
          console.log('📊 [数据加载完成]', {
            '数据总量': uniqueData.length,
            '前3个文件': uniqueData.slice(0, 3).map(item => item.title || 'Unknown'),
            '用户过滤': userId ? `用户${userId}` : '全部用户'
          })
        } else {
          console.error('加载数据失败: 响应格式错误')
          this.error = '加载数据失败: 响应格式错误'
        }
      } catch (error) {
        console.error('加载数据失败:', error)
        this.error = error.message || '加载数据失败'
      } finally {
        this.loading = false
      }
    },

    async deleteData(id) {
      try {
        console.log(`开始删除媒体文件: ${id}`)
        
        // 发送删除请求到后端
        const response = await apiService.delete(`/media/media-files/${id}/`)
        console.log('删除请求响应:', response)
        
        // 从前端数据中移除该项
        this.allData = this.allData.filter(item => item.id !== id)
        
        // 同时从分析任务列表中移除相关任务
        this.analysisTasks = this.analysisTasks.filter(task => task.media_file_id !== id)
        
        // 触发数据同步事件，通知所有组件更新
        triggerDataSync(EventTypes.DATA_DELETED, { id, type: 'media_file' })
        
        console.log(`成功删除媒体文件 ${id} 及其相关数据`)
        return true
      } catch (error) {
        console.error('删除数据失败:', error)
        console.error('错误详情:', {
          status: error.response?.status,
          data: error.response?.data,
          headers: error.response?.headers,
          url: error.config?.url,
          method: error.config?.method
        })
        
        // 提供更详细的错误信息
        let errorMessage = '删除失败'
        if (error.response) {
          switch (error.response.status) {
            case 401:
              errorMessage = '认证失败，请重新登录'
              break
            case 403:
              console.error('403错误详细信息:', {
                fileId: id,
                status: error.response.status,
                statusText: error.response.statusText,
                responseData: error.response.data,
                responseHeaders: error.response.headers,
                requestUrl: error.config?.url,
                requestMethod: error.config?.method,
                requestHeaders: error.config?.headers
              })
              errorMessage = `权限被拒绝 (文件ID: ${id}, 状态: ${error.response.status})`
              break
            case 404:
              errorMessage = '数据不存在或已被删除'
              break
            case 500:
              errorMessage = '服务器内部错误，请稍后重试'
              break
            default:
              errorMessage = error.response.data?.message || error.message || '删除失败'
          }
        }
        
        throw new Error(errorMessage)
      }
    },

    async updateData(id, data) {
      try {
        const response = await apiService.put(`/media/media-files/${id}/`, data)
        if (response && response.data) {
          const index = this.allData.findIndex(item => item.id === id)
          if (index !== -1) {
            this.allData[index] = { ...this.allData[index], ...response.data }
          }
        }
      } catch (error) {
        console.error('更新数据失败:', error)
        throw error
      }
    },
    
    // 添加getUploadStats方法
    getUploadStats(days) {
      // 过滤出最近days天的数据
      const now = new Date()
      const startDate = new Date(now.getTime() - days * 24 * 60 * 60 * 1000)
      
      const recentData = this.allData.filter(item => {
        const itemDate = new Date(item.timestamp)
        return itemDate >= startDate && itemDate <= now
      })
      
      // 按日期分组
      const stats = {}
      for (let i = 0; i < days; i++) {
        const date = new Date(now.getTime() - i * 24 * 60 * 60 * 1000)
        const dateStr = date.toISOString().split('T')[0]
        stats[dateStr] = {
          images: 0,
          videos: 0
        }
      }
      
      // 统计每天的上传数量
      recentData.forEach(item => {
        const dateStr = new Date(item.timestamp).toISOString().split('T')[0]
        if (stats[dateStr]) {
          if (item.type === 'image') {
            stats[dateStr].images++
          } else if (item.type === 'video') {
            stats[dateStr].videos++
          }
        }
      })
      
      // 转换为图表所需的格式
      const dates = Object.keys(stats).sort()
      return {
        dates,
        images: dates.map(date => stats[date].images),
        videos: dates.map(date => stats[date].videos)
      }
    },
    
    // 添加getUserData方法
    getUserData(userId) {
      return this.allData.filter(item => item.userId === userId)
    },
    
    // 添加batchDeleteData方法
    async batchDeleteData(ids) {
      try {
        // 逐个删除数据
        for (const id of ids) {
          await this.deleteData(id)
        }
        return true
      } catch (error) {
        console.error('批量删除数据失败:', error)
        throw error
      }
    },
    
    // 添加getDataDetail方法
    async getDataDetail(id) {
      try {
        const response = await apiService.get(`/media/media-files/${id}/`)
        return response.data
      } catch (error) {
        console.error('获取数据详情失败:', error)
        throw error
      }
    },
    
    // 添加createAnalysisTask方法
    async createAnalysisTask(taskData) {
      try {
        const response = await apiService.post('/tasks/', taskData)
        return response.data
      } catch (error) {
        console.error('创建分析任务失败:', error)
        throw error
      }
    },

    // 加载分析任务
    async loadTasksFromApi(userId = null) {
      try {
        console.log('🔄 开始加载任务数据，用户ID:', userId)
        const aggregated = []
        let page = 1
        const pageSize = 100
        // 第一页
        const params = userId ? { userId, page, page_size: pageSize, ordering: '-created_at' } : { page, page_size: pageSize, ordering: '-created_at' }
        console.log('📡 任务API请求参数:', params)
        
        let resp = await getTaskList(params)
        console.log('📡 任务API响应:', resp)
        
        if (resp && resp.data) {
          aggregated.push(...(resp.data.results || []))
          while (resp.data && resp.data.next) {
            page += 1
            resp = await getTaskList(userId ? { userId, page, page_size: pageSize, ordering: '-created_at' } : { page, page_size: pageSize, ordering: '-created_at' })
            aggregated.push(...(resp.data.results || []))
          }
        }
        this.analysisTasks = aggregated

        // 同步任务状态到媒体文件（同时写入下划线与驼峰命名）
        aggregated.forEach(task => {
          if (task.media_file_id) {
            const mediaFile = this.allData.find(m => m.id === task.media_file_id)
            if (mediaFile) {
              mediaFile.analysis_status = task.status
              mediaFile.analysisStatus = task.status
              mediaFile.analysis_result = task.result
              mediaFile.analysisResult = task.result
            }
          }
        })

        console.log('✅ 分析任务加载成功，数量:', this.analysisTasks.length)
        console.log('📋 任务详情:', this.analysisTasks.slice(0, 3))
      } catch (error) {
        console.error('加载分析任务失败:', error)
        this.error = error.message || '加载分析任务失败'
        this.analysisTasks = []
        throw error
      }
    },

    // 取消任务
    async cancelTask(taskId) {
      try {
        const response = await apiService.post(`/tasks/${taskId}/cancel/`)
        if (response && response.data && response.data.success) {
          // 更新本地任务状态
          const task = this.analysisTasks.find(t => t.id === taskId)
          if (task) {
            task.status = 'cancelled'
          }
          return true
        } else {
          throw new Error(response?.data?.message || '取消任务失败')
        }
      } catch (error) {
        console.error('取消任务失败:', error)
        throw error
      }
    },
    
    // 取消任务（别名）
    async cancelAnalysisTask(taskId) {
      return this.cancelTask(taskId)
    },
    
    // 修复卡住的任务
    async fixStuckTasks() {
      try {
        const response = await apiService.post('/tasks/fix_stuck_tasks/')
        if (response && response.data && response.data.success) {
          // 重新加载任务列表
          await this.loadTasksFromApi()
          return response.data
        } else {
          throw new Error(response?.data?.message || '修复卡住的任务失败')
        }
      } catch (error) {
        console.error('修复卡住的任务失败:', error)
        throw error
      }
    },

    // 批量删除任务
    async batchDeleteTasks(taskIds) {
      try {
        const response = await apiService.post('/tasks/bulk_delete/', { ids: taskIds })
        if (response && response.status === 200) {
          // 从分析任务列表中移除删除的任务
          this.analysisTasks = this.analysisTasks.filter(task => !taskIds.includes(task.id))
          return response.data
        }
        return false
      } catch (error) {
        console.error('批量删除任务失败:', error)
        throw error
      }
    },

    // 更新任务状态
    updateTaskStatus(taskId, status, progress, result = null) {
      const task = this.analysisTasks.find(t => t.id === taskId)
      if (task) {
        task.status = status
        task.progress = progress
        if (result) {
          task.result = result
        }
      }
    },
    
    // 创建模拟数据，在API调用失败时使用
    createMockData(userId = null) {
      console.log('创建模拟数据，用户ID:', userId);
      
      // 生成当前日期前60天的范围
      const now = new Date();
      const mockData = [];
      
      // 生成图片数据
      for (let i = 0; i < 30; i++) {
        const date = new Date(now);
        date.setDate(date.getDate() - Math.floor(Math.random() * 60));
        
        mockData.push({
          id: `img-${i}`,
          title: `测试图片 ${i}`,
          type: 'image',
          file_type: 'image/jpeg',
          size: Math.floor(Math.random() * 10000000),
          location: {
            latitude: 30 + Math.random() * 5,
            longitude: 100 + Math.random() * 10
          },
          description: `这是一张测试图片 ${i}`,
          timestamp: date.toISOString(),
          analysis_status: ['pending', 'processing', 'completed'][Math.floor(Math.random() * 3)],
          file_url: `/mock/image${i}.jpg`,
          userId: userId || 'admin',
          capture_time: null
        });
      }
      
      // 生成视频数据
      for (let i = 0; i < 15; i++) {
        const date = new Date(now);
        date.setDate(date.getDate() - Math.floor(Math.random() * 60));
        
        mockData.push({
          id: `vid-${i}`,
          title: `测试视频 ${i}`,
          type: 'video',
          file_type: 'video/mp4',
          size: Math.floor(Math.random() * 100000000),
          location: {
            latitude: 30 + Math.random() * 5,
            longitude: 100 + Math.random() * 10
          },
          description: `这是一个测试视频 ${i}`,
          timestamp: date.toISOString(),
          analysis_status: ['pending', 'processing', 'completed'][Math.floor(Math.random() * 3)],
          file_url: `/mock/video${i}.mp4`,
          userId: userId || 'admin',
          capture_time: null
        });
      }
      
      // 如果指定了用户ID，只返回该用户的数据
      if (userId) {
        return mockData.filter(item => item.userId === userId);
      }
      
      return mockData;
    },

    // 清空分析任务
    clearAnalysisTasks() {
      this.analysisTasks = []
    },

    // 批量删除所有分析任务（后端+前端同步清空）
    async clearAnalysisTasksFromBackend() {
      try {
        for (const task of this.analysisTasks) {
          await apiService.delete(`/tasks/${task.id}/`)
        }
        this.analysisTasks = []
      } catch (error) {
        console.error('批量删除分析任务失败:', error)
        throw error
      }
    }
  }
}) 