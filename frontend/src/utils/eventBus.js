import { ref } from 'vue'

// 创建一个简单的事件总线
class EventBus {
  constructor() {
    this.events = {}
  }

  // 监听事件
  on(eventName, callback) {
    if (!this.events[eventName]) {
      this.events[eventName] = []
    }
    this.events[eventName].push(callback)
  }

  // 移除事件监听
  off(eventName, callback) {
    if (!this.events[eventName]) return
    
    const index = this.events[eventName].indexOf(callback)
    if (index > -1) {
      this.events[eventName].splice(index, 1)
    }
  }

  // 触发事件
  emit(eventName, data) {
    if (!this.events[eventName]) return
    
    this.events[eventName].forEach(callback => {
      try {
        callback(data)
      } catch (error) {
        console.error(`Event "${eventName}" callback error:`, error)
      }
    })
  }

  // 清除所有监听器
  clear() {
    this.events = {}
  }
}

// 创建全局事件总线实例
export const eventBus = new EventBus()

// 定义常用事件类型
export const EventTypes = {
  DATA_DELETED: 'data:deleted',
  DATA_UPDATED: 'data:updated',
  DATA_CREATED: 'data:created',
  TASK_DELETED: 'task:deleted',
  TASK_UPDATED: 'task:updated',
  MAP_REFRESH: 'map:refresh',
  USER_LOGIN: 'user:login',
  USER_LOGOUT: 'user:logout'
}

// 数据同步状态
export const dataSyncState = ref({
  lastUpdated: Date.now(),
  isUpdating: false
})

// 触发数据同步更新
export const triggerDataSync = (eventType, data) => {
  dataSyncState.value.lastUpdated = Date.now()
  eventBus.emit(eventType, data)
  console.log(`[EventBus] 触发事件: ${eventType}`, data)
}

export default eventBus


