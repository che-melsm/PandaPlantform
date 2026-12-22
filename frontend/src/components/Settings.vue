<template>
  <div class="settings-wrapper">
    <!-- 错误提示区域 -->
    <div class="error-container">
      <el-alert v-if="networkError" title="无法连接到服务器，请检查网络连接或联系管理员" type="error" :closable="true"
        @close="networkError = false" class="error-alert" show-icon />
      <el-alert v-if="permissionError" title="您没有权限修改系统设置" type="error" :closable="true"
        @close="permissionError = false" class="error-alert" show-icon />
    </div>

    <div class="settings-container">
      <div class="settings-header">
        <h2>系统设置</h2>
      </div>

      <el-form :model="settings" label-width="120px" class="settings-form" v-loading="loading">
        <el-form-item label="系统名称">
          <el-input v-model="settings.systemName" placeholder="深度学习数据分析平台" />
        </el-form-item>

        <el-form-item label="默认分析模型">
          <el-select v-model="settings.defaultModel" placeholder="请选择默认分析模型" style="width: 100%">
            <el-option v-for="model in availableModels" :key="model.value" :label="model.label" :value="model.value" />
          </el-select>
        </el-form-item>

        <el-form-item label="自动分析">
          <el-switch v-model="settings.autoAnalysis" />
          <div class="form-item-help">
            <span class="help-text">启用后，上传新数据时将自动开始分析任务</span>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="saveSettings" :loading="saving">保存设置</el-button>
          <el-button @click="fetchSettings" :loading="loading">刷新</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>

</template>

<script>
import { reactive, ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSystemSettings, updateSystemSettings } from '../utils/api'

export default {
  name: 'SystemSettings',
  setup() {
    // 状态变量
    const settings = reactive({
      systemName: '深度学习数据分析平台',
      defaultModel: 'YOLOv5',
      autoAnalysis: false
    })

    const loading = ref(false)
    const saving = ref(false)
    const networkError = ref(false)
    const permissionError = ref(false)

    // 可用的分析模型
    const availableModels = [
      { label: 'YOLOv5', value: 'YOLOv5' },
      { label: 'ResNet50', value: 'ResNet50' },
      { label: 'EfficientNet', value: 'EfficientNet' }
    ]

    // 从后端获取设置
    const fetchSettings = async () => {
      loading.value = true
      networkError.value = false
      permissionError.value = false

      try {
        console.log('正在从后端获取系统设置...')
        const response = await getSystemSettings()

        // 更新本地设置
        Object.assign(settings, response)
        console.log('成功获取系统设置:', settings)
      } catch (error) {
        console.error('获取系统设置失败:', error)

        // 根据错误类型显示不同提示
        if (error.response?.status === 403) {
          permissionError.value = true
          ElMessage.error('没有权限查看系统设置')
        } else if (!error.response || error.code === 'ECONNREFUSED') {
          networkError.value = true
          ElMessage.error('无法连接到服务器，请检查网络连接')
        } else {
          ElMessage.error(`获取设置失败: ${error.message || '未知错误'}`)
        }
      } finally {
        loading.value = false
        saving.value = false
      }
    }

    // 保存设置到后端
    const saveSettings = async () => {
      saving.value = true
      networkError.value = false
      permissionError.value = false

      try {
        console.log('正在保存系统设置到后端...', settings)
        await updateSystemSettings(settings)

        ElMessage.success('设置保存成功')
        console.log('系统设置保存成功')

        // 更新全局状态
        window.localStorage.setItem('defaultAnalysisModel', settings.defaultModel)
        window.localStorage.setItem('autoAnalysis', settings.autoAnalysis)
      } catch (error) {
        console.error('保存系统设置失败:', error)

        // 根据错误类型显示不同提示
        if (error.response?.status === 403) {
          permissionError.value = true
          ElMessage.error('没有权限修改系统设置')
        } else if (!error.response || error.code === 'ECONNREFUSED') {
          networkError.value = true
          ElMessage.error('无法连接到服务器，请检查网络连接')
        } else {
          ElMessage.error(`保存设置失败: ${error.message || '未知错误'}`)
        }
      } finally {
        saving.value = false
        loading.value = false
      }
    }

    // 组件挂载时加载设置
    onMounted(() => {
      console.log('设置组件已挂载，开始获取系统设置')

      // 优先从本地存储加载默认值
      const storedModel = window.localStorage.getItem('defaultAnalysisModel')
      const storedAutoAnalysis = window.localStorage.getItem('autoAnalysis')

      if (storedModel) {
        settings.defaultModel = storedModel
      }

      // 如果本地存储中没有值，设置为 false
      if (storedAutoAnalysis === null) {
        settings.autoAnalysis = false
        window.localStorage.setItem('autoAnalysis', 'false')
      } else {
        settings.autoAnalysis = storedAutoAnalysis === 'true'
      }

      // 从后端获取完整设置
      fetchSettings()
    })

    // 组件卸载时输出日志
    onUnmounted(() => {
      console.log('Settings 组件已卸载')
      loading.value = false
      saving.value = false
    })

    return {
      settings,
      loading,
      saving,
      networkError,
      permissionError,
      availableModels,
      saveSettings,
      fetchSettings
    }
  }
}
</script>

<style scoped>
.error-container {
  margin-bottom: 20px;
}

.error-alert {
  margin-bottom: 8px;
}

.settings-container {
  padding: 20px;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.settings-header {
  margin-bottom: 30px;
}

.settings-header h2 {
  font-size: 20px;
  font-weight: 500;
  color: #303133;
  margin: 0;
}

.form-item-help {
  margin-top: 8px;
  font-size: 13px;
}

.help-text {
  color: #909399;
  line-height: 1.4;
}
</style>