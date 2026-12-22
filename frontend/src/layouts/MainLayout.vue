<template>
  <div class="main-layout">
    <el-container>
      <!-- 侧边栏 -->
      <el-aside :width="isCollapse ? '64px' : '240px'" class="sidebar-transition">
        <div class="logo" :class="{ 'collapsed': isCollapse }">
          <img :src="logoUrl" alt="Logo" />
          <h2 v-show="!isCollapse">{{ systemName }}</h2>
        </div>

        <!-- 导航菜单 -->
        <el-menu router :default-active="activeMenu" class="nav-menu" background-color="#001529" text-color="#fff"
          active-text-color="#409EFF" :collapse="isCollapse">
          <el-menu-item index="/dashboard">
            <el-icon>
              <HomeFilled />
            </el-icon>
            <span>控制面板</span>
          </el-menu-item>

          <el-menu-item index="/data-management">
            <el-icon>
              <Files />
            </el-icon>
            <span>数据管理</span>
          </el-menu-item>

          <el-menu-item index="/analysis">
            <el-icon>
              <DataAnalysis />
            </el-icon>
            <span>分析与任务</span>
          </el-menu-item>

          <el-menu-item index="/map-view">
            <el-icon>
              <MapLocation />
            </el-icon>
            <span>地图可视化</span>
          </el-menu-item>

          <el-menu-item index="/distance-analysis">
            <el-icon>
              <DataAnalysis />
            </el-icon>
            <span>距离分析</span>
          </el-menu-item>

          <el-menu-item index="/settings">
            <el-icon>
              <Setting />
            </el-icon>
            <span>系统设置</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-container>
        <!-- 顶部导航 -->
        <el-header>
          <div class="header-content">
            <div class="header-left">
              <el-button :icon="Fold" @click="toggleSidebar"></el-button>
              <el-breadcrumb separator="/">
                <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
                <el-breadcrumb-item>{{ currentRoute }}</el-breadcrumb-item>
              </el-breadcrumb>
            </div>

            <div class="header-right">
              <el-dropdown @command="handleCommand">
                <span class="user-dropdown">
                  <el-avatar :size="32" :src="avatarUrl" />
                  <span class="username">{{ username }}</span>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile">
                      <el-icon>
                        <User />
                      </el-icon>
                      <span>个人资料</span>
                    </el-dropdown-item>
                    <el-dropdown-item command="settings">
                      <el-icon>
                        <Setting />
                      </el-icon>
                      <span>账户设置</span>
                    </el-dropdown-item>
                    <el-dropdown-item divided command="logout">
                      <el-icon>
                        <SwitchButton />
                      </el-icon>
                      <span>退出登录</span>
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </el-header>

        <!-- 页面内容 -->
        <el-main>
          <router-view v-slot="{ Component }">
            <transition name="fade" mode="out-in">
              <keep-alive :include="['Dashboard', 'DataManagement', 'Analysis', 'MapView', 'Settings']">
                <component :is="Component" :key="$route.fullPath" />
              </keep-alive>
            </transition>
          </router-view>
        </el-main>

        <!-- 页脚 -->
        <el-footer>
          <div class="footer-content">
            <p>© 2025 野生大熊猫监测系统 - 西北农林科技大学</p>
          </div>
        </el-footer>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  HomeFilled,
  Files,
  DataAnalysis,
  MapLocation,
  Setting,
  User,
  SwitchButton,
  Fold
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/store/modules/user'
import { useConfigStore } from '../store/modules/config'
import defaultLogo from '../assets/logo.png'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const configStore = useConfigStore()

// Logo配置
const logoUrl = computed(() => configStore.getLogoUrl || defaultLogo)
const systemName = computed(() => configStore.getSystemName || '野生大熊猫监测系统')

// 当前激活的菜单项
const activeMenu = computed(() => route.path)

// 当前路由名称
const currentRoute = computed(() => {
  const routeMap = {
    '/dashboard': '控制面板',
    '/data-management': '数据管理',
    '/map-view': '地图可视化',
    '/analysis': '分析与任务',
    '/settings': '系统设置'
  }
  return routeMap[route.path] || '页面'
})

// 用户信息
const username = computed(() => userStore.userInfo?.username || '用户')
const avatarUrl = computed(() => userStore.userInfo?.avatar || 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png')

// 检查登录状态
onMounted(() => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
  }
})

// 处理下拉菜单命令
const handleCommand = async (command) => {
  if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      // 等待logout完成后再跳转
      await userStore.logout()
      ElMessage.success('已退出登录')
      // 立即跳转到登录页面
      await router.replace('/login')
    }).catch(() => { })
  } else if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'settings') {
    router.push('/account-settings')
  }
}

// 侧边栏状态
const isCollapse = ref(false)

// 侧边栏切换
const toggleSidebar = () => {
  isCollapse.value = !isCollapse.value
}
</script>

<style scoped>
.main-layout {
  height: 100vh;
  width: 100vw;
  display: flex;
  overflow: hidden;
}

.el-container {
  height: 100%;
  width: 100%;
}

.el-aside {
  background-color: #001529;
  color: white;
  overflow-x: hidden;
  height: 100vh;
  transition: width 0.3s;
}

.logo {
  height: 64px;
  padding: 0 20px;
  display: flex;
  align-items: center;
  background-color: #002140;
}

.logo img {
  height: 32px;
  margin-right: 10px;
}

.logo h2 {
  color: white;
  font-size: 18px;
  margin: 0;
  white-space: nowrap;
}

.nav-menu {
  border-right: none;
}

.el-header {
  background-color: white;
  border-bottom: 1px solid #eee;
  padding: 0 20px;
  height: 60px;
  line-height: 60px;
}

.header-content {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
}

.header-left .el-button {
  margin-right: 15px;
}

.header-right {
  display: flex;
  align-items: center;
  height: 100%;
}

.user-dropdown {
  display: flex;
  align-items: center;
  cursor: pointer;
  height: 100%;
}

.username {
  margin-left: 8px;
  color: #333;
  line-height: 32px;
}

.el-main {
  position: relative;
  background-color: #f0f2f5;
  padding: 20px;
  overflow-y: auto;
  height: calc(100vh - 120px);
}

.el-main::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  opacity: 0;
  transition: opacity 0.2s;
  pointer-events: none;
}

.el-main.loading::after {
  opacity: 1;
}

.el-footer {
  background-color: white;
  border-top: 1px solid #eee;
  padding: 0;
  text-align: center;
  color: #666;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.footer-content {
  font-size: 14px;
  line-height: 1;
}

/* 优化页面过渡效果 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.sidebar-transition {
  transition: width 0.3s;
}

.logo {
  padding: 16px;
  transition: all 0.3s;
}

.logo.collapsed {
  padding: 16px 20px;
}

.logo.collapsed img {
  margin-right: 0;
}

.logo img {
  height: 32px;
  margin-right: 12px;
  transition: margin-right 0.3s;
}
</style>