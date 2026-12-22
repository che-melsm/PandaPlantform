import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../store/modules/user'
import Login from '../components/Login.vue'
import Register from '../components/Register.vue'
import ForgotPassword from '../components/ForgotPassword.vue'
import Dashboard from '../components/Dashboard.vue'
import DataManagement from '../components/DataManagement.vue'
import TaskAnalysis from '../components/TaskAnalysis.vue'
import Settings from '../components/Settings.vue'
import MapView from '../components/MapView.vue'
import UserProfile from '../components/UserProfile.vue'
import AccountSettings from '../components/AccountSettings.vue'
import DistanceAnalysis from '../components/DistanceAnalysis.vue'
// 使用动态导入实现组件懒加载
const routes = [
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard'
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: Dashboard,
        meta: { 
          keepAlive: true,
          title: '控制面板'
        }
      },
      {
        path: 'data-management',
        name: 'DataManagement',
        component: DataManagement,
        meta: { 
          keepAlive: true,
          title: '数据管理'
        }
      },
      {
        path: 'analysis',
        name: 'Analysis',
        component: TaskAnalysis,
        meta: { 
          keepAlive: true,
          title: '分析与任务'
        },
        children: [
          {
            path: '',
            name: 'TaskList',
            component: () => import('@/components/tasks/TaskList.vue')
          }
        ]
      },
      {
        path: 'map-view',
        name: 'MapView',
        component: MapView,
        meta: { 
          keepAlive: true,
          title: '地图可视化'
        }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: Settings,
        meta: { 
          keepAlive: true,
          title: '系统设置'
        }
      },
      {
        path: 'distance-analysis',
        name: 'DistanceAnalysis',
        component: DistanceAnalysis,
        meta: { 
          keepAlive: true,
          title: '距离分析'
        }
      }
    ]
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: ForgotPassword
  },
  {
    path: '/profile',
    name: 'Profile',
    component: UserProfile,
    meta: { requiresAuth: true }
  },
  {
    path: '/account-settings',
    name: 'AccountSettings',
    component: AccountSettings,
    meta: { requiresAuth: true }
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 野生大熊猫监测系统` : '野生大熊猫监测系统'
  
  // 检查是否需要认证
  if (to.matched.some(record => record.meta.requiresAuth)) {
    const userStore = useUserStore()
    if (!userStore.isLoggedIn) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router 