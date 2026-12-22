<template>
  <div class="login-container">
    <div class="login-box">
      <h2>账号登录</h2>
      <!-- 调试信息展示 -->
      <!-- <div class="debug-info" v-if="isDevelopment">
        <el-alert title="调试模式已开启" type="info" :closable="false">
          <div class="debug-data">
            <pre>{{ JSON.stringify({
              username: loginForm.username,
              password: loginForm.password ? '***' : '[空]',
              formValid: formValid
            }, null, 2) }}</pre>
          </div>
        </el-alert>
      </div> -->

      <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" label-position="top">
        <el-form-item prop="username" label="用户名">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" name="username" autocomplete="username"
            @input="validateForm" />
        </el-form-item>

        <el-form-item prop="password" label="密码">
          <el-input v-model="loginForm.password" :type="showPassword ? 'text' : 'password'" placeholder="请输入密码"
            name="password" autocomplete="current-password" @input="validateForm">
            <template #suffix>
              <el-icon class="password-toggle" @click="togglePasswordVisibility">
                <!-- <el-icon-view v-if="showPassword" />
                <el-icon-hide v-else /> -->
                <View v-if="showPassword" />
                <Hide v-else />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <div class="form-options">
          <el-tooltip content="勾选后关闭浏览器仍保持登录状态，不勾选则关闭浏览器自动退出" placement="top">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
          </el-tooltip>
          <router-link to="/forgot-password" class="forgot-password">忘记密码？</router-link>
        </div>

        <el-button type="primary" class="login-button" @click="handleLogin" :loading="loading" :disabled="!formValid">
          登录
        </el-button>
      </el-form>

      <div class="register-link">
        <span>还没有账号？</span>
        <router-link to="/register">立即注册</router-link>
      </div>

      <!-- 调试控制面板 -->
      <!-- <div class="debug-panel" v-if="isDevelopment">
        <el-divider>调试区域</el-divider>
        <el-button size="small" @click="printFormData">打印表单数据</el-button>
        <el-button size="small" @click="toggleDebugMode">{{ showDebugInfo ? '隐藏' : '显示' }}调试信息</el-button>
        <div class="debug-log" v-if="showDebugInfo">
          <div v-for="(log, index) in debugLogs" :key="index" :class="'log-level-' + log.level">
            {{ log.time }}: {{ log.message }}
          </div>
        </div>
      </div> -->
    </div>
  </div>
</template>

<script>
/* eslint-disable no-unused-vars */
import { ref, reactive, onMounted } from 'vue'
/* eslint-enable no-unused-vars */
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/modules/user'
import { ElMessage } from 'element-plus'

export default {
  name: 'UserLogin',
  setup() {
    const router = useRouter()
    const userStore = useUserStore()
    const loginFormRef = ref(null)
    const loading = ref(false)
    const showPassword = ref(false)
    const rememberMe = ref(false)
    const formValid = ref(false)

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

    // 校验表单
    const validateForm = async () => {
      if (!loginFormRef.value) return
      try {
        await loginFormRef.value.validate((valid) => {
          formValid.value = valid && !!loginForm.username && !!loginForm.password
        })
      } catch (e) {
        formValid.value = false
      }
    }

    // 检查登录状态
    onMounted(() => {
      if (userStore.token) {
        router.push('/dashboard')
      }

      // 初始校验表单
      validateForm()
    })

    const togglePasswordVisibility = () => {
      showPassword.value = !showPassword.value
    }

    const handleLogin = async () => {
      // 再次验证用户名和密码必须存在
      if (!loginForm.username || !loginForm.password) {
        ElMessage.error('请输入用户名和密码')
        return
      }

      loading.value = true

      try {
        // 清除两端空白
        const username = loginForm.username.trim()
        const password = loginForm.password

        console.log('准备登录:', { username, hasPassword: !!password, rememberMe: rememberMe.value })

        // 传递rememberMe参数到store
        await userStore.login({
          username,
          password
        }, rememberMe.value)

        console.log('登录成功，准备跳转')
        ElMessage.success('登录成功')

        // 获取重定向地址或默认到dashboard
        const redirectPath = router.currentRoute.value.query.redirect || '/dashboard'
        console.log('跳转到:', redirectPath)
        router.push(redirectPath)
      } catch (error) {
        console.error('登录失败:', error)
        ElMessage.error(error.message || '登录失败，请检查用户名和密码')
      } finally {
        loading.value = false
      }
    }

    return {
      loginForm,
      loginRules,
      loginFormRef,
      loading,
      showPassword,
      rememberMe,
      formValid,
      togglePasswordVisibility,
      handleLogin,
      validateForm
    }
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
}

.login-box {
  width: 400px;
  padding: 30px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.login-box h2 {
  text-align: center;
  margin-bottom: 25px;
  color: #303133;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.forgot-password {
  color: #409EFF;
  font-size: 14px;
  text-decoration: none;
}

.password-toggle {
  cursor: pointer;
  color: #606266;
  /* 深灰色，和输入框有对比 */
  font-size: 20px;
  /* 图标变大一点更明显 */
  transition: color 0.2s;
}

.password-toggle:hover {
  color: #409EFF;
  /* 悬停时高亮为主题色 */
  filter: drop-shadow(0 0 2px #409EFF33);
  /* 可选：加点阴影更立体 */
}

.login-button {
  width: 100%;
  height: 40px;
}

.register-link {
  margin-top: 20px;
  text-align: center;
  font-size: 14px;
  color: #606266;
}

.register-link a {
  color: #409EFF;
  text-decoration: none;
  margin-left: 5px;
}

/* 调试样式 */
.debug-info {
  margin-bottom: 20px;
}

.debug-data {
  font-family: monospace;
  font-size: 12px;
  margin-top: 8px;
  max-height: 100px;
  overflow-y: auto;
}

.debug-panel {
  margin-top: 20px;
  padding-top: 10px;
  border-top: 1px dashed #DCDFE6;
}

.debug-log {
  margin-top: 10px;
  max-height: 150px;
  overflow-y: auto;
  font-family: monospace;
  font-size: 12px;
  padding: 8px;
  background-color: #f8f8f8;
  border-radius: 4px;
}

.log-level-error {
  color: #F56C6C;
}

.log-level-warn {
  color: #E6A23C;
}

.log-level-info {
  color: #409EFF;
}
</style>