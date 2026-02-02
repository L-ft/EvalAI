<template>
  <div class="interface-test-layout">
    <!-- 1. 左侧树导航 -->
    <div class="tree-sidebar">
      <div class="tree-content">
        <TreeNavigation ref="treeNavRef" @open-tab="addTab" />
      </div>
    </div>

    <!-- 2. 右侧主工作区 -->
    <div class="workspace-main">
      <div v-if="tabs.length > 0" class="tabs-and-content">
        <n-tabs
          v-model:value="activeKey"
          type="card"
          closable
          animated
          @close="removeTab"
          class="workspace-tabs"
        >
          <!-- 核心：在 Tab Bar 右侧添加环境选择器 -->
          <template #suffix>
            <div class="tabs-suffix">
              <n-input-group>
                <n-tag type="info" size="small" class="env-tag">{{ envTagText }}</n-tag>
                <n-select 
                  v-model:value="selectedEnvId"
                  placeholder="选择环境" 
                  size="small" 
                  style="width: 140px" 
                  :options="envOptions"
                />
              </n-input-group>
            </div>
          </template>

          <n-tab-pane
            v-for="tab in tabs"
            :key="tab.key"
            :name="tab.key"
            :tab="tab.label"
          >
            <div class="tab-view-container">
              <n-tabs 
                type="line" 
                class="sub-nav-tabs" 
                justify-content="start" 
                :default-value="tab.isTestCase ? 'debug' : 'design'"
              >
                <n-tab-pane v-if="!tab.isTestCase" name="design" tab="编辑">
                  <ApiDesignView :data="tab" :env-base-url="selectedEnvBaseUrl" />
                </n-tab-pane>
                <n-tab-pane name="debug" :tab="tab.isTestCase ? tab.label : '调试'">
                  <ApiDebugView 
                    :data="tab" 
                    :env-base-url="selectedEnvBaseUrl" 
                    :env-id="selectedEnvId"
                    @save-success="refreshTree" 
                    @delete-success="() => { refreshTree(); removeTab(tab.key); }"
                  />
                </n-tab-pane>
                <n-tab-pane v-if="!tab.isTestCase" name="testcase" tab="测试用例">
                  <ApiTestCaseView 
                    :data="tab" 
                    :env-base-url="selectedEnvBaseUrl" 
                    :env-id="selectedEnvId"
                  />
                </n-tab-pane>
                <n-tab-pane v-if="!tab.isTestCase" name="mock" tab="Mock" />
              </n-tabs>
            </div>
          </n-tab-pane>
        </n-tabs>
      </div>

      <!-- 3. 欢迎页：优化空间分配，消除底部大空白 -->
      <div v-else class="welcome-container">
        <div class="welcome-content-wrapper">
          <div class="welcome-card">
            <div class="ai-logo-box">AI</div>
            <h1 class="welcome-title">欢迎使用 AI 接口测试控制台</h1>
            <p class="welcome-desc">连接您的神经元，从左侧目录树选择一个接口开始探索</p>
          </div>
          
          <!-- 新增：快速功能导览，填充底部空间 -->
          <div class="quick-guide">
            <div class="guide-item">
              <div class="guide-icon"><n-icon :component="ThunderboltOutlined" /></div>
              <div class="guide-text">
                <h3>高性能调试</h3>
                <p>支持毫秒级请求转发与响应</p>
              </div>
            </div>
            <div class="guide-item">
              <div class="guide-icon"><n-icon :component="CloudOutlined" /></div>
              <div class="guide-text">
                <h3>智能 Mock</h3>
                <p>基于规则自动生成测试数据</p>
              </div>
            </div>
            <div class="guide-item">
              <div class="guide-icon"><n-icon :component="DatabaseOutlined" /></div>
              <div class="guide-text">
                <h3>环境管理</h3>
                <p>多套环境一键切换，变量自动替换</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { NTabs, NTabPane, NEmpty, NIcon, NSpace, NButton, NSelect, NTag, NInputGroup, useMessage, useNotification } from 'naive-ui'
import { 
  ThunderboltOutlined, CloudOutlined, DatabaseOutlined,
} from '@vicons/antd'
import TreeNavigation from '../components/TreeNavigation.vue'
import ApiDesignView from '../components/ApiDesignView.vue'
import ApiDebugView from '../components/ApiDebugView.vue'
import ApiTestCaseView from '../components/ApiTestCaseView.vue'
import execRequest from '../api/exec-request'
const message = useMessage()
const notification = useNotification()
const activeKey = ref('')
const tabs = ref<any[]>([])
const environments = ref<any[]>([])
const selectedEnvId = ref<number | string | null>(null)
const treeNavRef = ref<any>(null)

const refreshTree = () => {
  treeNavRef.value?.fetchTreeData()
}

const envOptions = computed(() => {
  if (environments.value.length === 0) {
    return [{ label: '暂无环境', value: '__empty__', disabled: true }]
  }
  return environments.value.map((env) => ({
    label: env.name,
    value: env.id
  }))
})
const envTagText = computed(() => {
  const env = environments.value.find((item) => item.id === selectedEnvId.value)
  if (env?.name) {
    return env.name.slice(0, 1)
  }
  return '环'
})
const selectedEnvBaseUrl = computed(() => {
  const env = environments.value.find((item) => item.id === selectedEnvId.value)
  return env?.base_url || ''
})

const addTab = async (node: any) => {
  await processAddTab(node)
}

const processAddTab = async (node: any) => {
  const existingTab = tabs.value.find(t => t.key === node.key)
  if (!existingTab) {
    let fullData = { ...node }
    
    // 如果是调试用例 (type === 'status')
    if (node.type === 'status' && node.id) {
      try {
        // 1. 获取用例详情
        const tcRes: any = await execRequest.get(`/test-cases/${node.id}`)
        if (tcRes) {
          // 2. 获取所属接口详情以拿到 path 和 method
          const apiRes: any = await execRequest.get(`/interfaces/${tcRes.interface_id}`)
          fullData = {
            ...fullData,
            ...tcRes,
            method: apiRes.method,
            path: apiRes.path,
            interface_name: apiRes.name,
            label: `${apiRes.name} (${tcRes.name})`,
            isTestCase: true // 标记这是一个已保存的用例
          }
        }
      } catch (err) {
        console.error('获取用例详情失败:', err)
        message.error('获取用例详情失败')
      }
    }
    // 如果是普通接口节点
    else if (!node.isNew && node.id && node.type === 'api') {
      try {
        const res: any = await execRequest.get(`/interfaces/${node.id}`)
        if (res) {
          fullData = {
            ...fullData,
            ...res,
            label: res.name || node.label,
            query_params: res.query_params || [],
            header_params: res.header_params || [],
            body_definition: res.body_definition || { type: 'none' }
          }
        }
      } catch (err) {
        console.error('获取接口详情失败:', err)
        message.error('获取接口详情失败')
      }
    } else {
      fullData = {
        ...fullData,
        query_params: [],
        header_params: [],
        body_definition: { type: 'none' }
      }
    }

    tabs.value.push(fullData)
  }
  activeKey.value = node.key
}

const removeTab = (key: string) => {
  const i = tabs.value.findIndex(t => t.key === key)
  tabs.value.splice(i, 1)
  if (activeKey.value === key && tabs.value.length > 0) {
    activeKey.value = tabs.value[tabs.value.length - 1].key
  }
}

const loadEnvironments = async () => {
  try {
    const res: any = await execRequest.get('/environments')
    const list = Array.isArray(res) ? res : []
    environments.value = list
    if (list.length > 0) {
      const activeEnv = list.find((env) => env.is_active)
      selectedEnvId.value = activeEnv ? activeEnv.id : list[0].id
    } else {
      selectedEnvId.value = null
    }
  } catch (err) {
    console.error('环境加载失败:', err)
    message.error('环境加载失败')
  }
}

onMounted(() => {
  loadEnvironments()
})

</script>

<style scoped>
.interface-test-layout {
  display: flex;
  height: 100%;
  width: 100%;
  background: #f5f7fa; 
  overflow: hidden;
  padding: 16px 0 0 16px; /* 顶部和左侧留出缝隙 */
  box-sizing: border-box; /* 确保 padding 不增加总尺寸 */
}

/* 左侧侧边栏：使用 calc 确保贴合底部 */
.tree-sidebar {
  width: 300px;
  height: calc(100% + 16px); /* 关键：补偿父级的 padding-top */
  margin-top: -16px; /* 关键：向上移动以贴合父级顶部背景，但我们只需要它贴底 */
  background: #fff;
  border-right: 1px solid #eef1f6;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

/* 重新优化：采用更稳健的方案 */
.interface-test-layout {
  display: flex;
  height: 100%;
  width: 100%;
  background: #f5f7fa; 
  overflow: hidden;
  padding: 16px 16px 16px 16px; /* 四周统一留出 16px 缝隙 */
  box-sizing: border-box;
}

/* 左侧侧边栏：调整为固定高度 846px */
.tree-sidebar {
  width: 300px;
  height: 846px; 
  background: #fff;
  border-right: 1px solid #eef1f6;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  border-radius: 12px 0 0 12px; /* 左侧上下圆角 */
}

/* 右侧主区域：确保容器本身不滚动 */
.workspace-main {
  flex: 1;
  height: 846px; /* 与左侧高度对齐 */
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
  border-radius: 0 12px 12px 0; /* 右侧上下圆角 */
}

.tabs-and-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #fff;
  overflow: hidden;
}

/* 欢迎页：完全居中并占满 */
.welcome-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center; /* 恢复垂直居中 */
  background: #f5f7fa;
  height: 100%;
}

.welcome-content-wrapper {
  max-width: 800px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.welcome-card {
  width: 100%;
  max-width: 520px;
  padding: 48px;
  text-align: center;
  background: #ffffff;
  border-radius: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.03);
  margin-bottom: 48px;
}

.ai-logo-box {
  width: 72px; height: 72px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-radius: 20px;
  margin: 0 auto 24px;
  display: flex; align-items: center; justify-content: center;
  color: white; font-size: 28px; font-weight: 900;
  box-shadow: 0 8px 16px rgba(79, 172, 254, 0.3);
}

.welcome-title { font-size: 24px; font-weight: 700; color: #1a1f36; margin-bottom: 12px; }
.welcome-desc { font-size: 14px; color: #8792a2; }

/* 快速导览区块：填充底部空白 */
.quick-guide {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  width: 100%;
  padding: 0 24px;
}

.guide-item {
  background: rgba(255, 255, 255, 0.6);
  padding: 20px;
  border-radius: 16px;
  display: flex;
  gap: 16px;
  transition: all 0.3s;
  border: 1px solid transparent;
}
.guide-item:hover {
  background: #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-color: rgba(79, 172, 254, 0.2);
}

.guide-icon {
  width: 40px; height: 40px;
  background: #fff;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  color: #4facfe;
  font-size: 20px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

.guide-text h3 { font-size: 14px; margin: 0 0 4px 0; color: #1a1f36; }
.guide-text p { font-size: 12px; margin: 0; color: #8792a2; line-height: 1.4; }

/* 标签页样式深度锁定 */
:deep(.workspace-tabs) { height: 100%; display: flex; flex-direction: column; }
:deep(.workspace-tabs .n-tabs-nav) { background: #fff; padding-top: 6px; padding-left: 8px; flex-shrink: 0; }
:deep(.workspace-tabs .n-tabs-pane-wrapper) { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
:deep(.workspace-tabs .n-tab-pane) { height: 100%; padding: 0 !important; display: flex; flex-direction: column; flex: 1; overflow: hidden; }

.tab-view-container { flex: 1; display: flex; flex-direction: column; background: #fff; overflow: hidden; height: 100%; }

.tabs-suffix {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-right: 16px;
}

.env-tag {
  border-radius: 4px 0 0 4px;
  height: 28px;
}

.sub-nav-tabs { flex: 1; display: flex; flex-direction: column; height: 100%; overflow: hidden; }
.hide-nav-tabs :deep(.n-tabs-nav) { display: none !important; }
:deep(.sub-nav-tabs .n-tabs-nav) { 
  background: #fff; 
  padding: 0 32px; 
  border-bottom: 1px solid #efeff5; 
  flex-shrink: 0; 
}
:deep(.sub-nav-tabs .n-tabs-tab) {
  padding: 12px 0;
  margin-right: 32px;
  font-size: 14px;
}
:deep(.sub-nav-tabs .n-tabs-tab--active) {
  color: #7D33FF !important;
  font-weight: 600;
}
:deep(.sub-nav-tabs .n-tabs-bar) {
  background-color: #7D33FF !important;
  height: 2px;
}
</style>
