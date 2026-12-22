import request from '@/utils/request'

// 用户相关接口
export const userApi = {
  // 获取当前用户信息
  getCurrentUser() {
    return request.get('/users/me/')
  },
  // 用户登录
  login(data) {
    return request.post('/auth/login/', data)
  },
  // 用户注册
  register(data) {
    return request.post('/auth/register/', data)
  }
}

// 任务相关接口
export const taskApi = {
  // 获取任务列表
  getTasks(params) {
    return request.get('/tasks/', { params })
  },
  // 创建任务
  createTask(data) {
    return request.post('/tasks/', data)
  },
  // 获取任务详情
  getTaskDetail(id) {
    return request.get(`/tasks/${id}/`)
  },
  // 取消任务
  cancelTask(id) {
    return request.post(`/tasks/${id}/cancel/`)
  },
  // 获取任务结果
  getTaskResult(id) {
    return request.get(`/tasks/${id}/result/`)
  }
}

// 媒体文件相关接口
export const mediaApi = {
  // 获取媒体文件列表
  getMediaFiles(params) {
    return request.get('/media/media-files/', { params })
  },
  // 上传媒体文件
  uploadMediaFile(data) {
    return request.post('/media/media-files/', data, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },
  // 删除媒体文件
  deleteMediaFile(id) {
    return request.delete(`/media/media-files/${id}/`)
  }
}

// 系统相关接口
export const systemApi = {
  // 获取系统健康状态
  getHealth() {
    return request.get('/health/')
  },
  // 获取系统设置
  getSettings() {
    return request.get('/settings/')
  }
} 