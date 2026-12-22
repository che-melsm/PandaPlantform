import request from '@/utils/request'

// 获取任务列表
export function getTasks(params) {
  return request({
    url: '/api/tasks/',
    method: 'get',
    params
  })
}

// 创建分析任务
export function createTask(data) {
  return request({
    url: '/api/tasks/',
    method: 'post',
    data
  })
}

// 取消任务
export function cancelTask(taskId) {
  return request({
    url: `/api/tasks/${taskId}/cancel/`,
    method: 'post'
  })
}

// 获取任务结果
export function getTaskResult(taskId) {
  return request({
    url: `/api/tasks/${taskId}/result/`,
    method: 'get'
  })
}

// 获取任务详情
export function getTaskDetail(taskId) {
  return request({
    url: `/api/tasks/${taskId}/`,
    method: 'get'
  })
} 