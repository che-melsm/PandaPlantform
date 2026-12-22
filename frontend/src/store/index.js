import { createPinia } from 'pinia'
import { useUserStore } from './modules/user'
import { useDataStore } from './modules/data'

// 导出store实例
const pinia = createPinia()

export { useUserStore, useDataStore }
export default pinia

// 统一导出所有模块
export * from './modules/user' 