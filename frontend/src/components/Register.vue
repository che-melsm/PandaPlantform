<template>
  <div class="register-container">
    <div class="register-box">
      <h2>注册账号</h2>
      <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" label-position="left"
        :label-width="84">
        <el-form-item prop="username" label="用户名" required>
          <el-input v-model="registerForm.username" placeholder="请输入用户名" />
        </el-form-item>

        <el-form-item prop="email" label="邮箱" required>
          <el-input v-model="registerForm.email" placeholder="请输入邮箱" />
        </el-form-item>

        <el-form-item prop="phone" label="电话" required>
          <el-input v-model="registerForm.phone" placeholder="请输入手机号码" />
        </el-form-item>

        <el-form-item prop="password" label="密码" required>
          <div class="password-input">
            <el-input v-model="registerForm.password" :type="showPassword ? 'text' : 'password'" placeholder="请输入密码" />
            <img @click="togglePasswordVisibility" class="password-toggle"
              :src="showPassword ? require('@/assets/images/password-view.png') : require('@/assets/images/password-hide.png')" />
          </div>
        </el-form-item>

        <el-form-item prop="confirmPassword" label="确认密码" required>
          <div class="password-input">
            <el-input v-model="registerForm.confirmPassword" :type="showConfirmPassword ? 'text' : 'password'"
              placeholder="请确认密码" />
            <img @click="toggleConfirmPasswordVisibility" class="password-toggle"
              :src="showConfirmPassword ? require('@/assets/images/password-view.png') : require('@/assets/images/password-hide.png')" />
          </div>
        </el-form-item>

        <div class="form-links">
          <span>已有账号？</span>
          <router-link to="/login" class="login-link">立即登录</router-link>
        </div>

        <el-button type="primary" class="register-button" @click="handleRegister" :loading="loading">
          注册
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '@/utils/api'

export default {
  name: 'RegisterView',
  setup() {
    const router = useRouter()
    const registerFormRef = ref(null)
    const loading = ref(false)
    const showPassword = ref(false)
    const showConfirmPassword = ref(false)

    const validatePassword = (rule, value, callback) => {
      const hasUpperCase = /[A-Z]/.test(value)
      const hasLowerCase = /[a-z]/.test(value)
      const hasNumber = /[0-9]/.test(value)
      const hasSpecial = /[!@#$%^&*(),.?":{}|<>]/.test(value)

      let types = 0
      if (hasUpperCase) types++
      if (hasLowerCase) types++
      if (hasNumber) types++
      if (hasSpecial) types++

      if (types < 3) {
        callback(new Error('密码必须包含大写字母、小写字母、数字和特殊字符中的至少三种'))
      } else {
        callback()
      }
    }

    const validateConfirmPassword = (rule, value, callback) => {
      if (value !== registerForm.password) {
        callback(new Error('两次输入的密码不一致'))
      } else {
        callback()
      }
    }

    const registerForm = reactive({
      username: '',
      email: '',
      phone: '',
      password: '',
      confirmPassword: ''
    })

    const registerRules = {
      username: [
        { required: true, message: '请输入用户名', trigger: 'blur' },
        { min: 2, max: 20, message: '用户名长度在2-20个字符之间', trigger: 'blur' }
      ],
      email: [
        { required: true, message: '请输入邮箱', trigger: 'blur' },
        { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
      ],
      phone: [
        { required: true, message: '请输入手机号码', trigger: 'blur' },
        { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, max: 16, message: '密码长度在6-16位之间', trigger: 'blur' },
        { validator: validatePassword, trigger: 'blur' }
      ],
      confirmPassword: [
        { required: true, message: '请确认密码', trigger: 'blur' },
        { validator: validateConfirmPassword, trigger: 'blur' }
      ]
    }

    const togglePasswordVisibility = () => {
      showPassword.value = !showPassword.value
    }

    const toggleConfirmPasswordVisibility = () => {
      showConfirmPassword.value = !showConfirmPassword.value
    }

    const handleRegister = async () => {
      if (!registerFormRef.value) return

      try {
        await registerFormRef.value.validate()
        loading.value = true

        await register({
          username: registerForm.username,
          email: registerForm.email,
          phone: registerForm.phone,
          password: registerForm.password
        })

        ElMessage.success('注册成功')
        router.push('/login')
      } catch (error) {
        ElMessage.error(error.message || '注册失败，请重试')
      } finally {
        loading.value = false
      }
    }

    return {
      registerForm,
      registerRules,
      registerFormRef,
      loading,
      showPassword,
      showConfirmPassword,
      handleRegister,
      togglePasswordVisibility,
      toggleConfirmPasswordVisibility
    }
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f5f7fa;
  padding: 20px;
  box-sizing: border-box;
}

.register-box {
  width: 100%;
  max-width: 400px;
  padding: 40px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.register-box h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #303133;
  font-size: 24px;
  white-space: nowrap;
}

.password-input {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
}

.password-toggle {
  position: absolute;
  right: 10px;
  width: 20px;
  height: 20px;
  cursor: pointer;
  z-index: 2;
}

.password-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
  line-height: 1.4;
}

.form-links {
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 20px 0;
  gap: 5px;
  flex-wrap: wrap;
}

.login-link {
  color: #409EFF;
  text-decoration: none;
  white-space: nowrap;
}

.register-button {
  width: 100%;
  margin-top: 20px;
  height: 40px;
}

:deep(.el-form-item__label) {
  color: #606266;
  font-weight: normal;
}

:deep(.el-form-item__label::before) {
  content: '*';
  color: #F56C6C;
  margin-right: 4px;
}

:deep(.el-form-item) {
  margin-bottom: 22px;
}

:deep(.el-input__wrapper) {
  background-color: var(--el-fill-color-blank);
  box-shadow: none;
  border: 1px solid #DCDFE6;
  border-radius: 4px;
}

:deep(.el-input__wrapper:hover) {
  border-color: #C0C4CC;
}

:deep(.el-input__wrapper.is-focus) {
  border-color: #409EFF;
  box-shadow: 0 0 0 1px #409EFF;
}

@media screen and (max-width: 480px) {
  .register-box {
    padding: 20px;
  }

  .password-tip {
    font-size: 11px;
  }
}
</style>