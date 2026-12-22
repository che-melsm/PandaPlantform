<template>
  <div class="create-task">
    <h2>创建分析任务</h2>
    <el-form :model="taskForm" :rules="rules" ref="taskFormRef" label-width="100px">
      <el-form-item label="媒体文件" prop="media_file_id">
        <el-select 
          v-model="taskForm.media_file_id" 
          placeholder="请选择媒体文件"
          filterable
          remote
          :remote-method="searchMediaFiles"
          :loading="loading"
        >
          <el-option
            v-for="file in mediaFiles"
            :key="file.id"
            :label="file.name"
            :value="file.id"
          >
            <span>{{ file.name }}</span>
            <span style="float: right; color: #8492a6; font-size: 13px">
              {{ formatFileSize(file.size) }}
            </span>
          </el-option>
        </el-select>
      </el-form-item>
      
      <el-form-item label="任务类型" prop="task_type">
        <el-select v-model="taskForm.task_type" placeholder="请选择任务类型">
          <el-option label="目标检测" value="detection"></el-option>
          <el-option label="图像分类" value="classification"></el-option>
          <el-option label="图像分割" value="segmentation"></el-option>
        </el-select>
      </el-form-item>
      
      <el-form-item>
        <el-button type="primary" @click="submitForm" :loading="submitting">
          创建任务
        </el-button>
        <el-button @click="resetForm">重置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { taskApi, mediaApi } from '@/api'

export default {
  name: 'CreateTask',
  setup() {
    const taskFormRef = ref(null)
    const loading = ref(false)
    const submitting = ref(false)
    const mediaFiles = ref([])
    
    const taskForm = reactive({
      media_file_id: '',
      task_type: 'detection'
    })
    
    const rules = {
      media_file_id: [
        { required: true, message: '请选择媒体文件', trigger: 'change' }
      ],
      task_type: [
        { required: true, message: '请选择任务类型', trigger: 'change' }
      ]
    }
    
    // 搜索媒体文件
    const searchMediaFiles = async (query) => {
      if (query) {
        loading.value = true
        try {
          const response = await mediaApi.getMediaFiles({ search: query })
          mediaFiles.value = response.data
        } catch (error) {
          console.error('获取媒体文件失败:', error)
          ElMessage.error('获取媒体文件失败')
        } finally {
          loading.value = false
        }
      }
    }
    
    // 格式化文件大小
    const formatFileSize = (size) => {
      if (size < 1024) {
        return size + ' B'
      } else if (size < 1024 * 1024) {
        return (size / 1024).toFixed(2) + ' KB'
      } else if (size < 1024 * 1024 * 1024) {
        return (size / (1024 * 1024)).toFixed(2) + ' MB'
      } else {
        return (size / (1024 * 1024 * 1024)).toFixed(2) + ' GB'
      }
    }
    
    // 提交表单
    const submitForm = async () => {
      if (!taskFormRef.value) return
      
      await taskFormRef.value.validate(async (valid) => {
        if (valid) {
          submitting.value = true
          try {
            await taskApi.createTask(taskForm)
            ElMessage.success('任务创建成功')
            resetForm()
          } catch (error) {
            console.error('创建任务失败:', error)
            ElMessage.error('创建任务失败')
          } finally {
            submitting.value = false
          }
        }
      })
    }
    
    // 重置表单
    const resetForm = () => {
      if (taskFormRef.value) {
        taskFormRef.value.resetFields()
      }
    }
    
    return {
      taskFormRef,
      taskForm,
      rules,
      loading,
      submitting,
      mediaFiles,
      searchMediaFiles,
      formatFileSize,
      submitForm,
      resetForm
    }
  }
}
</script>

<style scoped>
.create-task {
  padding: 20px;
  max-width: 600px;
  margin: 0 auto;
}

.el-select {
  width: 100%;
}
</style> 