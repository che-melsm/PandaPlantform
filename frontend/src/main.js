import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import apiService from './utils/api'
import './utils/network-debug.js'
import { checkServerStatus } from './utils/api'
import { useUserStore } from './store/modules/user'
import { ElMessage } from 'element-plus'

// 配置 Vue 生产环境特性标志
// console.log('=== 初始化应用 ===')

if (process.env.NODE_ENV === 'production') {
  // console.log('配置生产环境设置')
  window.__VUE_PROD_HYDRATION_MISMATCH_DETAILS__ = false
}

// 创建应用实例
// console.log('创建应用实例')
const app = createApp(App)
const pinia = createPinia()

// 全局错误处理
app.config.errorHandler = (err, vm, info) => {
  console.error('Vue全局错误:', err)
  console.log('错误组件:', vm)
  console.log('错误信息:', info)
}

// 忽略 ResizeObserver 错误（这是浏览器的良性警告，不影响功能）
const resizeObserverErrHandler = (e) => {
  const message = e.message || e.error?.message || ''
  if (message.includes('ResizeObserver loop completed with undelivered notifications') ||
      message.includes('ResizeObserver loop limit exceeded') ||
      message.includes('ResizeObserver')) {
    e.stopImmediatePropagation && e.stopImmediatePropagation()
    e.stopPropagation && e.stopPropagation()
    e.preventDefault && e.preventDefault()
    return false
  }
}

// 处理window.error和unhandledrejection
window.addEventListener('error', resizeObserverErrHandler)
window.addEventListener('unhandledrejection', (e) => {
  const message = e.reason?.message || String(e.reason) || ''
  if (message.includes('ResizeObserver')) {
    e.preventDefault()
    return false
  }
})

// 重写console.error来过滤ResizeObserver错误
const originalConsoleError = console.error
console.error = (...args) => {
  const message = args.join(' ')
  if (message.includes('ResizeObserver loop completed with undelivered notifications') ||
      message.includes('ResizeObserver loop limit exceeded')) {
    return // 忽略这些错误
  }
  originalConsoleError.apply(console, args)
}

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 挂载API服务
// console.log('挂载API服务')
app.config.globalProperties.$api = apiService

// 挂载Pinia和路由
// console.log('挂载Pinia和路由')
app.use(pinia)
app.use(router)

// 挂载Element Plus
// console.log('挂载Element Plus (locale: zh-cn)')
app.use(ElementPlus, {
  locale: zhCn
})

// 初始化应用
async function initializeApp() {
  // console.group('===== 应用初始化 =====')
  
  try {
    // 检查服务器状态
    const isConnected = await checkServerStatus()
    // console.log('服务器连接状态:', isConnected ? '已连接' : '未连接')
    
    if (!isConnected) {
      // console.warn('无法连接到后端服务，应用将使用模拟数据')
      ElMessage.warning('后端服务未连接，将使用模拟数据')
    }
    
    // 检查登录状态
    const userStore = useUserStore()
    const isLoggedIn = await userStore.checkLoginStatus()
    // console.log('登录状态检查结果:', isLoggedIn ? '已登录' : '未登录')
    
    if (!isLoggedIn) {
      // console.log('未检测到有效的登录信息')
    }
  } catch (error) {
    console.error('初始化失败:', error)
    ElMessage.error('应用初始化失败，请刷新页面重试')
  } finally {
    // console.groupEnd()
  }
}

// 启动应用
initializeApp().then(() => {
  app.mount('#app')
})

// 开发环境下的调试工具
if (process.env.NODE_ENV === 'development') {
  window.debugLogin = async (username, password) => {
    // console.group('===== 调试登录 =====')
    try {
      const userStore = useUserStore()
      await userStore.login({ username, password })
      // console.log('登录成功:', userStore.userInfo)
      ElMessage.success('调试登录成功')
    } catch (error) {
      console.error('登录失败:', error)
      ElMessage.error('调试登录失败: ' + error.message)
    }
    // console.groupEnd()
  }
  // console.log('登录调试工具已加载')
}

// 增强调试信息
// console.log('=== 应用环境信息 ===')
// console.log('运行环境:', process.env.NODE_ENV)
// console.log('本地存储中的令牌:', localStorage.getItem('token') || '未找到')
// console.log('本地存储中的用户名:', localStorage.getItem('username') || '未找到')
// console.log('本地存储中的用户信息:', localStorage.getItem('userInfo') || '未找到')

// 将 Vue 应用实例暴露到全局，以便调试
if (process.env.NODE_ENV === 'development') {
  window._vueApp = app
  window._pinia = pinia
  window._router = router
  // console.log('调试变量已挂载到全局')
}

// console.log('正在挂载应用...')
