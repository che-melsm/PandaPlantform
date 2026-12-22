<template>
  <div class="app-container">
    <router-view v-slot="{ Component }">
      <component :is="Component" />
    </router-view>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowDown } from '@element-plus/icons-vue'
import { useUserStore } from './store/modules/user'
import { checkServerStatus } from './utils/api'

export default {
  name: 'App',
  components: {
    ArrowDown
  },
  setup() {
    const router = useRouter()
    const userStore = useUserStore()
    const isConnected = ref(true)
    let statusCheckInterval = null

    // 定期检查服务器连接状态
    const checkConnection = async () => {
      try {
        const status = await checkServerStatus()
        isConnected.value = status
      } catch (error) {
        console.error('服务器状态检查失败:', error)
        isConnected.value = false
      }
    }

    // 处理下拉菜单命令
    const handleCommand = async (command) => {
      switch (command) {
        case 'settings':
          // 处理个人设置
          break
        case 'logout':
          // 处理退出登录
          await userStore.logout()
          ElMessage.success('已退出登录')
          await router.replace('/login')
          break
      }
    }

    onMounted(() => {
      userStore.checkLoginStatus()

      // 首次检查连接状态
      checkConnection()

      // 设置定期检查（每30秒）
      statusCheckInterval = setInterval(() => {
        checkConnection()
      }, 30000)
    })

    onBeforeUnmount(() => {
      // 清除定时器
      if (statusCheckInterval) {
        clearInterval(statusCheckInterval)
      }
    })

    return {
      userStore,
      handleCommand,
      isConnected
    }
  }
}
</script>

<style>
html,
body {
  margin: 0;
  padding: 0;
  height: 100%;
  width: 100%;
  overflow: hidden;
}

#app {
  height: 100%;
  width: 100%;
}

/* 确保所有内容区域都能正确滚动 */
.el-main {
  overflow-y: auto;
  overflow-x: hidden;
}

/* 优化表格在容器中的显示 */
.el-table {
  width: 100% !important;
}

/* 确保弹窗内容可以滚动 */
.el-dialog__body {
  max-height: 60vh;
  overflow-y: auto;
}
</style>
