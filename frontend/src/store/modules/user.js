import { defineStore } from 'pinia'
import { login, logout, getUserInfo } from '@/utils/api'
import { ElMessage } from 'element-plus'

export const useUserStore = defineStore('user', {
  state: () => ({
    // 优先检查localStorage（记住我），再检查sessionStorage（不记住）
    token: localStorage.getItem('token') || sessionStorage.getItem('token') || '',
    userInfo: null,
    loginStatus: '',
    rememberMe: localStorage.getItem('rememberMe') === 'true'
  }),
  
  getters: {
    isLoggedIn: (state) => !!state.token && !!state.userInfo,
    isAdmin: (state) => state.userInfo?.role === 'admin' || state.userInfo?.role === 'superuser',
    username: (state) => state.userInfo?.username || '',
    permissions: (state) => state.userInfo?.permissions || [],
    hasPermission: (state) => (permission) => {
      return state.userInfo?.role === 'admin' || 
             state.userInfo?.permissions.includes(permission)
    }
  },
  
  actions: {
    async checkLoginStatus() {
      // 如果存在token，尝试获取用户信息
      console.log('检查登录状态')
      if (this.token) {
        try {
          // 如果没有用户信息，尝试获取
          if (!this.userInfo) {
            console.log('已有token但没有用户信息，尝试获取用户信息')
            await this.getUserInfo()
          }
          console.log('登录状态检查完成：已登录')
          return true
        } catch (error) {
          console.error('登录状态检查出错:', error)
          // 如果获取用户信息失败，清除token
          this.clearUserInfo()
          return false
        }
      } else {
        console.log('登录状态检查完成：未登录')
        return false
      }
    },
    
    async login(loginData, rememberMe = false) {
      try {
        console.log('开始登录流程...', { rememberMe })
        this.rememberMe = rememberMe
        const response = await login(loginData)
        
        if (!response?.data) {
          throw new Error('登录响应数据格式错误')
        }

        // 保存 token（根据"记住我"选择存储方式）
        const token = response.data.token
        if (!token) {
          throw new Error('登录响应中缺少 token')
        }
        
        this.token = token
        
        if (this.rememberMe) {
          // 勾选"记住我"：使用localStorage，关闭浏览器仍保持登录
          localStorage.setItem('token', token)
          localStorage.setItem('rememberMe', 'true')
          // 清除sessionStorage中可能存在的token
          sessionStorage.removeItem('token')
          console.log('已保存token到localStorage（记住我）')
        } else {
          // 未勾选：使用sessionStorage，关闭浏览器自动退出
          sessionStorage.setItem('token', token)
          // 清除localStorage中的token和记住我标记
          localStorage.removeItem('token')
          localStorage.removeItem('rememberMe')
          console.log('已保存token到sessionStorage（不记住）')
        }
        
        // 获取用户信息
        console.log('获取用户信息...')
        const userInfo = await this.getUserInfo()
        
        if (!userInfo) {
          throw new Error('获取用户信息失败')
        }
        
        ElMessage.success('登录成功')
        return true
      } catch (error) {
        console.error('登录处理错误:', error)
        this.clearUserInfo()
        throw new Error('登录失败')
      }
    },
    
    async logout() {
      try {
        await logout()
        this.clearUserInfo()
        ElMessage.success('登出成功')
      } catch (error) {
        console.error('登出失败:', error)
        // 即使后端登出失败，也清除前端状态
        this.clearUserInfo()
      }
    },
    
    async getUserInfo() {
      try {
        console.log('获取用户信息...')
        const userInfo = await getUserInfo()
        
        console.log('后端返回的用户信息:', JSON.stringify(userInfo, null, 2))
        
        // 验证用户信息
        if (!this.validateUserInfo(userInfo)) {
          console.error('用户信息验证失败，完整数据:', userInfo)
          throw new Error('用户信息格式错误')
        }
        
        console.log('获取用户信息响应:', userInfo)
        this.userInfo = userInfo
        return userInfo
      } catch (error) {
        console.error('获取用户信息失败:', error)
        return null
      }
    },
    
    validateUserInfo(userInfo) {
      if (!userInfo || typeof userInfo !== 'object') {
        console.error('用户信息验证失败: 不是对象')
        return false
      }

      // 必需字段验证
      const requiredFields = {
        id: 'number',
        username: 'string',
        email: 'string',
        role: 'string'
      }

      for (const [field, type] of Object.entries(requiredFields)) {
        if (!Object.prototype.hasOwnProperty.call(userInfo, field)) {
          console.error(`用户信息验证失败: 缺少字段 ${field}`)
          return false
        }
        if (typeof userInfo[field] !== type) {
          console.error(`用户信息验证失败: 字段 ${field} 类型错误，期望 ${type}，实际 ${typeof userInfo[field]}`)
          return false
        }
      }

      // 可选字段验证（只有存在时才验证类型）
      const optionalFields = {
        isAdmin: 'boolean',
        permissions: 'array',
        avatar: 'string',
        gender: 'string'
      }

      for (const [field, type] of Object.entries(optionalFields)) {
        if (Object.prototype.hasOwnProperty.call(userInfo, field) && userInfo[field] != null) {
          if (type === 'array' && !Array.isArray(userInfo[field])) {
            console.warn(`用户信息验证警告: ${field} 字段类型错误，期望数组，实际 ${typeof userInfo[field]}`)
            // 不返回 false，只是警告
          } else if (type !== 'array' && typeof userInfo[field] !== type) {
            console.warn(`用户信息验证警告: ${field} 字段类型错误，期望 ${type}，实际 ${typeof userInfo[field]}`)
            // 不返回 false，只是警告
          }
        }
      }

      // 特殊字段验证
      if (Object.prototype.hasOwnProperty.call(userInfo, 'birthday')) {
        if (userInfo.birthday !== null && typeof userInfo.birthday !== 'string') {
          console.error('用户信息验证失败: birthday 字段类型错误，期望 string 或 null')
          return false
        }
        if (userInfo.birthday !== null) {
          try {
            new Date(userInfo.birthday)
          } catch (e) {
            console.error('用户信息验证失败: birthday 字段不是有效的日期字符串')
            return false
          }
        }
      }

      return true
    },
    
    clearUserInfo() {
      console.log('清除用户信息')
      this.token = ''
      this.userInfo = null
      this.rememberMe = false
      // 同时清除sessionStorage和localStorage
      sessionStorage.removeItem('token')
      localStorage.removeItem('token')
      localStorage.removeItem('rememberMe')
    }
  }
}) 