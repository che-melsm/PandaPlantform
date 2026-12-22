<template>
  <div class="login-container">
    <div class="back-button" @click="goBack">
      <el-icon><ArrowLeft /></el-icon>
    </div>
    <div class="login-box">
      <h2>登录</h2>
      <div class="login-form-debug" v-if="showDebug">
        <pre>{{ JSON.stringify({
          username: loginForm.username,
          password: loginForm.password ? '***' : '[空]'
        }, null, 2) }}</pre>
      </div>
      <el-form 
        :model="loginForm" 
        :rules="loginRules" 
        ref="loginFormRef" 
        label-position="left" 
        :label-width="84"
        @submit.prevent="handleLogin"
      >
        <el-form-item prop="username" label="用户名" required>
          <el-input 
            v-model="loginForm.username" 
            placeholder="请输入用户名" 
            name="username"
            autocomplete="username"
          >
            <template #prefix>
              <el-icon><User /></el-icon>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item prop="password" label="密码" required>
          <el-input 
            v-model="loginForm.password" 
            :type="showPassword ? 'text' : 'password'" 
            placeholder="请输入密码" 
            name="password"
            autocomplete="current-password"
          >
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
            <template #suffix>
              <el-icon class="cursor-pointer" @click="togglePasswordVisibility">
                <component :is="showPassword ? View : Hide" />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>
        
        <div class="login-debug-controls" v-if="showDebug">
          <el-button type="warning" @click="printFormData">打印表单数据</el-button>
        </div>

        <div class="form-links">
          <router-link to="/register" class="register-link">注册账号</router-link>
          <router-link to="/forgot-password" class="forgot-password">忘记密码？</router-link>
        </div>

        <el-button 
          type="primary" 
          class="login-button" 
          @click.prevent="handleLogin" 
          :loading="loading"
        >
          登录
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, User, Lock, View, Hide } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/modules/user'

const router = useRouter()
const userStore = useUserStore()
const loginFormRef = ref(null)
const loading = ref(false)
const showPassword = ref(false)
const showDebug = ref(process.env.NODE_ENV === 'development')

// 检查登录状态
onMounted(() => {
  if (userStore.userInfo) {
    ElMessage.warning('您已经登录')
    router.back()
  }
  
  // 开发模式下添加键盘快捷键切换调试视图
  if (process.env.NODE_ENV === 'development') {
    window.addEventListener('keydown', (e) => {
      if (e.ctrlKey && e.shiftKey && e.key === 'D') {
        showDebug.value = !showDebug.value
      }
    })
  }
})

const goBack = () => {
  router.back()
}

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '用户名长度应在2-50个字符之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 50, message: '密码长度应在6-50个字符之间', trigger: 'blur' }
  ]
}

const togglePasswordVisibility = () => {
  showPassword.value = !showPassword.value
}

const printFormData = () => {
  console.group('===== 登录表单数据 =====')
  console.log('表单对象:', loginForm)
  console.log('用户名:', loginForm.username, '长度:', loginForm.username?.length)
  console.log('密码:', loginForm.password ? '***' : '[空]', '长度:', loginForm.password?.length)
  console.groupEnd()
}

const handleLogin = async () => {
  console.group('===== 登录处理 =====')
  
  try {
    if (!loginForm.username || !loginForm.password) {
      console.error('表单数据不完整:', { 
        username: loginForm.username, 
        hasPassword: !!loginForm.password 
      })
      ElMessage.error('用户名和密码不能为空')
      console.groupEnd()
      return
    }
    
    loading.value = true
    
    // 准备登录数据
    const loginData = {
      username: loginForm.username.trim(),
      password: loginForm.password.trim()
    }
    
    console.log('准备登录数据:', {
      username: loginData.username,
      password: '***'
    })
    
    try {
      await userStore.login(loginData)
      
      console.log('登录成功，用户信息:', userStore.userInfo)
      ElMessage.success(`欢迎回来，${userStore.userInfo?.username || loginData.username}`)
      
      // 登录成功后，获取重定向地址或默认到dashboard
      const redirectPath = router.currentRoute.value.query.redirect || '/dashboard'
      await router.push(redirectPath)
    } catch (error) {
      console.error('登录失败:', error)
      ElMessage.error(error.message || '用户名或密码错误')
    }
  } finally {
    loading.value = false
    console.groupEnd()
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f5f7fa;
  padding: 20px;
  box-sizing: border-box;
}

.back-button {
  position: fixed;
  top: 20px;
  left: 20px;
  cursor: pointer;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.back-button:hover {
  transform: scale(1.1);
  box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.15);
}

.back-button .el-icon {
  font-size: 20px;
  color: #409EFF;
}

.login-box {
  width: 100%;
  max-width: 400px;
  padding: 40px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.login-box h2 {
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

.form-links {
  display: flex;
  justify-content: space-between;
  margin: 20px 0;
  flex-wrap: wrap;
  gap: 10px;
}

.register-link,
.forgot-password {
  color: #409EFF;
  text-decoration: none;
  font-size: 14px;
  white-space: nowrap;
  transition: all 0.3s ease;
}

.register-link:hover,
.forgot-password:hover {
  color: #66b1ff;
  transform: scale(1.05);
}

.forgot-password {
  margin-left: auto;
}

.login-button {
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

.login-form-debug {
  margin-bottom: 15px;
  padding: 10px;
  border: 1px dashed #E4E7ED;
  border-radius: 4px;
  background-color: #F8F9FA;
  font-size: 12px;
}

@media screen and (max-width: 480px) {
  .login-box {
    padding: 20px;
  }

  .form-links {
    justify-content: center;
  }
}
</style> 