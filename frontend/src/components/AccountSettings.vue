<template>
  <div class="account-settings">
    <el-card class="settings-card">
      <template #header>
        <div class="card-header">
          <h2>账户设置</h2>
        </div>
      </template>

      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" class="settings-form">
        <el-form-item label="头像">
          <el-upload class="avatar-uploader" action="/api/upload/avatar" :show-file-list="false"
            :on-success="handleAvatarSuccess" :before-upload="beforeAvatarUpload">
            <img v-if="form.avatar" :src="form.avatar" class="avatar" />
            <el-icon v-else class="avatar-uploader-icon">
              <Plus />
            </el-icon>
          </el-upload>
        </el-form-item>

        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" />
        </el-form-item>

        <el-form-item label="性别" prop="gender">
          <el-radio-group v-model="form.gender">
            <el-radio label="male">男</el-radio>
            <el-radio label="female">女</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="出生日期" prop="birthday">
          <el-date-picker v-model="form.birthday" type="date" placeholder="选择日期" format="YYYY-MM-DD"
            value-format="YYYY-MM-DD" />
        </el-form-item>

        <el-form-item label="修改密码">
          <el-button type="primary" @click="showPasswordDialog">修改密码</el-button>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="submitForm">保存修改</el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 修改密码对话框 -->
    <el-dialog v-model="passwordDialogVisible" title="修改密码" width="30%">
      <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="100px">
        <el-form-item label="当前密码" prop="currentPassword">
          <el-input v-model="passwordForm.currentPassword" type="password" />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="passwordForm.newPassword" type="password" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="passwordForm.confirmPassword" type="password" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="passwordDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitPasswordChange">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '../store/modules/user'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

export default {
  name: 'AccountSettings',
  components: {
    Plus
  },
  setup() {
    const userStore = useUserStore()
    const formRef = ref(null)
    const passwordFormRef = ref(null)
    const passwordDialogVisible = ref(false)

    const form = reactive({
      username: '',
      gender: '',
      birthday: '',
      avatar: ''
    })

    const passwordForm = reactive({
      currentPassword: '',
      newPassword: '',
      confirmPassword: ''
    })

    const rules = {
      username: [
        { required: false, min: 3, max: 20, message: '长度在 3 到 20 个字符', trigger: 'blur' }
      ],
      gender: [
        { required: false }
      ],
      birthday: [
        { required: false }
      ]
    }

    const passwordRules = {
      currentPassword: [
        { required: true, message: '请输入当前密码', trigger: 'blur' }
      ],
      newPassword: [
        { required: true, message: '请输入新密码', trigger: 'blur' },
        { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
      ],
      confirmPassword: [
        { required: true, message: '请确认新密码', trigger: 'blur' },
        {
          validator: (rule, value, callback) => {
            if (value !== passwordForm.newPassword) {
              callback(new Error('两次输入的密码不一致'))
            } else {
              callback()
            }
          },
          trigger: 'blur'
        }
      ]
    }

    // 加载用户信息
    const loadUserInfo = async () => {
      try {
        const userInfo = await userStore.getUserInfo()
        Object.assign(form, {
          username: userInfo.username,
          gender: userInfo.gender,
          birthday: userInfo.birthday,
          avatar: userInfo.avatar
        })
      } catch (error) {
        ElMessage.error('加载用户信息失败')
      }
    }

    // 头像上传相关
    const handleAvatarSuccess = (response) => {
      form.avatar = response.data.url
      ElMessage.success('头像上传成功')
    }

    const beforeAvatarUpload = (file) => {
      const isImage = file.type.startsWith('image/')
      const isLt10M = file.size / 1024 / 1024 < 10

      if (!isImage) {
        ElMessage.error('只能上传图片文件！')
        return false
      }
      if (!isLt10M) {
        ElMessage.error('图片大小不能超过 10MB！')
        return false
      }
      return true
    }

    // 显示修改密码对话框
    const showPasswordDialog = () => {
      passwordDialogVisible.value = true
      passwordForm.currentPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
    }

    // 提交密码修改
    const submitPasswordChange = async () => {
      if (!passwordFormRef.value) return

      await passwordFormRef.value.validate(async (valid) => {
        if (valid) {
          try {
            await userStore.changePassword({
              currentPassword: passwordForm.currentPassword,
              newPassword: passwordForm.newPassword
            })
            ElMessage.success('密码修改成功')
            passwordDialogVisible.value = false
          } catch (error) {
            ElMessage.error(error.message || '密码修改失败')
          }
        }
      })
    }

    // 提交表单
    const submitForm = async () => {
      if (!formRef.value) return

      await formRef.value.validate(async (valid) => {
        if (valid) {
          try {
            await userStore.updateUserInfo(form)
            ElMessage.success('保存成功')
          } catch (error) {
            ElMessage.error(error.message || '保存失败')
          }
        }
      })
    }

    // 重置表单
    const resetForm = () => {
      if (formRef.value) {
        formRef.value.resetFields()
      }
    }

    onMounted(() => {
      loadUserInfo()
    })

    return {
      form,
      formRef,
      rules,
      passwordForm,
      passwordFormRef,
      passwordRules,
      passwordDialogVisible,
      handleAvatarSuccess,
      beforeAvatarUpload,
      showPasswordDialog,
      submitPasswordChange,
      submitForm,
      resetForm
    }
  }
}
</script>

<style scoped>
.account-settings {
  padding: 20px;
}

.settings-card {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.settings-form {
  max-width: 500px;
  margin: 0 auto;
}

.avatar-uploader {
  text-align: center;
}

.avatar-uploader .avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
}

.avatar-uploader .avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 100px;
  height: 100px;
  line-height: 100px;
  text-align: center;
  border: 1px dashed #d9d9d9;
  border-radius: 50%;
}

.avatar-uploader .avatar-uploader-icon:hover {
  border-color: #409EFF;
}
</style>