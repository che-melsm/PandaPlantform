<template>
  <div class="forgot-password-container">
    <div class="forgot-password-box">
      <h2>找回密码</h2>

      <!-- 步骤1：输入账号 -->
      <div v-if="currentStep === 1">
        <el-form :model="accountForm" :rules="accountRules" ref="accountFormRef">
          <el-form-item prop="account">
            <el-input v-model="accountForm.account" placeholder="请输入手机号/邮箱" />
          </el-form-item>

          <el-button type="primary" class="next-button" @click="handleVerifyAccount" :loading="loading">
            下一步
          </el-button>
        </el-form>
      </div>

      <!-- 步骤2：验证码验证 -->
      <div v-if="currentStep === 2">
        <div class="verification-tip">
          验证码已发送至 {{ maskAccount(accountForm.account) }}
        </div>
        <el-form :model="verificationForm" :rules="verificationRules" ref="verificationFormRef">
          <el-form-item prop="code">
            <el-input v-model="verificationForm.code" placeholder="请输入验证码" maxlength="6" />
          </el-form-item>

          <div class="resend-code">
            <span v-if="countdown > 0">{{ countdown }}秒后重新发送</span>
            <el-button v-else type="text" @click="sendVerificationCode">
              重新发送验证码
            </el-button>
          </div>

          <el-button type="primary" class="next-button" @click="handleVerifyCode" :loading="loading">
            验证
          </el-button>
        </el-form>
      </div>

      <!-- 步骤3：重置密码 -->
      <div v-if="currentStep === 3">
        <el-form :model="resetForm" :rules="resetRules" ref="resetFormRef">
          <el-form-item prop="password">
            <div class="password-input">
              <el-input v-model="resetForm.password" :type="showPassword ? 'text' : 'password'" placeholder="请输入新密码" />
              <img :src="showPassword ? '/src/assets/images/password-view.png' : '/src/assets/images/password-hide.png'"
                @click="togglePasswordVisibility" class="password-toggle" />
            </div>
          </el-form-item>

          <el-form-item prop="confirmPassword">
            <div class="password-input">
              <el-input v-model="resetForm.confirmPassword" :type="showConfirmPassword ? 'text' : 'password'"
                placeholder="请确认新密码" />
              <img
                :src="showConfirmPassword ? '/src/assets/images/password-view.png' : '/src/assets/images/password-hide.png'"
                @click="toggleConfirmPasswordVisibility" class="password-toggle" />
            </div>
          </el-form-item>

          <el-button type="primary" class="submit-button" @click="handleResetPassword" :loading="loading">
            确定
          </el-button>
        </el-form>
      </div>

      <div class="back-to-login">
        <router-link to="/login">返回登录</router-link>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

export default {
  name: 'ForgotPasswordView',
  setup() {
    const router = useRouter()
    const currentStep = ref(1)
    const loading = ref(false)
    const countdown = ref(0)
    const showPassword = ref(false)
    const showConfirmPassword = ref(false)

    const accountFormRef = ref(null)
    const verificationFormRef = ref(null)
    const resetFormRef = ref(null)

    const accountForm = reactive({
      account: ''
    })

    const verificationForm = reactive({
      code: ''
    })

    const resetForm = reactive({
      password: '',
      confirmPassword: ''
    })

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
      if (value !== resetForm.password) {
        callback(new Error('两次输入的密码不一致'))
      } else {
        callback()
      }
    }

    const accountRules = {
      account: [
        { required: true, message: '请输入手机号/邮箱', trigger: 'blur' },
        {
          pattern: /^1[3-9]\d{9}$|^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
          message: '请输入正确的手机号或邮箱',
          trigger: 'blur'
        }
      ]
    }

    const verificationRules = {
      code: [
        { required: true, message: '请输入验证码', trigger: 'blur' },
        { len: 6, message: '验证码长度应为6位', trigger: 'blur' }
      ]
    }

    const resetRules = {
      password: [
        { required: true, message: '请输入新密码', trigger: 'blur' },
        { min: 6, max: 16, message: '密码长度在6-16位之间', trigger: 'blur' },
        { validator: validatePassword, trigger: 'blur' }
      ],
      confirmPassword: [
        { required: true, message: '请确认新密码', trigger: 'blur' },
        { validator: validateConfirmPassword, trigger: 'blur' }
      ]
    }

    const startCountdown = () => {
      countdown.value = 60
      const timer = setInterval(() => {
        countdown.value--
        if (countdown.value <= 0) {
          clearInterval(timer)
        }
      }, 1000)
    }

    const maskAccount = (account) => {
      if (account.includes('@')) {
        const [name, domain] = account.split('@')
        return `${name.substring(0, 3)}****@${domain}`
      } else {
        return account.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
      }
    }

    const sendVerificationCode = async () => {
      try {
        loading.value = true
        const response = await axios.post('/api/send-verification-code', {
          account: accountForm.account
        })

        if (response.data.success) {
          ElMessage.success('验证码已发送')
          startCountdown()
        } else {
          ElMessage.error(response.data.message || '验证码发送失败')
        }
      } catch (error) {
        ElMessage.error('验证码发送失败，请重试')
      } finally {
        loading.value = false
      }
    }

    const handleVerifyAccount = async () => {
      if (!accountFormRef.value) return

      try {
        await accountFormRef.value.validate()
        loading.value = true

        const response = await axios.post('/api/verify-account', {
          account: accountForm.account
        })

        if (response.data.success) {
          currentStep.value = 2
          sendVerificationCode()
        } else {
          ElMessage.error(response.data.message || '账号验证失败')
        }
      } catch (error) {
        ElMessage.error(error.message || '账号验证失败')
      } finally {
        loading.value = false
      }
    }

    const handleVerifyCode = async () => {
      if (!verificationFormRef.value) return

      try {
        await verificationFormRef.value.validate()
        loading.value = true

        const response = await axios.post('/api/verify-code', {
          account: accountForm.account,
          code: verificationForm.code
        })

        if (response.data.success) {
          currentStep.value = 3
        } else {
          ElMessage.error(response.data.message || '验证码错误')
        }
      } catch (error) {
        ElMessage.error(error.message || '验证失败')
      } finally {
        loading.value = false
      }
    }

    const handleResetPassword = async () => {
      if (!resetFormRef.value) return

      try {
        await resetFormRef.value.validate()
        loading.value = true

        const response = await axios.post('/api/reset-password', {
          account: accountForm.account,
          code: verificationForm.code,
          password: resetForm.password
        })

        if (response.data.success) {
          ElMessage.success('密码重置成功')
          router.push('/login')
        } else {
          ElMessage.error(response.data.message || '密码重置失败')
        }
      } catch (error) {
        ElMessage.error(error.message || '密码重置失败')
      } finally {
        loading.value = false
      }
    }

    const togglePasswordVisibility = () => {
      showPassword.value = !showPassword.value
    }

    const toggleConfirmPasswordVisibility = () => {
      showConfirmPassword.value = !showConfirmPassword.value
    }

    return {
      currentStep,
      loading,
      countdown,
      showPassword,
      showConfirmPassword,
      accountForm,
      verificationForm,
      resetForm,
      accountFormRef,
      verificationFormRef,
      resetFormRef,
      accountRules,
      verificationRules,
      resetRules,
      maskAccount,
      handleVerifyAccount,
      handleVerifyCode,
      handleResetPassword,
      sendVerificationCode,
      togglePasswordVisibility,
      toggleConfirmPasswordVisibility
    }
  }
}
</script>

<style scoped>
.forgot-password-container {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f5f7fa;
}

.forgot-password-box {
  width: 400px;
  padding: 40px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.forgot-password-box h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #303133;
}

.verification-tip {
  text-align: center;
  margin-bottom: 20px;
  color: #606266;
}

.password-input {
  position: relative;
  display: flex;
  align-items: center;
}

.password-toggle {
  position: absolute;
  right: 10px;
  width: 20px;
  height: 20px;
  cursor: pointer;
}

.resend-code {
  text-align: right;
  margin: 10px 0;
  font-size: 14px;
  color: #909399;
}

.next-button,
.submit-button {
  width: 100%;
  margin-top: 20px;
}

.back-to-login {
  text-align: center;
  margin-top: 20px;
}

.back-to-login a {
  color: #409EFF;
  text-decoration: none;
  font-size: 14px;
}
</style>