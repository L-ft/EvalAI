<template>
  <n-config-provider :theme-overrides="aiSenseTheme">
    <n-loading-bar-provider>
      <n-message-provider>
        <n-notification-provider>
          <n-dialog-provider>
            <!-- 根容器改为普通 div，彻底禁用外层滚动 -->
            <div class="root-layout-wrapper">
              <!-- 侧边栏保持使用 n-layout-sider -->
              <n-layout-sider
                v-if="showSider"
                bordered
                collapse-mode="width"
                :collapsed-width="64"
                :width="220"
                show-trigger
                @collapse="collapsed = true"
                @expand="collapsed = false"
                class="main-sider"
                :native-scrollbar="false"
              >
                <div class="sider-header-branding">
                  <div class="brand-logo">AI</div>
                  <n-text v-if="!collapsed" strong class="brand-name">自动化控制台</n-text>
                </div>
                <n-menu 
                  :options="menuOptions" 
                  :value="activeKey"
                  @update:value="handleMenuClick"
                />
              </n-layout-sider>
              
              <!-- 右侧主体：改为 flex-div -->
              <div class="main-body-container">
                <!-- 顶部 Header：现在它是固定在顶部的 flex 子元素 -->
                <div v-if="showSider" class="main-header">
                  <n-text strong class="platform-title">企业级 AI 接口自动化平台</n-text>
                  <n-space align="center" :size="20">
                    <n-tag type="primary" ghost round size="small">{{ userStore.role }}</n-tag>
                    <n-dropdown :options="userOptions" @select="handleUserSelect">
                      <div class="user-avatar-trigger">
                        <n-avatar round size="small" :style="{ backgroundColor: '#7D33FF' }">
                          {{ userStore.username?.slice(0, 1).toUpperCase() }}
                        </n-avatar>
                        <n-text class="user-name">{{ userStore.username }}</n-text>
                      </div>
                    </n-dropdown>
                  </n-space>
                </div>
                
                <!-- 路由视图容器 -->
                <div class="view-content">
                  <router-view />
                </div>
              </div>
            </div>
          </n-dialog-provider>
        </n-notification-provider>
      </n-message-provider>
    </n-loading-bar-provider>
  </n-config-provider>
</template>

<script setup lang="ts">
import { h, Component, computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { 
  NConfigProvider, NLayoutSider, NMenu, NText, NAvatar, NSpace, NTag, 
  NMessageProvider, NLoadingBarProvider, NNotificationProvider, 
  NDialogProvider, NIcon, NDropdown 
} from 'naive-ui'
import { aiSenseTheme } from './theme/theme'
import { 
  DashboardOutlined, CloudServerOutlined, LineChartOutlined, 
  UserOutlined, LogoutOutlined 
} from '@vicons/antd'
import { useUserStore } from './store/user'
import { message } from './utils/naive-api'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const collapsed = ref(false)

const showSider = computed(() => route.path !== '/login' && route.path !== '/' && route.path !== '/403')
const activeKey = computed(() => route.path.split('/')[1] || 'dashboard')

const renderIcon = (icon: Component) => () => h(NIcon, null, { default: () => h(icon) })

const menuOptions = computed(() => [
  { label: '仪表盘', key: 'dashboard', icon: renderIcon(DashboardOutlined) },
  { 
    label: '接口管理', key: 'api-mgmt', icon: renderIcon(CloudServerOutlined),
    children: [
      { label: '接口测试', key: 'interface-test' },
      { label: '测试场景', key: 'test-scenarios' },
      { label: '环境管理', key: 'env-mgmt' }
    ]
  },
  { label: '执行报告', key: 'reports', icon: renderIcon(LineChartOutlined) },
  { 
    label: '认证中心', key: 'auth-center', icon: renderIcon(UserOutlined),
    children: [
      { label: '角色管理', key: 'role-mgmt' },
      { label: '用户管理', key: 'user-mgmt' }
    ]
  }
])

const userOptions = [
  { label: '个人设置', key: 'profile', icon: renderIcon(UserOutlined) },
  { label: '退出登录', key: 'logout', icon: renderIcon(LogoutOutlined) }
]

const handleMenuClick = (key: string) => { router.push(`/${key}`) }
const handleUserSelect = (key: string) => {
  if (key === 'logout') { userStore.logout(); message.success('已安全退出'); router.push('/login') }
  else router.push(`/${key}`)
}
</script>

<style>
body, html { margin: 0; padding: 0; height: 100vh; overflow: hidden; background: #f0f2f5; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
#app { height: 100%; }

.root-layout-wrapper {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

.main-sider {
  background: #fff !important;
  height: 100vh;
  flex-shrink: 0;
  box-shadow: 2px 0 8px rgba(0,0,0,0.05);
  z-index: 100;
}

.main-body-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden; /* 核心：禁止这一层滚动 */
  background: #f0f2f5;
}

.main-header {
  height: 64px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #efeff5;
  flex-shrink: 0; /* 核心：Header 不压缩 */
  z-index: 90;
}

.view-content {
  flex: 1;
  height: 0; /* 核心：强制子元素触发 flex 局部滚动 */
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 统一侧边栏 Logo 样式 */
.sider-header-branding {
  height: 64px; display: flex; align-items: center; padding: 0 20px; border-bottom: 1px solid #f0f0f0; gap: 12px;
}
.brand-logo {
  width: 32px; height: 32px; background: linear-gradient(135deg, #7D33FF, #00d1ff); border-radius: 8px;
  display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 14px;
}
.brand-name { font-size: 16px; color: #1a1f36; white-space: nowrap; }
.user-avatar-trigger { display: flex; align-items: center; cursor: pointer; padding: 4px 8px; border-radius: 8px; }
.user-avatar-trigger:hover { background: rgba(0, 0, 0, 0.04); }
.user-name { margin-left: 8px; font-weight: 500; }
</style>
