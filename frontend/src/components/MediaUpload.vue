<template>
  <div class="media-upload">
    <!-- 上传模式选择 -->
    <el-card class="upload-mode-card" style="margin-bottom: 20px;">
      <template #header>
        <span>上传模式选择</span>
      </template>
      <el-radio-group v-model="uploadMode" @change="handleUploadModeChange">
        <el-radio :label="'together'">文件和元数据一起上传</el-radio>
        <el-radio :label="'separate'">分步上传（先文件后元数据）</el-radio>
        <el-radio :label="'metadata_only'">仅上传元数据（为已存在文件补充）</el-radio>
      </el-radio-group>
    </el-card>

    <!-- 一起上传模式 -->
    <el-card v-if="uploadMode === 'together'" class="upload-card">
      <template #header>
        <span>文件和元数据一起上传</span>
      </template>
      <el-form ref="uploadForm" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="文件夹名称" prop="folderName">
          <el-input v-model="form.folderName" placeholder="请输入文件夹名称"></el-input>
        </el-form-item>

        <el-form-item label="Excel文件">
          <el-upload ref="excelUpload" class="upload-demo" action="/api/media/media-files/upload_folder/"
            :on-preview="handlePreview" :on-remove="handleRemove" :before-remove="beforeRemove"
            :on-success="handleSuccess" :on-error="handleError" :file-list="excelFileList" :auto-upload="false"
            :data="form" multiple accept=".xlsx,.xls">
            <el-button size="small" type="primary">选择Excel文件</el-button>
            <template #tip>
              <div class="el-upload__tip">只能上传Excel文件</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item label="媒体文件">
          <el-upload ref="mediaUpload" class="upload-demo" action="/api/media/media-files/upload_folder/"
            :on-preview="handlePreview" :on-remove="handleRemove" :before-remove="beforeRemove"
            :on-success="handleSuccess" :on-error="handleError" :file-list="mediaFileList" :auto-upload="false"
            :data="form" multiple accept="image/*,video/*">
            <el-button size="small" type="primary">选择媒体文件</el-button>
            <template #tip>
              <div class="el-upload__tip">支持图片和视频文件</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="submitUpload">开始上传</el-button>
          <el-button @click="clearFiles">清空文件</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 分步上传模式 -->
    <div v-if="uploadMode === 'separate'">
      <!-- 第一步：上传文件 -->
      <el-card class="upload-card" style="margin-bottom: 20px;">
        <template #header>
          <span>第一步：仅上传文件</span>
        </template>
        <el-form ref="filesOnlyForm" :model="separateForm" :rules="separateRules" label-width="120px">
          <el-form-item label="文件夹名称" prop="folderName">
            <el-input v-model="separateForm.folderName" placeholder="请输入文件夹名称"></el-input>
          </el-form-item>

          <el-form-item label="媒体文件">
            <el-upload ref="separateMediaUpload" class="upload-demo" action="/api/media/media-files/upload_files_only/"
              :on-preview="handlePreview" :on-remove="handleSeparateRemove" :before-remove="beforeRemove"
              :on-success="handleFilesOnlySuccess" :on-error="handleError" :file-list="separateMediaFileList"
              :auto-upload="false" :data="separateForm" multiple accept="image/*,video/*">
              <el-button size="small" type="primary">选择媒体文件</el-button>
              <template #tip>
                <div class="el-upload__tip">支持图片和视频文件</div>
              </template>
            </el-upload>
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="submitFilesOnly" :loading="filesOnlyLoading">
              {{ filesOnlyLoading ? '上传中...' : '上传文件' }}
            </el-button>
            <el-button @click="clearSeparateFiles">清空文件</el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 第二步：上传元数据 -->
      <el-card class="upload-card" :class="{ 'disabled-card': !filesUploaded }">
        <template #header>
          <span>第二步：上传元数据并自动匹配</span>
          <el-tag v-if="!filesUploaded" type="info" style="margin-left: 10px;">需先完成文件上传</el-tag>
        </template>
        <el-form ref="metadataForm" :model="metadataForm" :rules="metadataRules" label-width="120px">
          <el-form-item label="文件夹名称">
            <el-input v-model="metadataForm.folderName" :disabled="true" placeholder="将自动匹配第一步的文件夹"></el-input>
          </el-form-item>

          <el-form-item label="元数据文件" prop="metadataFile">
            <el-upload ref="metadataUpload" class="upload-demo"
              action="/api/media/media-files/upload_metadata_and_match/" :on-preview="handlePreview"
              :on-remove="handleMetadataRemove" :before-remove="beforeRemove" :on-success="handleMetadataSuccess"
              :on-error="handleError" :file-list="metadataFileList" :auto-upload="false" :data="metadataForm"
              :disabled="!filesUploaded" accept=".xlsx,.xls,.json">
              <el-button size="small" type="primary" :disabled="!filesUploaded">选择元数据文件</el-button>
              <template #tip>
                <div class="el-upload__tip">支持Excel文件或JSON文件</div>
              </template>
            </el-upload>
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="submitMetadata" :loading="metadataLoading" :disabled="!filesUploaded">
              {{ metadataLoading ? '匹配中...' : '上传元数据并匹配' }}
            </el-button>
            <el-button @click="clearMetadataFiles" :disabled="!filesUploaded">清空元数据</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>

    <!-- 仅上传元数据模式 -->
    <el-card v-if="uploadMode === 'metadata_only'" class="upload-card">
      <template #header>
        <span>仅上传元数据（为已存在文件补充）</span>
      </template>
      <el-form ref="metadataOnlyForm" :model="metadataOnlyForm" :rules="metadataOnlyRules" label-width="120px">
        <el-form-item label="文件夹名称" prop="folderName">
          <el-input v-model="metadataOnlyForm.folderName" placeholder="请输入要匹配的文件夹名称"></el-input>
          <div class="form-tip">系统将查找该文件夹中缺少元数据的文件</div>
        </el-form-item>

        <el-form-item label="元数据文件" prop="metadataFile">
          <el-upload ref="metadataOnlyUpload" class="upload-demo"
            action="/api/media/media-files/upload_metadata_and_match/" :on-preview="handlePreview"
            :on-remove="handleMetadataOnlyRemove" :before-remove="beforeRemove" :on-success="handleMetadataOnlySuccess"
            :on-error="handleError" :file-list="metadataOnlyFileList" :auto-upload="false" :data="metadataOnlyForm"
            accept=".xlsx,.xls,.json">
            <el-button size="small" type="primary">选择元数据文件</el-button>
            <template #tip>
              <div class="el-upload__tip">支持Excel文件或JSON文件</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="submitMetadataOnly" :loading="metadataOnlyLoading">
            {{ metadataOnlyLoading ? '匹配中...' : '上传元数据并匹配' }}
          </el-button>
          <el-button @click="clearMetadataOnlyFiles">清空文件</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 上传结果显示 -->
    <el-card v-if="uploadResult" class="result-card" style="margin-top: 20px;">
      <template #header>
        <span>上传结果</span>
      </template>
      <div>
        <p><strong>状态：</strong>{{ uploadResult.success ? '成功' : '失败' }}</p>
        <p><strong>消息：</strong>{{ uploadResult.message }}</p>
        <div v-if="uploadResult.details">
          <p><strong>详细信息：</strong></p>
          <ul>
            <li v-if="uploadResult.details.matched_count !== undefined">
              匹配的文件数量：{{ uploadResult.details.matched_count }}
            </li>
            <li v-if="uploadResult.details.total_metadata !== undefined">
              元数据总数：{{ uploadResult.details.total_metadata }}
            </li>
            <li v-if="uploadResult.details.unmatched_metadata && uploadResult.details.unmatched_metadata.length > 0">
              未匹配的元数据：{{ uploadResult.details.unmatched_metadata.join(', ') }}
            </li>
          </ul>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
export default {
  name: 'MediaUpload',
  data() {
    return {
      uploadMode: 'together', // together: 一起上传, separate: 分步上传
      // 一起上传的表单数据
      form: {
        folderName: '',
      },
      rules: {
        folderName: [
          { required: true, message: '请输入文件夹名称', trigger: 'blur' },
          { min: 1, max: 50, message: '长度在 1 到 50 个字符', trigger: 'blur' }
        ]
      },
      excelFileList: [],
      mediaFileList: [],

      // 分步上传的表单数据
      separateForm: {
        folderName: '',
      },
      separateRules: {
        folderName: [
          { required: true, message: '请输入文件夹名称', trigger: 'blur' },
          { min: 1, max: 50, message: '长度在 1 到 50 个字符', trigger: 'blur' }
        ]
      },
      separateMediaFileList: [],
      filesOnlyLoading: false,
      filesUploaded: false,

      // 元数据上传
      metadataForm: {
        folderName: '',
      },
      metadataRules: {
        metadataFile: [
          { required: true, message: '请选择元数据文件', trigger: 'change' }
        ]
      },
      metadataFileList: [],
      metadataLoading: false,

      // 仅元数据上传
      metadataOnlyForm: {
        folderName: '',
      },
      metadataOnlyRules: {
        folderName: [
          { required: true, message: '请输入文件夹名称', trigger: 'blur' },
          { min: 1, max: 50, message: '长度在 1 到 50 个字符', trigger: 'blur' }
        ],
        metadataFile: [
          { required: true, message: '请选择元数据文件', trigger: 'change' }
        ]
      },
      metadataOnlyFileList: [],
      metadataOnlyLoading: false,

      // 上传结果
      uploadResult: null
    }
  },
  methods: {
    handleUploadModeChange() {
      this.clearAllFiles()
      this.uploadResult = null
      this.filesUploaded = false
    },

    // 一起上传相关方法
    submitUpload() {
      console.log('开始提交上传...')
      this.$refs.uploadForm.validate((valid) => {
        if (valid) {
          const hasExcelFiles = this.excelFileList.length > 0
          const hasMediaFiles = this.mediaFileList.length > 0

          if (!hasExcelFiles && !hasMediaFiles) {
            this.$message.error('请选择要上传的文件')
            return
          }

          // 分别触发Excel和媒体文件的上传
          if (hasExcelFiles) {
            this.$refs.excelUpload.submit()
          }

          if (hasMediaFiles) {
            this.$refs.mediaUpload.submit()
          }
        }
      })
    },

    // 分步上传相关方法
    submitFilesOnly() {
      this.$refs.filesOnlyForm.validate((valid) => {
        if (valid) {
          if (this.separateMediaFileList.length === 0) {
            this.$message.error('请选择要上传的媒体文件')
            return
          }

          this.filesOnlyLoading = true
          this.$refs.separateMediaUpload.submit()
        }
      })
    },

    submitMetadata() {
      this.$refs.metadataForm.validate((valid) => {
        if (valid) {
          if (this.metadataFileList.length === 0) {
            this.$message.error('请选择元数据文件')
            return
          }

          this.metadataLoading = true
          this.$refs.metadataUpload.submit()
        }
      })
    },

    // 仅元数据上传相关方法
    submitMetadataOnly() {
      this.$refs.metadataOnlyForm.validate((valid) => {
        if (valid) {
          if (this.metadataOnlyFileList.length === 0) {
            this.$message.error('请选择元数据文件')
            return
          }

          this.metadataOnlyLoading = true
          this.$refs.metadataOnlyUpload.submit()
        }
      })
    },

    // 文件处理相关方法
    handleRemove(file, fileList) {
      console.log('移除文件:', file.name)
      if (file.name.includes('.xls')) {
        this.excelFileList = fileList
      } else {
        this.mediaFileList = fileList
      }
    },

    handleSeparateRemove(file, fileList) {
      this.separateMediaFileList = fileList
    },

    handleMetadataRemove(file, fileList) {
      this.metadataFileList = fileList
    },

    handleMetadataOnlyRemove(file, fileList) {
      this.metadataOnlyFileList = fileList
    },

    handlePreview(file) {
      console.log('预览文件:', file)
    },

    beforeRemove(file) {
      return this.$confirm(`确定移除 ${file.name}？`)
    },

    // 成功处理方法
    handleSuccess(response) {
      console.log('上传成功:', response)
      this.$message.success('上传成功')
      this.uploadResult = {
        success: true,
        message: response.message || '上传成功'
      }
      this.clearFiles()
    },

    handleFilesOnlySuccess(response) {
      console.log('文件上传成功:', response)
      this.filesOnlyLoading = false
      this.$message.success('文件上传成功，请继续上传元数据')
      this.filesUploaded = true
      this.metadataForm.folderName = this.separateForm.folderName
      this.uploadResult = {
        success: true,
        message: response.message || '文件上传成功，等待元数据补充'
      }
    },

    handleMetadataSuccess(response) {
      console.log('元数据匹配成功:', response)
      this.metadataLoading = false
      this.$message.success('元数据匹配成功')
      this.uploadResult = {
        success: true,
        message: response.message || '元数据匹配成功',
        details: response.data || {}
      }
      this.clearMetadataFiles()
    },

    handleMetadataOnlySuccess(response) {
      console.log('仅元数据上传成功:', response)
      this.metadataOnlyLoading = false
      this.$message.success('元数据匹配成功')
      this.uploadResult = {
        success: true,
        message: response.message || '元数据匹配成功',
        details: response.data || {}
      }
      this.clearMetadataOnlyFiles()
    },

    handleError(err) {
      console.error('上传失败:', err)
      this.filesOnlyLoading = false
      this.metadataLoading = false
      this.metadataOnlyLoading = false
      this.$message.error('上传失败：' + (err.message || '未知错误'))
      this.uploadResult = {
        success: false,
        message: '上传失败：' + (err.message || '未知错误')
      }
    },

    // 清理方法
    clearFiles() {
      this.$refs.uploadForm?.resetFields()
      this.excelFileList = []
      this.mediaFileList = []
    },

    clearSeparateFiles() {
      this.$refs.filesOnlyForm?.resetFields()
      this.separateMediaFileList = []
      this.filesUploaded = false
    },

    clearMetadataFiles() {
      this.metadataFileList = []
    },

    clearMetadataOnlyFiles() {
      this.$refs.metadataOnlyForm?.resetFields()
      this.metadataOnlyFileList = []
    },

    clearAllFiles() {
      this.clearFiles()
      this.clearSeparateFiles()
      this.clearMetadataFiles()
      this.clearMetadataOnlyFiles()
    }
  }
}
</script>

<style scoped>
.media-upload {
  padding: 20px;
}

.upload-mode-card {
  border: 2px solid #409eff;
}

.upload-card {
  border: 1px solid #dcdfe6;
}

.disabled-card {
  opacity: 0.6;
  pointer-events: none;
}

.disabled-card .el-card__header {
  background-color: #f5f7fa;
}

.upload-demo {
  width: 100%;
}

.result-card {
  border: 1px solid #67c23a;
}

.result-card .el-card__header {
  background-color: #f0f9ff;
  color: #67c23a;
}

.el-upload__tip {
  color: #909399;
  font-size: 12px;
  margin-top: 4px;
}

.form-tip {
  color: #909399;
  font-size: 12px;
  margin-top: 4px;
  font-style: italic;
}
</style>