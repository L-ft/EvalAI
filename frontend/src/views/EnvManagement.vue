<template>
  <div class="env-mgmt-container">
    <!-- 左侧侧边栏 -->
    <div class="env-sidebar">
      <div class="sidebar-section">
        <div class="section-title">全局</div>
        <div class="sidebar-item">
          <n-icon :component="GlobalOutlined" />
          <span>全局变量</span>
        </div>
        <div class="sidebar-item">
          <n-icon :component="PartitionOutlined" />
          <span>全局参数</span>
        </div>
        <div class="sidebar-item">
          <n-icon :component="LockOutlined" />
          <span>Vault Secrets (密钥库)</span>
        </div>
      </div>

      <div class="sidebar-section">
        <div class="section-title-row">
          <div class="section-title">环境</div>
          <n-button quaternary circle size="tiny">
            <template #icon><n-icon :component="EllipsisOutlined" /></template>
          </n-button>
        </div>
        <div 
          v-for="env in envList" 
          :key="env.id"
          :class="['sidebar-item', 'env-item', { active: selectedEnv?.id === env.id }]"
          @click="selectEnv(env)"
        >
          <div class="env-icon-box" :style="{ color: getEnvColor(env.name) }">
            {{ env.name.slice(0, 1) }}
          </div>
          <span class="env-name">{{ env.name }}</span>
        </div>
        <div class="add-env-btn" @click="handleNewEnv">
          <n-icon :component="PlusOutlined" />
          <span>新建环境</span>
        </div>
      </div>
    </div>

    <!-- 右侧主内容 -->
    <div class="env-main-content">
      <template v-if="selectedEnv">
        <div class="content-header">
          <div class="env-title-row">
            <div class="env-icon-large" :style="{ color: getEnvColor(selectedEnv.name) }">
              {{ selectedEnv.name.slice(0, 1) }}
            </div>
            <n-input 
              v-model:value="selectedEnv.name" 
              placeholder="环境名称" 
              class="env-name-input"
              :bordered="false"
            />
          </div>
          <n-dropdown :options="shareOptions" trigger="click">
            <n-button quaternary size="small">
              <template #icon><n-icon :component="GlobalOutlined" /></template>
              共享
              <n-icon :component="DownOutlined" style="margin-left: 4px" />
            </n-button>
          </n-dropdown>
        </div>

        <n-scrollbar class="content-scroll">
          <div class="content-inner">
            <!-- 前置 URL 部分 -->
            <div class="config-section">
              <h3 class="section-sub-title">前置 URL</h3>
              <n-table :single-line="false" size="small" class="config-table">
                <thead>
                  <tr>
                    <th>模块</th>
                    <th>服务</th>
                    <th>前置 URL</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(url, idx) in envUrls" :key="idx">
                    <td class="col-module">{{ url.module }}</td>
                    <td class="col-service">{{ url.service }}</td>
                    <td class="col-url">
                      <n-input v-model:value="url.url" placeholder="http:// 或 https:// 起始的前置 URL" size="small" ghost />
                    </td>
                  </tr>
                </tbody>
              </n-table>
            </div>

            <!-- 环境变量部分 -->
            <div class="config-section">
              <div class="section-header-row">
                <h3 class="section-sub-title">环境变量</h3>
                <n-input v-model:value="varSearch" placeholder="搜索变量名" size="small" class="var-search">
                  <template #prefix><n-icon :component="SearchOutlined" /></template>
                </n-input>
              </div>
              
              <n-table :single-line="false" size="small" class="config-table var-table">
                <thead>
                  <tr>
                    <th class="col-var-name">变量名</th>
                    <th class="col-remote">远程值 <n-icon :component="QuestionCircleOutlined" /></th>
                    <th class="col-local">本地值 <n-icon :component="QuestionCircleOutlined" /></th>
                    <th class="col-action"></th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(v, idx) in filteredVars" :key="idx">
                    <td><n-input v-model:value="v.name" size="small" ghost placeholder="变量名" /></td>
                    <td><n-input v-model:value="v.remote_value" size="small" ghost placeholder="远程值" /></td>
                    <td class="local-val-col">
                      <div class="local-val-wrapper">
                        <div class="sync-info">
                          <n-icon :component="LinkOutlined" class="sync-icon" />
                          <span class="sync-text">跟随远程值</span>
                        </div>
                        <span v-if="v.remote_value" class="local-val-text">{{ v.remote_value }}</span>
                      </div>
                    </td>
                    <td class="action-col">
                      <n-button quaternary circle size="tiny" @click="removeVar(idx)">
                        <template #icon><n-icon :component="MinusCircleOutlined" /></template>
                      </n-button>
                    </td>
                  </tr>
                  <tr class="add-row" @click="addVar">
                    <td colspan="4">
                      <n-text depth="3"><n-icon :component="PlusOutlined" /> 添加变量</n-text>
                    </td>
                  </tr>
                </tbody>
              </n-table>
            </div>
          </div>
        </n-scrollbar>

        <!-- 底部按钮 -->
        <div class="content-footer">
          <n-space justify="end">
            <n-button quaternary class="close-btn">保存并关闭</n-button>
            <n-button type="primary" color="#7D33FF" class="save-btn" :loading="saving" @click="handleSave">保存</n-button>
          </n-space>
        </div>
      </template>
      
      <div v-else class="empty-state">
        <n-empty description="从左侧选择一个环境进行管理" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { 
  NIcon, NButton, NInput, NTable, NScrollbar, NSpace, NDropdown, NEmpty, NText, useMessage 
} from 'naive-ui'
import { 
  GlobalOutlined, PartitionOutlined, LockOutlined, PlusOutlined, 
  EllipsisOutlined, DownOutlined, SearchOutlined, QuestionCircleOutlined,
  LinkOutlined, MinusCircleOutlined
} from '@vicons/antd'
import execRequest from '../api/exec-request'

const message = useMessage()
const envList = ref<any[]>([])
const selectedEnv = ref<any>(null)
const varSearch = ref('')
const saving = ref(false)

// 编辑中的临时状态
const envUrls = ref<any[]>([])
const envVars = ref<any[]>([])

const shareOptions = [
  { label: '项目共享', key: 'project' },
  { label: '个人私有', key: 'private' }
]

const getEnvColor = (name: string) => {
  if (!name) return '#8792a2'
  if (name.includes('测试')) return '#7D33FF'
  if (name.includes('正式')) return '#1890ff'
  if (name.includes('pre')) return '#ff4d4f'
  return '#8792a2'
}

const filteredVars = computed(() => {
  if (!varSearch.value) return envVars.value
  return envVars.value.filter(v => v.name.toLowerCase().includes(varSearch.value.toLowerCase()))
})

const fetchEnvs = async () => {
  try {
    const res: any = await execRequest.get('/environments')
    envList.value = Array.isArray(res) ? res : []
    if (envList.value.length > 0 && !selectedEnv.value) {
      selectEnv(envList.value[0])
    }
  } catch (err) {
    console.error(err)
  }
}

const selectEnv = (env: any) => {
  selectedEnv.value = env
  envUrls.value = Array.isArray(env.urls) ? JSON.parse(JSON.stringify(env.urls)) : [
    { module: '默认模块', service: '默认服务', url: env.base_url || '' },
    { module: '开放api', service: '默认服务', url: '' }
  ]
  envVars.value = Array.isArray(env.variables) ? JSON.parse(JSON.stringify(env.variables)) : []
}

const addVar = () => {
  envVars.value.push({ name: '', remote_value: '', local_value: '', is_synced: true })
}

const removeVar = (idx: number) => {
  envVars.value.splice(idx, 1)
}

const handleNewEnv = () => {
  const newEnv = {
    name: '未命名环境',
    base_url: 'http://localhost',
    urls: [
      { module: '默认模块', service: '默认服务', url: 'http://localhost' }
    ],
    variables: []
  }
  // 实际应调用后端创建
  saveNewEnv(newEnv)
}

const saveNewEnv = async (payload: any) => {
  try {
    const res: any = await execRequest.post('/environments', payload)
    message.success('创建成功')
    await fetchEnvs()
    const list = envList.value
    if (list.length > 0) selectEnv(list[list.length - 1])
  } catch (err) {
    message.error('创建失败')
  }
}

const handleSave = async () => {
  if (!selectedEnv.value) return
  saving.value = true
  try {
    const payload = {
      name: selectedEnv.value.name,
      base_url: envUrls.value[0]?.url || '',
      urls: envUrls.value,
      variables: envVars.value
    }
    await execRequest.patch(`/environments/${selectedEnv.value.id}`, payload)
    message.success('保存成功')
    await fetchEnvs()
  } catch (err) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  fetchEnvs()
})
</script>

<style scoped>
.env-mgmt-container {
  display: flex;
  height: 100%;
  background: #f5f7fa;
}

/* 侧边栏样式 */
.env-sidebar {
  width: 260px;
  background: #fff;
  border-right: 1px solid #eef1f6;
  display: flex;
  flex-direction: column;
  padding: 16px 0;
}

.sidebar-section {
  margin-bottom: 24px;
}

.section-title {
  padding: 0 24px;
  font-size: 12px;
  color: #8792a2;
  margin-bottom: 8px;
}

.section-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-right: 16px;
}

.sidebar-item {
  height: 40px;
  display: flex;
  align-items: center;
  padding: 0 24px;
  gap: 12px;
  cursor: pointer;
  transition: all 0.2s;
  color: #1a1f36;
  font-size: 14px;
}

.sidebar-item:hover {
  background: #f4f7fa;
}

.sidebar-item.active {
  background: #f0f2f5;
  color: #7D33FF;
  font-weight: 500;
}

.env-icon-box {
  width: 20px;
  height: 20px;
  border-radius: 4px;
  background: #f0f2f5;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: bold;
}

.add-env-btn {
  margin-top: 8px;
  padding: 0 24px;
  color: #5c6676;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

/* 主内容样式 */
.env-main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  overflow: hidden;
}

.content-header {
  height: 64px;
  padding: 0 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #f0f0f0;
}

.env-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.env-icon-large {
  font-size: 18px;
  font-weight: bold;
}

.env-name-input {
  --n-font-size: 16px !important;
  --n-font-weight: 600 !important;
  width: 200px;
}

.env-name-input :deep(.n-input__input-el) {
  font-weight: 600;
}

.content-scroll {
  flex: 1;
}

.content-inner {
  padding: 32px;
  max-width: 1000px;
}

.config-section {
  margin-bottom: 40px;
}

.section-sub-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1f36;
  margin-bottom: 16px;
}

.section-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.var-search {
  width: 240px;
}

/* 表格定制 */
.config-table :deep(th) {
  background: #f8f9fc !important;
  color: #8792a2 !important;
  font-weight: normal !important;
  font-size: 12px;
}

.config-table :deep(td) {
  height: 48px;
}

.col-module { width: 160px; color: #1a1f36; }
.col-service { width: 160px; color: #1a1f36; }
.col-var-name { width: 200px; }

.local-val-col {
  background: #fafafa;
}

.local-val-wrapper {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 12px;
  color: #8792a2;
  font-size: 13px;
  height: 100%;
}

.sync-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.sync-icon {
  color: #7D33FF;
}

.local-val-text {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #1a1f36;
}

.add-row {
  cursor: pointer;
}

.action-col {
  width: 48px;
  text-align: center;
}

/* 底部按钮 */
.content-footer {
  height: 64px;
  padding: 0 32px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  border-top: 1px solid #f0f0f0;
}

.empty-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
