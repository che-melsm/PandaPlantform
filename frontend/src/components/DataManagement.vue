<template>
  <div class="data-management">
    <el-card v-loading="loading">
      <div class="header">
        <div class="title">数据管理</div>
        <div class="actions">
          <el-button type="primary" @click="showUploadDialog">
            <el-icon>
              <UploadFilled />
            </el-icon>
            上传数据
          </el-button>
        </div>
      </div>

      <div class="filter-form">
        <el-form :model="filterForm" inline>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="时间范围">
                <el-date-picker v-model="filterForm.dateRange" type="daterange" range-separator="至"
                  start-placeholder="开始日期" end-placeholder="结束日期" @change="handleFilterChange" style="width: 100%" />
              </el-form-item>
            </el-col>

            <el-col :span="6">
              <el-form-item label="数据类型">
                <el-select v-model="filterForm.dataType" placeholder="选择数据类型" @change="handleFilterChange"
                  style="width: 100%">
                  <el-option label="全部" value="" />
                  <el-option label="图片" value="image" />
                  <el-option label="视频" value="video" />
                </el-select>
              </el-form-item>
            </el-col>

            <el-col :span="6">
              <el-form-item label="分析状态">
                <el-select v-model="filterForm.analysisStatus" placeholder="选择分析状态" @change="handleFilterChange"
                  style="width: 100%">
                  <el-option label="全部" value="" />
                  <el-option label="待分析" value="pending" />
                  <el-option label="分析中" value="processing" />
                  <el-option label="已完成" value="completed" />
                  <el-option label="失败" value="failed" />
                </el-select>
              </el-form-item>
            </el-col>

            <el-col :span="4">
              <el-form-item>
                <el-button type="primary" @click="handleFilterChange">筛选</el-button>
                <el-button @click="resetFilter">重置</el-button>
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </div>

      <!-- 批量操作栏 -->
      <div v-if="hasSelection" class="batch-actions">
        <span class="selection-info">已选择 {{ selectedRows.length }} 项</span>
        <el-button type="danger" @click="handleBatchDelete">
          <el-icon>
            <Delete />
          </el-icon>
          批量删除
        </el-button>
      </div>

      <el-table v-loading="loading" element-loading-text="加载中..." element-loading-spinner="el-icon-loading"
        element-loading-background="rgba(255, 255, 255, 0.7)" :data="pagedUserData" style="width: 100%"
        @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" />
        <el-table-column prop="title" label="标题" min-width="150" />
        <el-table-column prop="file_type" label="类型" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.file_type === 'image' ? 'primary' : 'success'">
              {{ scope.row.file_type === 'image' ? '图片' : '视频' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="capture_time" label="拍摄时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.capture_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="analysis_status" label="分析状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.analysis_status)">
              {{ getStatusText(scope.row.analysis_status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="camera_id" label="相机编号" width="180">
          <template #default="scope">
            {{ scope.row.camera_id }}
          </template>
        </el-table-column>
        <el-table-column v-if="isAdmin" prop="userId" label="所有者" width="120">
          <template #default="scope">
            <el-tag type="info">
              {{ getUsernameById(scope.row.userId) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" @click.stop="handleViewDetail(scope.row)">查看</el-button>
            <el-button type="primary" size="small" @click="handleAnalyze(scope.row)"
              :disabled="scope.row.analysis_status === 'processing'">
              分析
            </el-button>
            <el-button size="small" type="danger" @click.stop="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper" :total="userFilteredData.length"
          @size-change="handleSizeChange" @current-change="handleCurrentChange" />
      </div>

      <!-- 上传对话框 -->
      <el-dialog v-model="uploadDialogVisible" title="上传数据" width="600px" :close-on-click-modal="false"
        @close="handleUploadClose" @open="handleUploadOpen" :destroy-on-close="true">

        <!-- 上传模式选择 -->
        <div class="upload-mode-selection" style="margin-bottom: 20px;">
          <el-radio-group v-model="uploadMode" @change="handleUploadModeChange">
            <el-radio :label="'together'">文件和元数据一起上传</el-radio>
            <el-radio :label="'files_only'">仅上传文件</el-radio>
            <el-radio :label="'metadata_only'">仅上传元数据</el-radio>
          </el-radio-group>
        </div>

        <el-form v-if="uploadDialogVisible" ref="uploadFormRef" :model="uploadForm" :rules="uploadRules"
          label-width="100px">
          <!-- 文件夹选择 (一起上传和仅文件模式) -->
          <el-form-item v-if="uploadMode !== 'metadata_only'" label="选择文件夹" prop="folder">
            <div class="folder-upload">
              <input type="file" webkitdirectory directory style="display: none" @change="handleFolderSelect"
                ref="folderInput" accept=".jpg,.jpeg,.png,.mp4,.mov,.avi" />
              <el-button type="primary" @click="triggerFolderSelect">选择文件夹</el-button>
              <div class="el-upload__tip">
                支持jpg、png格式图片或mp4、mov、avi格式视频
              </div>
              <div v-if="uploadForm.folder_name" class="el-upload__tip">
                已选择文件夹：{{ uploadForm.folder_name }}
              </div>
              <div v-if="fileList.length > 0" class="file-list">
                <div v-for="file in fileList" :key="file.uid" class="file-item">
                  <el-icon>
                    <Document />
                  </el-icon>
                  <span>{{ file.name }}</span>
                  <el-button type="danger" size="small" @click="handleFileRemove(file)">删除</el-button>
                </div>
              </div>
            </div>
          </el-form-item>

          <!-- 文件夹名称输入 (仅元数据模式) -->
          <el-form-item v-if="uploadMode === 'metadata_only'" label="文件夹名称" prop="folder_name_input">
            <el-input v-model="uploadForm.folder_name_input" placeholder="请输入要匹配的文件夹名称">
              <template #append>
                <el-button @click="checkExistingFiles">检查文件</el-button>
              </template>
            </el-input>
            <div class="el-upload__tip">
              系统将查找该文件夹中缺少元数据的文件
            </div>
            <div v-if="existingFilesInfo" class="existing-files-info">
              <el-alert :title="`找到 ${existingFilesInfo.count} 个需要补充元数据的文件`" type="info" :closable="false" show-icon />
            </div>
          </el-form-item>

          <!-- 元数据文件选择 (一起上传和仅元数据模式) -->
          <el-form-item v-if="uploadMode !== 'files_only'" label="元数据文件" prop="metadata">
            <el-upload ref="metadataUploadRef" action="#" :auto-upload="false" :show-file-list="true" :limit="1"
              accept=".json,.xlsx,.xls" :on-change="handleMetadataChange" :on-remove="handleMetadataRemove"
              :file-list="metadataList">
              <template #trigger>
                <el-button type="primary">选择元数据</el-button>
              </template>
              <template #tip>
                <div class="el-upload__tip">
                  上传JSON或Excel格式的元数据文件
                </div>
              </template>
            </el-upload>
          </el-form-item>

          <el-form-item label="描述">
            <el-input v-model="uploadForm.description" type="textarea" :rows="3" placeholder="请输入描述信息" />
          </el-form-item>
        </el-form>

        <template #footer>
          <span class="dialog-footer">
            <el-button @click="handleUploadClose">取消</el-button>
            <el-button type="primary" :loading="uploading" @click="submitUpload">
              {{ getUploadButtonText() }}
            </el-button>
          </span>
        </template>
      </el-dialog>

      <!-- 上传进度对话框 -->
      <el-dialog v-model="progressVisible" title="上传进度" width="400px" :close-on-click-modal="false" :show-close="false">
        <div class="upload-progress">
          <el-progress :percentage="uploadProgress" :status="uploadProgress === 100 ? 'success' : ''" />
          <div class="progress-text">
            {{ uploadProgress === 100 ? '上传完成' : '正在上传...' }}
          </div>
        </div>
      </el-dialog>

      <!-- 数据详情对话框 -->
      <DataDetail v-model="detailVisible" :data="selectedData" @analysis-complete="handleAnalysisComplete"
        @delete-data="handleDataDeleted" />
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { UploadFilled, Document, Delete } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import DataDetail from './DataDetail.vue'
import { useUserStore } from '../store/modules/user'
import { useDataStore } from '../store/modules/data'
import { uploadMediaFolder } from '@/utils/api'
import api from '@/utils/api'

export default {
  name: 'DataManagement',
  components: {
    UploadFilled,
    Document,
    Delete,
    DataDetail
  },
  emits: ['analysis-task-created', 'analysis-task-completed', 'data-point-added'],
  setup(props, { emit }) {
    const userStore = useUserStore()
    const dataStore = useDataStore()

    // 修改这里，从函数调用改为属性访问
    const isAdmin = computed(() => userStore.userInfo?.isAdmin || false)
    const currentUserId = computed(() => userStore.userInfo?.id || null)

    const loading = ref(false)
    const uploadDialogVisible = ref(false)
    const uploadFormRef = ref(null)
    const metadataUploadRef = ref(null)

    // 使用计算属性获取数据
    const filteredData = computed(() => dataStore.allData)

    const filterForm = ref({
      dateRange: [],
      dataType: '',
      analysisStatus: ''
    })

    // 根据当前用户与筛选条件过滤数据
    const userFilteredData = computed(() => {
      const base = isAdmin.value
        ? dataStore.allData
        : dataStore.getUserData(currentUserId.value)

      if (!base || base.length === 0) return []

      // 解析筛选条件
      const [start, end] = filterForm.value.dateRange || []
      const typeFilter = (filterForm.value.dataType || '').trim() // '' | 'image' | 'video'
      const statusFilter = (filterForm.value.analysisStatus || '').trim() // '' | 'pending' | 'processing' | 'completed' | 'failed'

      return base.filter(item => {
        // 时间范围
        if (start && end) {
          const ts = new Date(item.timestamp || item.created_at || item.capture_time)
          if (!(ts >= start && ts <= end)) return false
        }

        // 数据类型
        if (typeFilter) {
          const t = (item.type || item.file_type || '').toString().toLowerCase()
          const normalized = t.startsWith('image') ? 'image' : (t.startsWith('video') ? 'video' : t)
          if (normalized !== typeFilter) return false
        }

        // 分析状态
        if (statusFilter) {
          const s = (item.analysis_status || '').toString().toLowerCase()
          if (s !== statusFilter) return false
        }

        return true
      })
    })

    const selectedRows = ref([])
    const hasSelection = computed(() => selectedRows.value.length > 0)
    const currentPage = ref(1)
    const pageSize = ref(10)

    const pagedUserData = computed(() => {
      const start = (currentPage.value - 1) * pageSize.value
      const end = start + pageSize.value
      return userFilteredData.value.slice(start, end)
    })

    // 上传表单数据
    const uploadForm = ref({
      title: '',
      file: null,
      metadata: null,
      folder_name: '',
      folder_name_input: '', // 仅元数据模式的文件夹名称输入
      location: '',
      description: ''
    })

    const fileList = ref([])
    const metadataList = ref([])
    const metadataFile = ref(null)

    // 上传模式相关
    const uploadMode = ref('together') // together, files_only, metadata_only
    const existingFilesInfo = ref(null)

    // 上传表单验证规则
    const uploadRules = {
      title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
      file: [{ required: true, message: '请选择文件', trigger: 'change' }]
    }

    // 上传状态
    const progressVisible = ref(false)
    const uploading = ref(false)
    const uploadProgress = ref(0)

    // 自动刷新定时器
    const refreshTimer = ref(null)

    // 在组件挂载时加载数据
    onMounted(async () => {
      try {
        loading.value = true
        await dataStore.loadDataFromApi()  // 加载所有数据，不按用户过滤
        // 同步任务，避免初次进入显示为"未分析"  
        await dataStore.loadTasksFromApi(currentUserId.value)

        // 启动自动刷新，每60秒刷新一次数据
        refreshTimer.value = setInterval(async () => {
          try {
            await dataStore.loadDataFromApi()
            await dataStore.loadTasksFromApi(currentUserId.value)
            console.log('数据自动刷新完成')
          } catch (error) {
            console.warn('自动刷新失败:', error)
          }
        }, 60000) // 60秒

      } catch (error) {
        console.error('加载数据失败:', error)
        ElMessage.error('加载数据失败，请稍后重试')
      } finally {
        loading.value = false
      }
    })

    // 组件卸载时清除定时器
    onUnmounted(() => {
      if (refreshTimer.value) {
        clearInterval(refreshTimer.value)
        refreshTimer.value = null
        console.log('数据管理组件卸载，清除自动刷新定时器')
      }
    })

    // 文件上传前的验证
    const beforeUpload = (file) => {
      const isImage = file.type.startsWith('image/')
      const isVideo = file.type.startsWith('video/')
      const isLt10M = file.size / 1024 / 1024 < 10

      if (!isImage && !isVideo) {
        ElMessage.error('只能上传图片或视频文件！')
        return false
      }
      if (!isLt10M) {
        ElMessage.error('文件大小不能超过10MB！')
        return false
      }
      return true
    }

    // 处理上传进度
    const handleUploadProgress = (event) => {
      uploading.value = true
      progressVisible.value = true
      uploadProgress.value = Math.round(event.percent)
    }

    // 处理上传成功
    const handleUploadSuccess = async (response) => {
      uploading.value = false
      progressVisible.value = false
      uploadProgress.value = 0

      if (response.code === 200) {
        ElMessage.success('文件上传成功')
        // 重置表单
        uploadForm.value = {
          title: '',
          file: null,
          description: '',
          location: ''
        }
        // 关闭对话框
        uploadDialogVisible.value = false

        // 等待一小段时间后刷新数据
        setTimeout(async () => {
          try {
            await dataStore.loadDataFromApi()
          } catch (error) {
            console.error('刷新数据列表失败:', error)
            ElMessage.error('刷新数据列表失败，请手动刷新页面')
          }
        }, 1000)
      } else {
        ElMessage.error(response.message || '上传失败')
      }
    }

    // 处理上传失败
    const handleUploadError = (error) => {
      console.error('上传失败:', error)
      uploading.value = false
      progressVisible.value = false
      uploadProgress.value = 0
      ElMessage.error('文件上传失败，请重试')
    }

    // 处理文件选择
    const handleFileChange = (file) => {
      // 获取文件的相对路径
      const relativePath = file.raw.webkitRelativePath;
      if (relativePath) {
        // 从相对路径中提取文件夹名称（第一级目录）
        const folderName = relativePath.split('/')[0];
        if (folderName && !uploadForm.value.folder_name) {
          uploadForm.value.folder_name = folderName;
        }
      }

      // 验证文件类型
      const isImage = /\.(jpg|jpeg|png)$/i.test(file.name);
      const isVideo = /\.(mp4|mov|avi)$/i.test(file.name);

      if (!isImage && !isVideo) {
        ElMessage.warning(`文件 ${file.name} 格式不支持`);
        return false;
      }

      // 添加到文件列表
      if (!fileList.value.some(f => f.uid === file.uid)) {
        fileList.value.push(file);
      }
    };

    // 处理文件移除
    const handleFileRemove = (file) => {
      const index = fileList.value.findIndex(f => f.uid === file.uid);
      if (index !== -1) {
        fileList.value.splice(index, 1);
      }
      // 如果文件列表为空，清空文件夹名称
      if (fileList.value.length === 0) {
        uploadForm.value.folder_name = '';
      }
    };

    // 处理元数据文件选择
    const handleMetadataChange = (file) => {
      if (file) {
        metadataList.value = [file];
        metadataFile.value = file.raw;
      }
    };

    // 处理元数据文件移除
    const handleMetadataRemove = () => {
      metadataList.value = [];
      metadataFile.value = null;
    };

    // 提交上传
    const submitUpload = async () => {
      try {
        // 根据上传模式进行不同的验证和处理
        if (uploadMode.value === 'metadata_only') {
          return await submitMetadataOnly()
        } else if (uploadMode.value === 'files_only') {
          return await submitFilesOnly()
        } else {
          return await submitTogether()
        }
      } catch (error) {
        console.error('上传失败:', error)
        ElMessage.error('上传失败：' + (error.message || '未知错误'))
      } finally {
        uploading.value = false
      }
    }

    // 仅上传元数据
    const submitMetadataOnly = async () => {
      if (!uploadForm.value.folder_name_input) {
        ElMessage.error('请输入文件夹名称')
        return
      }
      if (!metadataFile.value) {
        ElMessage.error('请选择元数据文件')
        return
      }

      uploading.value = true
      const formData = new FormData()
      formData.append('folder_name', uploadForm.value.folder_name_input)
      formData.append('metadata', metadataFile.value)

      await api.post('/media/media-files/upload_metadata_and_match/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })

      ElMessage.success('元数据匹配成功')
      uploadDialogVisible.value = false
      await dataStore.loadDataFromApi()
    }

    // 仅上传文件
    const submitFilesOnly = async () => {
      if (!fileList.value || fileList.value.length === 0) {
        ElMessage.error('请选择要上传的文件')
        return
      }
      if (!uploadForm.value.folder_name) {
        ElMessage.error('未能获取文件夹名称，请重新选择文件夹')
        return
      }

      uploading.value = true
      const formData = new FormData()
      formData.append('folder_name', uploadForm.value.folder_name)

      fileList.value.forEach(file => {
        const relativePath = file.webkitRelativePath || file.name
        formData.append('files', file.raw, relativePath)
      })

      await api.post('/media/media-files/upload_files_only/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })

      ElMessage.success('文件上传成功')
      uploadDialogVisible.value = false
      await dataStore.loadDataFromApi()
    }

    // 一起上传文件和元数据
    const submitTogether = async () => {
      // 验证是否选择了文件
      if (!fileList.value || fileList.value.length === 0) {
        ElMessage.error('请选择要上传的文件')
        return
      }

      // 验证是否有文件夹名称
      if (!uploadForm.value.folder_name) {
        ElMessage.error('未能获取文件夹名称，请重新选择文件夹')
        return
      }

      // 创建FormData
      const formData = new FormData()

      // 添加文件夹信息
      formData.append('folder_name', uploadForm.value.folder_name)
      if (uploadForm.value.description) {
        formData.append('description', uploadForm.value.description)
      }

      // 添加所有文件
      fileList.value.forEach(file => {
        const relativePath = file.webkitRelativePath || file.name
        formData.append('folder', file.raw, relativePath)
      })

      // 如果存在元数据文件，直接添加文件对象
      if (metadataFile.value) {
        formData.append('metadata', metadataFile.value)
      }

      // 显示上传进度对话框
      progressVisible.value = true
      uploading.value = true
      uploadProgress.value = 0

      // 调用上传接口
      await uploadMediaFolder(formData)

      // 更新进度
      uploadProgress.value = 100

      // 显示上传结果
      ElMessage.success('文件上传成功')

      // 关闭对话框
      uploadDialogVisible.value = false

      // 重置表单和进度
      resetUploadForm()
      progressVisible.value = false
      uploading.value = false
      uploadProgress.value = 0

      // 刷新数据列表
      await dataStore.loadDataFromApi()
    }

    const handleFilterChange = () => {
      currentPage.value = 1
    }

    const resetFilter = () => {
      filterForm.value = {
        dateRange: [],
        dataType: '',
        analysisStatus: ''
      }
      handleFilterChange()
    }

    const handleRowClick = (row) => {
      selectedData.value = row
      detailVisible.value = true
    }

    const handleSelectionChange = (selection) => {
      selectedRows.value = selection
    }

    const handleViewDetail = async (row) => {
      try {
        // 使用store的方法获取详情
        const detailData = await dataStore.getDataDetail(row.id)
        if (detailData) {
          selectedData.value = detailData
          detailVisible.value = true
        }
      } catch (error) {
        console.error('获取详情失败:', error)
        ElMessage.error('获取详情失败，请重试')
      }
    }

    const handleAnalyze = async (row) => {
      if (row.analysis_status === 'processing') {
        ElMessage.warning('该数据已在分析中，请等待完成')
        return
      }

      try {
        // 使用store的方法创建分析任务
        await dataStore.createAnalysisTask({
          media_file_id: row.id,
          task_type: 'detection'
        })

        ElMessage.success('分析任务已创建')

        // 更新数据状态
        await dataStore.loadDataFromApi()
      } catch (error) {
        console.error('创建分析任务失败:', error)
        ElMessage.error('创建分析任务失败，请重试')
        // 恢复状态
        row.analysis_status = 'idle'
      }
    }

    const handleDelete = (row) => {
      ElMessageBox.confirm(
        '确定要删除这条数据吗？此操作不可恢复。',
        '警告',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        deleteData(row.id)
      }).catch(() => {
        // 用户取消删除
      })
    }

    const handleSizeChange = (val) => {
      pageSize.value = val
    }

    const handleCurrentChange = (val) => {
      currentPage.value = val
    }

    // 数据详情相关
    const detailVisible = ref(false)
    const selectedData = ref(null)

    const handleAnalysisComplete = (result) => {
      // 找到对应的分析任务
      const task = dataStore.analysisTasks.find(t =>
        t.media_file_id === selectedData.value.id &&
        t.status === 'processing'
      )

      if (task) {
        // 更新任务状态
        dataStore.updateTaskStatus(task.id, 'completed', 100, result)

        // 发送事件通知分析页面更新任务状态
        emit('analysis-task-completed', {
          id: selectedData.value.id,
          result: result,
          latitude: selectedData.value.latitude,
          longitude: selectedData.value.longitude
        })
      }
    }

    const handleDataDeleted = (id) => {
      // 删除数据
      deleteData(id, false)
    }

    // 用户缓存
    const userCache = ref({})

    // 根据用户ID获取用户名
    const getUsernameById = (userId) => {
      // 如果已缓存，直接返回
      if (userCache.value[userId]) {
        return userCache.value[userId]
      }

      // 如果是当前用户，返回当前用户名
      if (userId === currentUserId.value) {
        return userStore.userInfo?.username || userId
      }

      // 返回用户ID（可以在后台异步加载用户信息）
      return `用户${userId}`
    }

    const deleteData = async (id, showMessage = true) => {
      try {
        // 执行删除操作
        await dataStore.deleteData(id)

        if (showMessage) {
          ElMessage.success('数据及相关任务已删除')
        }

        // 关闭详情对话框如果正在显示
        if (selectedData.value && selectedData.value.id === id) {
          detailVisible.value = false
        }

        // 更新数据过滤状态，确保界面立即刷新
        handleFilterChange()

      } catch (error) {
        console.error('删除失败:', error)
        if (showMessage) {
          // 使用error.message来显示更具体的错误信息
          ElMessage.error(error.message || '删除失败，请重试')
        }
        throw error
      }
    }

    // 格式化日期时间
    const formatDateTime = (timestamp) => {
      if (!timestamp) {
        return '未知时间'
      }
      try {
        // 如果已经是字符串格式，直接返回
        if (typeof timestamp === 'string') {
          return timestamp
        }
        // 如果是日期对象，格式化
        const date = new Date(timestamp)
        const formatted = date.toLocaleString('zh-CN', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit',
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit'
        })
        return formatted
      } catch (error) {
        console.error('格式化时间出错:', error)
        return '未知时间'
      }
    }

    // 获取状态类型
    const getStatusType = (status) => {
      const statusMap = {
        'pending': 'info',
        'processing': 'warning',
        'completed': 'success',
        'failed': 'danger'
      }
      return statusMap[status] || 'info'
    }

    // 强制刷新数据（用于调试）
    const forceRefreshData = async () => {
      try {
        console.log('=== 强制刷新数据开始 ===')
        loading.value = true

        // 清除当前数据
        dataStore.allData = []

        // 重新加载
        await dataStore.loadDataFromApi()  // 加载所有数据
        await dataStore.loadTasksFromApi(currentUserId.value)

        console.log('刷新后的数据:', {
          总数: dataStore.allData.length,
          前3个文件: dataStore.allData.slice(0, 3).map(item => ({
            title: item.title,
            analysis_status: item.analysis_status,
            id: item.id
          }))
        })

        ElMessage.success('数据已强制刷新')
      } catch (error) {
        console.error('强制刷新失败:', error)
        ElMessage.error('刷新失败')
      } finally {
        loading.value = false
      }
    }

    // 获取状态文本
    const getStatusText = (status) => {
      const statusMap = {
        'pending': '待分析',
        'processing': '分析中',
        'completed': '已完成',
        'failed': '失败'
      }
      return statusMap[status] || '未知'
    }

    // 显示上传对话框
    const showUploadDialog = () => {
      if (!uploadDialogVisible.value) {
        uploadDialogVisible.value = true;
      }
    };

    const handleUploadClose = () => {
      uploadDialogVisible.value = false;
      progressVisible.value = false;
      uploading.value = false;
      uploadProgress.value = 0;
      resetUploadForm();
    };

    const handleUploadOpen = () => {
      // 重置表单
      resetUploadForm();
    };

    const resetUploadForm = () => {
      uploadForm.value = {
        folder_name: '',
        description: ''
      };
      fileList.value = [];
      if (uploadFormRef.value) {
        uploadFormRef.value.resetFields();
      }
      if (folderInput.value) {
        folderInput.value.value = '';
      }
    };

    const folderInput = ref(null)

    const triggerFolderSelect = () => {
      folderInput.value?.click()
    }

    const handleFolderSelect = (event) => {
      const files = event.target.files;
      if (files.length > 0) {
        // 检查文件数量是否超过限制（假设后端限制为200个文件）
        if (files.length > 200) {
          ElMessage.error('选择的文件数量超过限制（最多200个文件）');
          return;
        }

        // 获取文件夹名称
        const firstFile = files[0];
        const folderPath = firstFile.webkitRelativePath;
        const folderName = folderPath.split('/')[0];
        uploadForm.value.folder_name = folderName;

        // 清空现有文件列表
        fileList.value = [];

        // 处理所有文件
        Array.from(files).forEach(file => {
          // 验证文件类型
          const isImage = /\.(jpg|jpeg|png)$/i.test(file.name);
          const isVideo = /\.(mp4|mov|avi)$/i.test(file.name);

          if (isImage || isVideo) {
            const fileObj = {
              raw: file,
              name: file.name,
              size: file.size,
              type: file.type,
              uid: Date.now() + '_' + Math.random().toString(36).slice(2),
              status: 'ready',
              percentage: 0,
              webkitRelativePath: file.webkitRelativePath // 添加相对路径
            };
            fileList.value.push(fileObj);
          }
        });
      }
    };

    // 格式化位置信息
    const formatLocation = (location) => {
      if (!location) {
        return '未知位置'
      }
      try {
        // 如果location是字符串，尝试解析
        if (typeof location === 'string') {
          const [longitude, latitude] = location.split(',').map(Number)
          if (!isNaN(longitude) && !isNaN(latitude)) {
            return `${latitude.toFixed(6)}, ${longitude.toFixed(6)}`
          }
        }
        // 如果location是对象
        if (typeof location === 'object') {
          if (location.latitude && location.longitude) {
            return `${location.latitude.toFixed(6)}, ${location.longitude.toFixed(6)}`
          }
          // 如果对象中有单独的latitude和longitude字段
          if (location.latitude !== undefined && location.longitude !== undefined) {
            return `${location.latitude.toFixed(6)}, ${location.longitude.toFixed(6)}`
          }
        }
        return '未知位置'
      } catch (error) {
        console.error('格式化位置出错:', error)
        return '未知位置'
      }
    }

    // 上传模式相关方法
    const handleUploadModeChange = () => {
      // 重置表单数据
      uploadForm.value.folder_name = ''
      uploadForm.value.folder_name_input = ''
      fileList.value = []
      metadataList.value = []
      existingFilesInfo.value = null
    }

    const getUploadButtonText = () => {
      if (uploading.value) return '上传中...'

      switch (uploadMode.value) {
        case 'together':
          return '开始上传'
        case 'files_only':
          return '上传文件'
        case 'metadata_only':
          return '匹配元数据'
        default:
          return '开始上传'
      }
    }

    const checkExistingFiles = async () => {
      if (!uploadForm.value.folder_name_input) {
        ElMessage.warning('请输入文件夹名称')
        return
      }

      try {
        // 这里调用API检查文件夹中需要补充元数据的文件数量
        // 暂时模拟返回数据
        existingFilesInfo.value = {
          count: 5, // 模拟数据，实际应该从API获取
          files: []
        }
        ElMessage.success('检查完成')
      } catch (error) {
        ElMessage.error('检查文件失败')
        console.error('检查文件失败:', error)
      }
    }

    // 批量删除
    const handleBatchDelete = () => {
      if (selectedRows.value.length === 0) {
        ElMessage.warning('请先选择要删除的数据')
        return
      }

      ElMessageBox.confirm(
        `确定要删除选中的 ${selectedRows.value.length} 条数据吗？此操作不可恢复。`,
        '批量删除警告',
        {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning',
          distinguishCancelAndClose: true
        }
      ).then(async () => {
        try {
          loading.value = true
          const ids = selectedRows.value.map(row => row.id)

          // 调用批量删除API
          await api.post('/media/media-files/bulk_delete/', { ids })

          ElMessage.success(`成功删除 ${ids.length} 条数据`)

          // 清空选中状态
          selectedRows.value = []

          // 刷新数据列表
          await dataStore.loadDataFromApi()

          // 如果当前页没有数据了，跳转到上一页
          if (pagedUserData.value.length === 0 && currentPage.value > 1) {
            currentPage.value--
          }
        } catch (error) {
          console.error('批量删除失败:', error)
          ElMessage.error('批量删除失败：' + (error.message || '未知错误'))
        } finally {
          loading.value = false
        }
      }).catch((action) => {
        // 用户取消删除或关闭对话框
        if (action === 'cancel') {
          ElMessage.info('已取消删除')
        }
      })
    }

    return {
      filterForm,
      detailVisible,
      selectedData,
      uploadDialogVisible,
      uploadForm,
      uploadRules,
      uploadMode,
      existingFilesInfo,
      selectedRows,
      hasSelection,
      filteredData,
      userFilteredData,
      formatDateTime,
      getStatusType,
      getStatusText,
      forceRefreshData,
      handleFilterChange,
      resetFilter,
      handleRowClick,
      handleSelectionChange,
      handleViewDetail,
      pagedUserData,
      handleSizeChange,
      handleCurrentChange,
      handleAnalysisComplete,
      handleDataDeleted,
      getUsernameById,
      isAdmin,
      beforeUpload,
      handleUploadProgress,
      handleUploadSuccess,
      handleUploadError,
      handleAnalyze,
      handleDelete,
      submitUpload,
      handleUploadClose,
      handleUploadOpen,
      uploading,
      uploadProgress,
      progressVisible,
      showUploadDialog,
      currentPage,
      pageSize,
      loading,
      metadataUploadRef,
      handleFileChange,
      handleFileRemove,
      handleMetadataChange,
      handleMetadataRemove,
      uploadFormRef,
      fileList,
      metadataList,
      folderInput,
      triggerFolderSelect,
      handleFolderSelect,
      formatLocation,
      handleUploadModeChange,
      getUploadButtonText,
      checkExistingFiles,
      handleBatchDelete,
      Document
    }
  }
}
</script>

<style scoped>
.data-management {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.title {
  font-size: 18px;
  font-weight: bold;
}

.actions {
  display: flex;
  gap: 10px;
}

.filter-form {
  margin-bottom: 20px;
}

.batch-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding: 12px 16px;
  background-color: #f0f9ff;
  border: 1px solid #bfdbfe;
  border-radius: 4px;
}

.selection-info {
  font-size: 14px;
  color: #1e40af;
  font-weight: 500;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

/* 上传对话框样式 */
.upload-demo {
  text-align: center;
}

.el-upload__text {
  margin-top: 10px;
  color: #606266;
}

.el-upload__text em {
  color: #409EFF;
  font-style: normal;
}

.el-upload__tip {
  font-size: 12px;
  color: #909399;
  margin-top: 10px;
}

.dialog-footer {
  margin-top: 20px;
  text-align: right;
}

/* 禁用自动上传按钮 */
:deep(.el-upload-list__item-status-label) {
  display: none;
}

:deep(.el-upload-list__item .el-icon-upload-success) {
  display: none;
}

.upload-progress {
  text-align: center;
  padding: 20px 0;
}

.progress-text {
  margin-top: 10px;
  color: #606266;
}

.folder-upload {
  width: 100%;
}

.file-list {
  margin-top: 10px;
  max-height: 200px;
  overflow-y: auto;
}

.file-item {
  display: flex;
  align-items: center;
  padding: 5px;
  border-bottom: 1px solid #eee;
}

.file-item .el-icon {
  margin-right: 8px;
}

.file-item span {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-item .el-button {
  margin-left: 8px;
}

/* 修复筛选下拉选中项不显示文字的问题（可能被全局样式覆盖为透明） */
::deep(.el-select .el-input__wrapper) {
  color: #303133;
}

::deep(.el-select .el-select__selected-item) {
  color: #303133 !important;
}

/* 占位符颜色保持可见 */
::deep(.el-select .el-input__inner::placeholder) {
  color: #909399;
}

/* 兼容某些主题将选中内容隐藏为 is-hidden/is-transparent 的情况 */
::deep(.el-select .el-select__selected-item.el-select__input-wrapper.is-hidden) {
  display: flex !important;
}

::deep(.el-select .el-select__selected-item) {
  opacity: 1 !important;
  color: #303133 !important;
}

::deep(.el-select .el-select__placeholder.is-transparent) {
  opacity: 0 !important;
  /* 当有选中项时隐藏占位符 */
}
</style>