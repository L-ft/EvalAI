<template>
  <div class="tree-nav">
    <div class="nav-header">
      <n-input v-model:value="pattern" placeholder="搜索接口 / 目录" size="small">
        <template #prefix><n-icon :component="SearchOutlined" /></template>
      </n-input>
      
      <n-popover trigger="click" placement="bottom-end" :show-arrow="false" class="plus-popover" content-style="padding: 0;">
        <template #trigger>
          <n-button quaternary circle size="small">
            <template #icon><n-icon :component="PlusOutlined" /></template>
          </n-button>
        </template>
        
        <div class="plus-menu">
          <div class="menu-section">
            <div class="section-title">新建</div>
            <div class="grid-menu">
              <div class="grid-item primary" @click="handlePlus">
                <n-icon :component="GlobalOutlined" class="icon http" />
                <span>HTTP 接口</span>
              </div>
              <div class="grid-item">
                <n-icon :component="ThunderboltOutlined" class="icon quick" />
                <span>快捷请求</span>
              </div>
              <div class="grid-item">
                <n-icon :component="SwapOutlined" class="icon ws" />
                <span>WebSocket</span>
              </div>
              <div class="grid-item">
                <n-icon :component="ApiOutlined" class="icon socket" />
                <span>Socket.IO</span>
              </div>
              <div class="grid-item">
                <n-icon :component="LinkOutlined" class="icon webhook" />
                <span>Webhook</span>
              </div>
              <div class="grid-item">
                <n-icon :component="EllipsisOutlined" />
                <span>更多...</span>
              </div>
            </div>
            
            <div class="list-menu grid-2-col">
              <div class="list-item">
                <n-icon :component="BlockOutlined" />
                <span>数据模型</span>
              </div>
              <div class="list-item">
                <n-icon :component="FileMarkdownOutlined" />
                <span>Markdown</span>
              </div>
              <div class="list-item" @click="handleNewFolder">
                <n-icon :component="FolderOutlined" />
                <span>接口目录</span>
              </div>
              <div class="list-item">
                <n-icon :component="AppstoreOutlined" />
                <span>模块</span>
              </div>
            </div>
          </div>
          
          <n-divider style="margin: 0" />
          
          <div class="menu-section other">
            <div class="section-title">
              <span>其他</span>
              <n-text depth="3" class="more-link">更多 <n-icon :component="PlusOutlined" style="font-size: 10px" /></n-text>
            </div>
            <div class="list-menu">
              <div class="list-item with-shortcut">
                <div class="item-left">
                  <n-icon :component="ImportOutlined" />
                  <span>导入</span>
                </div>
                <n-text depth="3" class="shortcut">Ctrl + O</n-text>
              </div>
              <div class="list-item with-shortcut">
                <div class="item-left">
                  <n-icon :component="CodeOutlined" />
                  <span>导入 cURL</span>
                </div>
                <n-text depth="3" class="shortcut">Ctrl + I</n-text>
              </div>
            </div>
          </div>
        </div>
      </n-popover>
    </div>

    <n-scrollbar class="tree-wrapper">
      <n-tree
        block-line
        expand-on-click
        :data="treeData"
        :pattern="pattern"
        :render-label="renderLabel"
        :render-prefix="renderPrefix"
        :node-props="nodeProps"
        @update:selected-keys="handleSelect"
      />
    </n-scrollbar>

    <NewFolderModal 
      v-model:visible="showNewFolderModal" 
      :folders="treeData"
      :edit-data="editFolderData"
      @success="onFolderCreated"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, h, nextTick, onMounted } from 'vue'
import { 
  SearchOutlined, PlusOutlined, FolderOutlined, FileTextOutlined,
  GlobalOutlined, ThunderboltOutlined, SwapOutlined, ApiOutlined,
  LinkOutlined, EllipsisOutlined, BlockOutlined, FileMarkdownOutlined,
  AppstoreOutlined, ImportOutlined, CodeOutlined, EditOutlined, DeleteOutlined,
  BugOutlined
} from '@vicons/antd'
import { NIcon, NInput, NButton, NTree, NDropdown, NScrollbar, NPopover, NText, NDivider, useMessage, useDialog } from 'naive-ui'
import NewFolderModal from './NewFolderModal.vue'
import execRequest from '../api/exec-request'

interface TreeNode {
  id?: number
  label: string
  key: string
  type: 'folder' | 'api' | 'status'
  method?: string
  path?: string
  count?: number
  children?: TreeNode[]
  isNew?: boolean
  parent_id?: number | null
}

const emit = defineEmits(['open-tab'])
const message = useMessage()
const dialog = useDialog()

const pattern = ref('')
const x = ref(0)
const y = ref(0)
const showDropdown = ref(false)
const selectedNode = ref<TreeNode | null>(null)
const showNewFolderModal = ref(false)
const editFolderData = ref<any>(null)

const treeData = ref<TreeNode[]>([
  {
    id: 100,
    label: '新平台',
    key: 'root',
    type: 'folder',
    count: 48,
    children: [
      {
        id: 1,
        label: '认证中心',
        key: 'f-1',
        type: 'folder',
        count: 1,
        children: [
          {
            id: 10,
            label: '获取token',
            key: 'api-10',
            type: 'api',
            method: 'POST',
            count: 1,
            children: [
              { label: '成功', key: 'status-1', type: 'status' }
            ]
          }
        ]
      },
      { id: 2, label: '订单中心', key: 'f-2', type: 'folder', count: 6 },
      { id: 3, label: '终端中心', key: 'f-3', type: 'folder', count: 2 },
      { id: 4, label: '天枢', key: 'f-4', type: 'folder', count: 1 },
      { id: 5, label: '新-云链', key: 'f-5', type: 'folder', count: 8 },
      { id: 6, label: '共享池订购叠加包', key: 'f-6', type: 'folder', count: 1 }
    ]
  }
])

// 获取目录和接口列表并构建树
const fetchTreeData = async () => {
  try {
    const folders: any = await execRequest.get('/folders')
    const interfaces: any = await execRequest.get('/interfaces')
    const testCases: any = await execRequest.get('/test-cases')
    
    // 构建树形结构
    const buildTree = (parentId: number | null = null): TreeNode[] => {
      const currentLevelFolders = folders.filter((f: any) => f.parent_id === parentId)
      
      const nodes = currentLevelFolders.map((f: any) => {
        const node: TreeNode = {
          id: f.id,
          label: f.name,
          key: `f-${f.id}`,
          type: 'folder',
          parent_id: f.parent_id,
          children: []
        }
        
        // 递归子目录
        node.children = buildTree(f.id)
        
        // 加入该目录下的接口
        const folderApis = interfaces
          .filter((api: any) => api.folder_id === f.id)
          .map((api: any) => {
            const apiNode: TreeNode = {
              id: api.id,
              label: api.name,
              key: `api-${api.id}`,
              type: 'api' as const,
              method: api.method,
              path: api.path,
              parent_id: f.id,
              children: []
            }
            // 查找该接口下的调试用例
            const apiDebugCases = testCases
              .filter((tc: any) => tc.interface_id === api.id && tc.case_type === 'debug')
              .map((tc: any) => ({
                id: tc.id,
                label: tc.name,
                key: `tc-${tc.id}`,
                type: 'status' as const,
                parent_id: api.id
              }))
            apiNode.children = apiDebugCases
            return apiNode
          })
        
        node.children.push(...folderApis)
        node.count = node.children.length
        return node
      })

      // 如果是根节点，还需要加入那些 folder_id 为 null 的接口
      if (parentId === null) {
        const rootApis = interfaces
          .filter((api: any) => !api.folder_id || api.folder_id === 0)
          .map((api: any) => {
            const apiNode: TreeNode = {
              id: api.id,
              label: api.name,
              key: `api-${api.id}`,
              type: 'api' as const,
              method: api.method,
              path: api.path,
              parent_id: null,
              children: []
            }
            // 查找该接口下的调试用例
            const apiDebugCases = testCases
              .filter((tc: any) => tc.interface_id === api.id && tc.case_type === 'debug')
              .map((tc: any) => ({
                id: tc.id,
                label: tc.name,
                key: `tc-${tc.id}`,
                type: 'status' as const,
                parent_id: api.id
              }))
            apiNode.children = apiDebugCases
            return apiNode
          })
        nodes.push(...rootApis)
      }

      return nodes
    }

    const realData = buildTree(null)
    // 如果有真实数据则显示，否则显示演示数据
    if (realData.length > 0) {
      treeData.value = realData
    }
  } catch (err) {
    console.error('获取树数据失败:', err)
    // message.error('获取列表失败') // 暂时保持静默，避免演示时报错
  }
}

onMounted(() => {
  fetchTreeData()
})

const renderPrefix = () => null

const handleEditFolder = (node: TreeNode) => {
  editFolderData.value = {
    id: node.id,
    name: node.label,
    parentId: node.parent_id
  }
  showNewFolderModal.value = true
}

const handleDeleteFolder = (node: TreeNode) => {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除目录 "${node.label}" 吗？该操作不可恢复。`,
    positiveText: '确认删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await execRequest.delete(`/folders/${node.id}`)
        message.success('删除成功')
        fetchTreeData()
      } catch (err) {
        console.error(err)
      }
    }
  })
}

const menuOptions = [
  {
    label: '添加 HTTP 接口',
    key: 'add-http',
    icon: () => h(GlobalOutlined, { style: 'color: #3c91ff' })
  },
  {
    label: '添加其他类型接口',
    key: 'add-other',
    icon: () => h(EllipsisOutlined),
    children: [
      { 
        label: 'WebSocket', 
        key: 'add-ws',
        icon: () => h(SwapOutlined, { style: 'color: #f76e1c' })
      },
      { 
        label: 'Socket.IO', 
        key: 'add-socketio',
        icon: () => h(ApiOutlined, { style: 'color: #faad14' })
      },
      { 
        label: 'Webhook', 
        key: 'add-webhook',
        icon: () => h(LinkOutlined, { style: 'color: #eb2f96' })
      },
      { 
        label: 'TCP (Socket)', 
        key: 'add-tcp',
        icon: () => h(BlockOutlined, { style: 'color: #3c91ff' })
      },
      { 
        label: 'gRPC', 
        key: 'add-grpc',
        icon: () => h(ThunderboltOutlined, { style: 'color: #52c41a' })
      },
      { 
        label: 'Dubbo', 
        key: 'add-dubbo',
        icon: () => h(AppstoreOutlined, { style: 'color: #7D33FF' })
      }
    ]
  },
  {
    label: '添加 Markdown',
    key: 'add-md',
    icon: () => h(FileMarkdownOutlined)
  },
  {
    label: '添加目录',
    key: 'add-folder',
    icon: () => h(FolderOutlined)
  },
  { type: 'divider', key: 'd1' },
  {
    label: '重命名',
    key: 'rename',
    icon: () => h(EditOutlined)
  },
  {
    label: '复制',
    key: 'copy',
    icon: () => h(BlockOutlined),
    props: {
      'data-shortcut': 'Ctrl + D'
    }
  },
  {
    label: '更多',
    key: 'more',
    icon: () => h(EllipsisOutlined),
    children: [{ label: '移动到', key: 'move' }]
  },
  { type: 'divider', key: 'd2' },
  {
    label: '删除',
    key: 'delete',
    icon: () => h(DeleteOutlined, { style: 'color: #ff4d4f' }),
    props: {
      style: 'color: #ff4d4f',
      'data-shortcut': 'Del'
    }
  }
]

// 自定义菜单渲染 - 彻底重构以支持完美布局
const renderMenuOption = ({ node, option }: { node: any, option: any }) => {
  // 如果是分隔符，直接返回默认节点
  if (option.type === 'divider') return node
  
  return h('div', { 
    class: 'custom-menu-item',
    style: option.props?.style 
  }, [
    h('div', { class: 'menu-item-left' }, [
      option.icon ? h(NIcon, null, { default: option.icon }) : null,
      h('span', { class: 'menu-item-text' }, option.label)
    ]),
    h('div', { class: 'menu-item-right' }, [
      option.props?.['data-shortcut'] ? h('span', { class: 'menu-shortcut' }, option.props['data-shortcut']) : null,
      // 如果有子菜单，这里会自动留出箭头空间
      option.children ? h(NIcon, { class: 'submenu-arrow' }, { default: () => h(EllipsisOutlined) }) : null
    ])
  ])
}

const handleEditApi = (node: TreeNode) => {
  // 暂时通过 message 提示，后续可以实现编辑接口的逻辑
  message.info(`编辑接口: ${node.label}`)
}

const handleDeleteApi = (node: TreeNode) => {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除接口 "${node.label}" 吗？该操作不可恢复。`,
    positiveText: '确认删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await execRequest.delete(`/interfaces/${node.id}`)
        message.success('删除成功')
        fetchTreeData()
      } catch (err) {
        console.error(err)
      }
    }
  })
}

const renderLabel = ({ option }: { option: any }) => {
  const isApi = option.type === 'api'
  const isFolder = option.type === 'folder'
  const isStatus = option.type === 'status'
  
  return h('div', { class: 'node-content-wrapper' }, [
    // 1. 图标/前缀
    isApi 
      ? h('span', { class: `method-text ${option.method.toLowerCase()}` }, option.method) 
      : isStatus
        ? h(NIcon, { style: 'color: #3c91ff; margin-right: 4px;' }, { default: () => h(BugOutlined) })
        : h(NIcon, { class: 'folder-icon' }, { default: () => h(FolderOutlined) }),
    
    // 2. 文字标题
    h('span', { class: 'node-label' }, option.label),
    
    // 3. 数量显示
    option.count ? h('span', { class: 'node-count' }, `(${option.count})`) : null,
    
    // 4. 操作按钮（靠最右侧）
    !isStatus ? h('div', { class: 'node-actions' }, [
      // 新增 + 按钮（仅目录显示）
      isFolder ? h(NButton, {
        quaternary: true, circle: true, size: 'tiny', class: 'action-btn add',
        onClick: (e: MouseEvent) => { 
          e.stopPropagation()
          selectedNode.value = option
          handlePlus()
        }
      }, { icon: () => h(NIcon, null, { default: () => h(PlusOutlined) }) }) : null,
      
      h(NButton, {
        quaternary: true, circle: true, size: 'tiny', class: 'action-btn edit',
        onClick: (e: MouseEvent) => { 
          e.stopPropagation()
          isApi ? handleEditApi(option) : handleEditFolder(option)
        }
      }, { icon: () => h(NIcon, null, { default: () => h(EditOutlined) }) }),
      h(NButton, {
        quaternary: true, circle: true, size: 'tiny', class: 'action-btn delete',
        onClick: (e: MouseEvent) => { 
          e.stopPropagation()
          isApi ? handleDeleteApi(option) : handleDeleteFolder(option)
        }
      }, { icon: () => h(NIcon, null, { default: () => h(DeleteOutlined) }) })
    ]) : null
  ])
}

const nodeProps = ({ option }: { option: any }) => ({
  // 移除右键菜单处理
})

const handleSelect = (keys: string[], options: any[]) => {
  if (options[0]?.type === 'api' || options[0]?.type === 'status') {
    emit('open-tab', options[0])
  }
}

const handlePlus = () => {
  const newApi: TreeNode = {
    label: '新接口',
    key: `api-${Date.now()}`,
    type: 'api',
    method: 'GET',
    path: '/new-api',
    isNew: true,
    parent_id: null
  }
  
  // 如果当前有选中的目录，则添加到该目录下
  if (selectedNode.value && selectedNode.value.type === 'folder') {
    if (!selectedNode.value.children) selectedNode.value.children = []
    selectedNode.value.children.push(newApi)
    newApi.parent_id = selectedNode.value.id
  } else if (treeData.value.length > 0 && treeData.value[0].type === 'folder') {
    // 否则默认添加到第一个目录
    if (!treeData.value[0].children) treeData.value[0].children = []
    treeData.value[0].children!.push(newApi)
  } else {
    treeData.value.push(newApi)
  }
  
  emit('open-tab', newApi)
  selectedNode.value = null // 清空选中状态
}

const handleNewFolder = () => {
  editFolderData.value = null
  showNewFolderModal.value = true
}

const onFolderCreated = () => {
  fetchTreeData()
}

const handleMenuSelect = (key: string) => {
  showDropdown.value = false
  if (!selectedNode.value) return

  switch (key) {
    case 'add-folder':
      handleNewFolder()
      break
    case 'rename':
      handleEditFolder(selectedNode.value)
      break
    case 'delete':
      handleDeleteFolder(selectedNode.value)
      break
  }
}

defineExpose({
  fetchTreeData
})
</script>

<style scoped>
.tree-nav { 
  height: 100%; 
  display: flex; 
  flex-direction: column; 
  background: #fff; /* 背景改为白色 */
  user-select: none;
}
.nav-header { 
  padding: 16px 12px; 
  display: flex; 
  gap: 8px; 
  background: #fff;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04); 
}
.tree-wrapper { 
  flex: 1; 
  padding: 8px 0; 
}
.node-content-wrapper { 
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  flex-wrap: nowrap !important;
  width: 100%;
  height: 30px;
  gap: 8px;
  position: relative;
}
.node-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #1a1f36;
  flex: 1;
  min-width: 0;
}
.node-count {
  color: #8792a2;
  font-size: 12px;
  margin-left: 4px;
  flex-shrink: 0;
}
/* 操作按钮组样式 */
.node-actions {
  display: flex;
  align-items: center;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.2s;
  margin-left: auto;
  flex-shrink: 0;
}
:deep(.n-tree-node-content:hover) .node-actions {
  opacity: 1;
}
.action-btn {
  color: #8792a2 !important;
  transition: all 0.2s !important;
}
.action-btn:hover {
  transform: scale(1.1);
}
.action-btn.add:hover {
  color: #7D33FF !important;
  background-color: rgba(125, 51, 255, 0.1) !important;
}
.action-btn.edit:hover {
  color: #7D33FF !important;
  background-color: rgba(125, 51, 255, 0.1) !important;
}
.action-btn.delete:hover {
  color: #ff4d4f !important;
  background-color: rgba(255, 77, 79, 0.1) !important;
}

/* 覆盖 Naive UI 内部样式 */
:deep(.n-tree-node-content__label) {
  flex: 1;
  min-width: 0;
  display: flex !important;
  align-items: center;
}
:deep(.n-tree-node-content) { 
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  flex-wrap: nowrap !important;
  border-radius: 4px; 
  margin: 0 8px; 
  padding: 0 8px !important;
  transition: all 0.2s;
  overflow: hidden;
}
:deep(.n-tree-node-content--selected) { 
  background-color: rgba(125, 51, 255, 0.08) !important; 
}
:deep(.n-tree-node-content--selected .node-label) {
  color: #7D33FF !important;
  font-weight: 500;
}
:deep(.n-tree-node-content:hover) {
  background-color: #f4f7fa !important; /* 悬停颜色稍淡 */
}

/* 菜单样式定制 */
.custom-menu-item {
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  width: 100% !important;
  min-width: 200px;
  padding: 0;
  box-sizing: border-box;
  flex-wrap: nowrap !important; /* 核心：禁止任何形式的折行 */
}
.menu-item-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}
.menu-item-text {
  font-size: 13px;
  white-space: nowrap;
}
.menu-item-right {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-left: 20px;
  flex-shrink: 0;
}
.menu-shortcut {
  font-size: 11px;
  color: #8792a2;
  background: #f0f2f5;
  padding: 1px 6px;
  border-radius: 4px;
  font-family: monospace;
}
.submenu-arrow {
  font-size: 12px;
  color: #ccc;
  transform: rotate(-90deg); /* 模拟子菜单箭头 */
}

/* 覆盖 Naive UI 默认 padding */
:deep(.n-dropdown-option-body) {
  padding: 0 !important;
}
:deep(.n-dropdown-option-body__prefix) {
  display: none !important; /* 隐藏默认图标占位，使用自定义布局 */
}
:deep(.n-dropdown-option-body__label) {
  padding: 0 !important;
  width: 100%;
}
:deep(.n-dropdown-option) {
  padding: 4px 12px !important;
}

/* 适配 dropdown 的子菜单图标 */
:deep(.n-dropdown-option-body__prefix) {
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 新建菜单弹出层样式 */
.plus-menu {
  width: 320px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.menu-section {
  padding: 16px;
}

.section-title {
  font-size: 14px;
  color: #8792a2;
  margin-bottom: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.grid-menu {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  margin-bottom: 16px;
}

.grid-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  color: #1a1f36;
}

.grid-item:hover {
  background: #f4f7fa;
}

.grid-item.primary {
  background: rgba(125, 51, 255, 0.05);
}

.grid-item.primary:hover {
  background: rgba(125, 51, 255, 0.1);
}

.grid-item .icon {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #fff;
}

.icon.http { background: #3c91ff; }
.icon.quick { background: #52c41a; }
.icon.ws { background: #f76e1c; }
.icon.socket { background: #faad14; }
.icon.webhook { background: #eb2f96; }

.list-menu {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.grid-2-col {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 4px;
}

.list-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  color: #1a1f36;
}

.list-item:hover {
  background: #f4f7fa;
}

.list-item .n-icon {
  font-size: 16px;
  color: #8792a2;
}

.list-item.with-shortcut {
  justify-content: space-between;
}

.item-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.shortcut {
  font-size: 11px;
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 4px;
}

.more-link {
  font-size: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 2px;
}
</style>
