import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'
import { useUserStore } from '@/store/modules/user'

// 创建 axios 实例
const api = axios.create({
  baseURL: process.env.VUE_APP_API_BASE_URL || 'http://127.0.0.1:8000/api',
  timeout: 300000, // 5分钟
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'X-Requested-With': 'XMLHttpRequest'
  }
})

// 服务器连接状态
const serverStatus = {
  isConnected: false,
  lastChecked: 0,
  errorCount: 0,
  maxRetries: 3,
  errorMessageShown: false,
  lastError: null,
  errorHistory: [],
  debug: true
}

// 请求拦截器
api.interceptors.request.use(
  config => {
    // console.group('=== 请求配置 ===')
    // console.log('1. 请求URL:', config.url)
    // console.log('2. 请求方法:', config.method)
    // console.log('3. 请求头:', config.headers)
    // console.log('4. 请求数据:', config.data)
    
    const userStore = useUserStore()
    const token = userStore.token
    if (token) {
      // 使用DRF Token认证格式而非Bearer
      config.headers['Authorization'] = `Token ${token}`
      // console.log('5. 添加认证token:', token)
    } else {
      // console.log('5. 未找到认证token')
    }
    
    // 获取 CSRF token
    const csrfToken = document.cookie.split('; ')
      .find(row => row.startsWith('csrftoken='))
      ?.split('=')[1]
    
    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken
      // console.log('6. 添加CSRF token:', csrfToken)
    } else {
      // console.log('6. 未找到CSRF token')
    }
    
    // console.groupEnd()
    return config
  },
  error => {
    // console.error('请求配置错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    // if (serverStatus.debug) {
    //   console.group('=== 响应数据 ===')
    //   console.log('1. 响应URL:', response.config.url)
    //   console.log('2. 响应状态:', response.status)
    //   console.log('3. 响应头:', response.headers)
    //   console.log('4. 响应数据:', response.data)
    //   console.groupEnd()
    // }
    return response
  },
  error => {
    // if (serverStatus.debug) {
    //   console.error('=== 响应错误 ===')
    //   console.log('1. 错误URL:', error.config?.url)
    //   console.log('2. 错误状态:', error.response?.status)
    //   console.log('3. 错误数据:', error.response?.data)
    //   console.log('4. 错误信息:', error.message)
    //   console.log('5. 服务器状态:', {
    //     isConnected: serverStatus.isConnected,
    //     errorCount: serverStatus.errorCount,
    //     errorMessageShown: serverStatus.errorMessageShown,
    //     errorHistory: serverStatus.errorHistory
    //   })
    // }
    
    // 记录错误历史
    serverStatus.errorHistory.push({
      time: new Date(),
      error: error.message,
      response: error.response?.status,
      data: error.response?.data
    })
    
    if (error.response?.status === 401) {
      // if (serverStatus.debug) {
      //   console.log('认证失败，清除用户信息')
      // }
      const userStore = useUserStore()
      userStore.logout()
      router.push('/login')
    }
    
    return Promise.reject(error)
  }
)

// API 方法
export function login(data) {
  // console.group('===== API登录调用 =====')
  // console.log('登录参数:', { username: data.username, password: '***' })
  
  // 参数验证
  if (!data.username || !data.password) {
    // console.error('登录失败：参数不完整', { username: !!data.username, password: !!data.password })
    // console.groupEnd()
    return Promise.reject(new Error('用户名和密码不能为空'))
  }
  
  return api.post('/users/login/', data).then(response => {
    // console.log('登录请求成功:', response)
    // Token 的保存由 store 负责，这里不再直接操作 storage
    // console.groupEnd()
    return response
  }).catch(err => {
    // console.error('登录请求失败:', err)
    // console.groupEnd()
    throw err
  })
}

export function logout() {
  // console.group('===== API登出调用 =====')
  
  return api.post('/users/logout/').then(response => {
    // console.log('登出请求成功:', response)
    // 清除实际的 token
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    // console.groupEnd()
    return response
  }).catch(() => {
    // console.error('登出请求失败:', error)
    // console.groupEnd()
    // 即使后端请求失败，我们也让前端继续登出流程
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    return { data: { message: '登出成功(本地)' } }
  })
}

export const getUserInfo = async () => {
  try {
    // console.group('===== 获取用户信息 =====')
    // console.log('1. 开始获取用户信息...')
    
    // 从 sessionStorage 或 localStorage 获取 token（兼容"记住我"功能）
    const token = sessionStorage.getItem('token') || localStorage.getItem('token')
    // console.log('2. Token:', token ? '存在' : '不存在')
    
    if (!token) {
      // console.error('3. 获取用户信息失败: 没有token')
      // console.groupEnd()
      return null
    }
    
    // console.log('4. 发送请求到 /users/me/')
    const response = await api.get('/users/me/', {
      headers: {
        'Authorization': `Token ${token}`
      }
    })
    
    // console.log('5. 响应状态码:', response.status)
    // console.log('6. 响应头:', response.headers)
    // console.log('7. 完整响应数据:', response.data)
    
    // 检查响应格式
    if (!response.data || typeof response.data !== 'object') {
      // console.error('8. 响应数据格式错误: 不是对象')
      // console.groupEnd()
      return null
    }
    
    // 检查响应码
    if (response.data.code !== 200) {
      // console.error('9. 响应码错误:', response.data.code)
      // console.groupEnd()
      return null
    }
    
    // 检查用户数据
    if (!response.data.data || typeof response.data.data !== 'object') {
      // console.error('10. 用户数据格式错误: 不是对象')
      // console.groupEnd()
      return null
    }
    
    // console.log('11. 数据格式检查通过')
    const userData = response.data.data
    
    // 统一用户信息格式
    const userInfo = {
      id: userData.id,
      username: userData.username,
      email: userData.email,
      role: userData.role,
      isAdmin: userData.role === 'admin' || userData.role === 'superuser',
      permissions: userData.permissions || [],
      avatar: userData.avatar || '',
      gender: userData.gender || 'other',
      birthday: userData.birthday ? new Date(userData.birthday).toISOString() : null
    }
    
    // console.log('12. 转换后的用户信息:', userInfo)
    // console.groupEnd()
    return userInfo
  } catch (error) {
    // console.error('13. 发生错误:', error)
    if (error.response) {
      // console.error('- 错误状态码:', error.response.status)
      // console.error('- 错误信息:', error.response.data)
    }
    // console.groupEnd()
    return null
  }
}

// 获取CSRF token的函数
export const getCsrfToken = async () => {
  try {
    await api.get('/users/csrf-token/')
    return true
  } catch (error) {
    console.warn('获取CSRF token失败:', error)
    return false
  }
}

export const register = async (data) => {
  // console.log('调用注册接口:', data)
  // 先获取CSRF token
  await getCsrfToken()
  return api.post('/users/register/', data)
}

export const changePassword = (data) => api.post('/users/change-password/', data)
export const forgotPassword = (data) => api.post('/users/forgot-password/', data)
export const resetPassword = (data) => api.post('/users/reset-password/', data)

// 上传媒体文件夹
export const uploadMediaFolder = async (formData) => {
  // console.group('===== 上传媒体文件夹 =====')
  // console.log('1. 开始上传请求...')
  
  // 验证FormData内容
  let fileCount = 0
  for (const [key] of formData.entries()) {
    if (key === 'folder') {
      fileCount++
    }
  }
  
  if (fileCount === 0) {
    throw new Error('没有选择任何文件')
  }
  
  // console.log(`2. 准备上传 ${fileCount} 个文件`)
  
  // 检查文件大小
  // let totalSize = 0
  // for (const [key, value] of formData.entries()) {
  //   if (key === 'folder' && value instanceof File) {
  //     totalSize += value.size
  //     // console.log(`文件 ${value.name} 大小: ${value.size} bytes`)
  //   }
  // }
  // console.log(`总文件大小: ${totalSize} bytes`)
  
  const response = await api.post('/media/media-files/upload_folder/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  
  // console.log('3. 上传响应:', response)
  // console.groupEnd()
  
  return response
}

// 获取分析任务列表
export const getTaskList = (params = {}) => {
  return api.get('/tasks/', { params });
}

// 获取系统设置
export const getSystemSettings = () => {
  return api.get('/settings/').then(res => res.data)
}

// 更新系统设置
export const updateSystemSettings = (data) => {
  return api.put('/settings/', data).then(res => res.data)
}

// 导出默认实例
export default api

// 检查服务器状态
export const checkServerStatus = async () => {
  try {
    // 检查是否需要跳过本次检查
    const now = Date.now()
    if (now - serverStatus.lastChecked < 5000) {
      if (serverStatus.debug) {
        // console.log('跳过服务器状态检查：距离上次检查时间过短')
      }
      return serverStatus.isConnected
    }

    if (serverStatus.debug) {
      // console.log('开始服务器状态检查...')
      // console.log('当前状态:', {
      //   isConnected: serverStatus.isConnected,
      //   errorCount: serverStatus.errorCount,
      //   lastError: serverStatus.lastError,
      //   errorHistory: serverStatus.errorHistory
      // })
    }

    const response = await api.get('/health/')
    
    if (serverStatus.debug) {
      // console.log('服务器状态检查响应:', {
      //   status: response.status,
      //   data: response.data,
      //   headers: response.headers
      // })
    }

    // 检查响应状态和数据格式
    const isSuccess = response.status === 200 && response.data?.status === 'success'
    
    if (isSuccess) {
      serverStatus.isConnected = true
      serverStatus.errorCount = 0
      serverStatus.errorMessageShown = false
      serverStatus.lastError = null
      
      if (serverStatus.debug) {
        // console.log('服务器状态正常')
      }
    } else {
      serverStatus.isConnected = false
      serverStatus.errorCount++
      const error = new Error('服务器响应格式不正确')
      serverStatus.lastError = error
      serverStatus.errorHistory.push({
        timestamp: now,
        error: error.message,
        response: response.data
      })
      
      if (serverStatus.errorCount >= serverStatus.maxRetries && !serverStatus.errorMessageShown) {
        ElMessage.error('服务器连接异常，请稍后重试')
        serverStatus.errorMessageShown = true
      }
    }

    serverStatus.lastChecked = now
    return serverStatus.isConnected
  } catch (error) {
    serverStatus.isConnected = false
    serverStatus.errorCount++
    serverStatus.lastError = error
    serverStatus.errorHistory.push({
      timestamp: Date.now(),
      error: error.message,
      response: null
    })

    if (serverStatus.debug) {
      // console.error('服务器状态检查失败:', error)
      // console.log('当前错误状态:', {
      //   errorCount: serverStatus.errorCount,
      //   lastError: serverStatus.lastError,
      //   errorHistory: serverStatus.errorHistory
      // })
    }

    if (serverStatus.errorCount >= serverStatus.maxRetries && !serverStatus.errorMessageShown) {
      ElMessage.error('服务器连接异常，请稍后重试')
      serverStatus.errorMessageShown = true
    }

    return false
  }
}

// 启动服务器状态检查
export const startServerStatusCheck = () => {
  // 初始检查
  checkServerStatus()
  
  // 每30秒检查一次
  setInterval(checkServerStatus, 30000)
}

// 在应用启动时开始检查
startServerStatusCheck() 