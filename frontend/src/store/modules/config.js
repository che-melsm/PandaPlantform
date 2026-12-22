import { defineStore } from 'pinia'

export const useConfigStore = defineStore('config', {
  state: () => ({
    logoUrl: null,
    systemName: null,
  }),

  getters: {
    getLogoUrl: (state) => state.logoUrl,
    getSystemName: (state) => state.systemName,
  },

  actions: {
    setLogo(url) {
      this.logoUrl = url
    },
    setSystemName(name) {
      this.systemName = name
    },
    // 从配置文件或API加载配置
    async loadConfig() {
      try {
        // 这里可以从后端API获取配置
        // const response = await api.get('/config')
        // this.setLogo(response.data.logoUrl)
        // this.setSystemName(response.data.systemName)
      } catch (error) {
        console.error('加载配置失败:', error)
      }
    }
  }
}) 