<template>
  <div class="api-debug-container">
    <!-- 1. 顶部操作栏 -->
    <div class="debug-header">
      <div class="method-url-group">
        <n-input-group>
          <n-button strong secondary class="method-btn" :class="method.toLowerCase()">
            {{ method }}
          </n-button>
          <div class="url-input-wrapper">
            <span class="base-url">{{ envBaseUrl }}</span>
            <n-input 
              v-model:value="path" 
              placeholder="接口路径" 
              ghost 
              class="path-input"
            />
          </div>
        </n-input-group>
      </div>
      <n-space :size="12">
        <n-button-group>
          <n-button 
            type="primary" 
            color="#7D33FF" 
            class="send-btn" 
            :loading="sending"
            @click="handleSend"
          >
            发送
          </n-button>
          <n-button type="primary" color="#7D33FF" style="padding: 0 8px">
            <template #icon><n-icon :component="DownOutlined" /></template>
          </n-button>
        </n-button-group>
        
        <template v-if="data?.isTestCase">
          <n-button secondary @click="handleUpdateCase">保存</n-button>
          <n-button secondary @click="handleDeleteCase" class="delete-btn">删除</n-button>
        </template>
        <template v-else>
          <n-button secondary>暂存</n-button>
          <n-button secondary @click="showSaveCaseModal = true">保存为用例</n-button>
        </template>
      </n-space>
    </div>

    <!-- 4. 保存为用例弹窗 -->
    <n-modal
      v-model:show="showSaveCaseModal"
      preset="card"
      title="保存为用例"
      class="save-case-modal"
      :segmented="{ content: 'soft' }"
      :style="{ width: '440px', borderRadius: '12px' }"
    >
      <div class="modal-form">
        <div class="form-item">
          <div class="form-label">用例名称 <span class="required">*</span></div>
          <div class="case-name-input-group">
            <span class="prefix">{{ data?.label || '获取token' }} (</span>
            <n-select
              v-model:value="caseName"
              filterable
              tag
              placeholder="用例名称"
              :options="caseNameOptions"
              class="case-name-select"
            />
            <span class="suffix">)</span>
          </div>
        </div>

        <div class="form-item">
          <div class="form-label">用例类型</div>
          <n-radio-group v-model:value="caseType" name="caseType">
            <n-space>
              <n-radio value="debug">调试用例</n-radio>
              <n-radio value="test">测试用例</n-radio>
            </n-space>
          </n-radio-group>
        </div>

        <div class="form-item checkbox-item">
          <n-checkbox v-model:checked="saveResponse">
            同时保存响应
          </n-checkbox>
        </div>
      </div>
      <template #footer>
        <div class="modal-footer">
          <n-space justify="end">
            <n-button @click="showSaveCaseModal = false">取消</n-button>
            <n-button type="primary" color="#7D33FF" @click="handleSaveCase">保存</n-button>
          </n-space>
        </div>
      </template>
    </n-modal>

    <!-- 2. 请求参数区域 -->
    <div class="debug-content" :style="{ height: debugContentHeight + 'px', flex: 'none' }">
      <n-tabs type="line" animated class="param-tabs" v-model:value="activeTab">
        <n-tab-pane name="params" :tab="`Params ${queryParams.length > 0 ? queryParams.length : ''}`">
          <div class="pane-content">
            <n-empty v-if="queryParams.length === 0" description="暂无 Query 参数" />
            <n-table v-else :single-line="false" size="small" class="param-table">
              <thead>
                <tr>
                  <th>参数名</th>
                  <th>类型</th>
                  <th>示例值</th>
                  <th>说明</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(row, index) in queryParams" :key="index">
                  <td><n-input v-model:value="row.name" size="small" ghost /></td>
                  <td><n-input v-model:value="row.type" size="small" ghost /></td>
                  <td><n-input v-model:value="row.example" size="small" ghost /></td>
                  <td><n-input v-model:value="row.desc" size="small" ghost /></td>
                </tr>
              </tbody>
            </n-table>
          </div>
        </n-tab-pane>
        <n-tab-pane name="body" tab="Body">
          <div class="pane-content">
            <!-- Body 类型选择器 (仿 Segment 样式) -->
            <div class="body-type-selector">
              <span 
                v-for="opt in bodyTypeOptions" 
                :key="opt.value"
                :class="['type-item', { active: bodyType === opt.value }]"
                :data-type="opt.value"
                @click="bodyType = opt.value"
              >
                {{ opt.label }}
              </span>
            </div>

            <!-- JSON 编辑器部分 (仅在 JSON 选中时展示) -->
            <div v-if="bodyType === 'json'" class="json-editor-container">
              <div class="json-toolbar">
                <n-button size="tiny" secondary class="dynamic-value-btn">
                  <template #icon><n-icon :component="ThunderboltOutlined" /></template>
                  动态值
                </n-button>
                <div class="json-toolbar-right">
                  <div class="warning-tag">
                    <n-icon :component="InfoCircleOutlined" /> 不一致
                  </div>
                  <n-button text size="tiny"><template #icon><n-icon :component="CodeOutlined" /></template> 提取</n-button>
                  <n-button text size="tiny"><template #icon><n-icon :component="FormatPainterOutlined" /></template> 格式化</n-button>
                  <n-icon :component="MenuOutlined" class="more-icon" />
                </div>
              </div>
              <div class="editor-area">
                <div class="line-numbers">1</div>
                <textarea 
                  v-model="bodyJsonContent" 
                  class="json-textarea" 
                  spellcheck="false"
                ></textarea>
              </div>
            </div>
            <div v-else class="empty-body-pane">
              <n-empty :description="`暂未实现 ${bodyType} 预览`" />
            </div>
          </div>
        </n-tab-pane>
        <n-tab-pane name="headers" :tab="`Headers ${headerParams.length > 0 ? headerParams.length : ''}`">
           <div class="pane-content">
            <n-table :single-line="false" size="small" class="param-table">
              <thead>
                <tr>
                  <th>参数名</th>
                  <th>类型</th>
                  <th>示例值</th>
                  <th>说明</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(row, index) in headerParams" :key="index">
                  <td><n-input v-model:value="row.name" size="small" ghost /></td>
                  <td><n-input v-model:value="row.type" size="small" ghost /></td>
                  <td><n-input v-model:value="row.example" size="small" ghost /></td>
                  <td><n-input v-model:value="row.desc" size="small" ghost /></td>
                </tr>
              </tbody>
            </n-table>
          </div>
        </n-tab-pane>
        <n-tab-pane name="cookies" tab="Cookies" />
        <n-tab-pane name="auth" tab="Auth" />
        <n-tab-pane name="pre" tab="前置操作" />
        <n-tab-pane name="post" :tab="`后置操作 ${postOperations.length > 0 ? postOperations.length : ''}`">
          <div class="pane-content post-ops-pane">
            <!-- 1. 已添加的后置操作列表 -->
            <div class="post-ops-list">
              <div v-for="(op, index) in postOperations" :key="index" class="post-op-item-wrapper">
                <div :class="['post-op-item', { 'is-editing': editingOpIndex === index }]">
                  <div class="op-drag-handle"><n-icon :component="MenuOutlined" /></div>
                    <div class="op-main-content" @click="editingOpIndex = editingOpIndex === index ? null : index">
                      <n-icon :component="CheckCircleFilled" class="op-status-icon" />
                      <span class="op-type-label">{{ op.type === 'extract' ? '提取变量' : '断言' }}</span>
                      
                      <!-- 展示模式 -->
                      <template v-if="editingOpIndex !== index">
                        <template v-if="op.type === 'extract'">
                          <span class="op-name-tag">{{ op.config?.name || op.name }}</span>
                          <span class="op-var-scope">环境变量</span>
                          <span class="op-details">Response JSON ({{ op.config?.expression || op.expression }})</span>
                        </template>
                        <template v-else>
                          <span class="op-summary-text">
                            {{ op.config?.target_label || 'Response JSON' }} 
                            {{ assertOperators.find(o => o.value === op.config?.operator)?.label || '等于' }}
                            {{ op.config?.value || '' }}
                          </span>
                        </template>
                      </template>
                      
                      <!-- 编辑模式标题栏占位 -->
                      <template v-else>
                        <span class="editing-text">正在编辑...</span>
                      </template>
                    </div>
                  <div class="op-right-actions">
                    <n-switch v-model:value="op.enabled" size="small" @click.stop />
                    <n-icon :component="DeleteOutlined" class="action-icon delete" @click.stop="postOperations.splice(index, 1)" />
                    <n-icon :component="editingOpIndex === index ? UpOutlined : RightOutlined" class="action-icon" @click="editingOpIndex = editingOpIndex === index ? null : index" />
                  </div>
                </div>

                <!-- 1:1 还原 Apifox 的编辑面板 -->
                <div v-if="editingOpIndex === index" class="op-edit-panel">
                  <div v-if="op.type === 'extract'" class="extract-editor">
                    <div class="edit-row">
                      <div class="edit-col">
                        <div class="edit-label">变量名</div>
                        <n-input v-model:value="op.config.name" size="small" placeholder="变量名" />
                      </div>
                      <div class="edit-col">
                        <div class="edit-label">作用域</div>
                        <n-select v-model:value="op.config.target" size="small" :options="[{label:'环境变量', value:'environment'}]" />
                      </div>
                    </div>
                    <div class="edit-row mt-12">
                      <div class="edit-col">
                        <div class="edit-label">提取源</div>
                        <n-select v-model:value="op.config.source" size="small" :options="[{label:'Response JSON', value:'json'}]" />
                      </div>
                      <div class="edit-col flex-2">
                        <div class="edit-label">JSONPath 表达式</div>
                        <n-input v-model:value="op.config.expression" size="small" placeholder="例如：$.data.id" />
                      </div>
                    </div>
                  </div>
                  <div v-else-if="op.type === 'assertion'" class="assertion-editor">
                    <div class="edit-form">
                      <div class="edit-form-row">
                        <div class="edit-form-label">断言名称</div>
                        <div class="edit-form-content">
                          <n-input v-model:value="op.config.name" size="small" placeholder="可不填" />
                        </div>
                      </div>
                      
                      <div class="edit-form-row">
                        <div class="edit-form-label">断言对象</div>
                        <div class="edit-form-content">
                          <n-select v-model:value="op.config.target" size="small" :options="assertTargets" @update:value="(val) => {
                            op.config.target_label = assertTargets.find(t => t.value === val)?.label
                          }" />
                        </div>
                      </div>

                      <div v-if="op.config.target === 'response_json'" class="edit-form-row">
                        <div class="edit-form-label">JSONPath 表达式 <n-icon :component="QuestionCircleOutlined" class="label-icon" /></div>
                        <div class="edit-form-content flex-row">
                          <n-input v-model:value="op.config.expression" size="small" placeholder="JSONPath 表达式，如：$.store.book[0].title">
                            <template #suffix>
                              <n-icon :component="ThunderboltOutlined" class="wand-icon" />
                            </template>
                          </n-input>
                          <div class="flex-row-append">
                            <span class="append-text">继续提取</span>
                            <n-switch size="small" />
                            <span class="append-text ml-12">index</span>
                            <n-input size="small" class="index-input" placeholder="" />
                          </div>
                        </div>
                      </div>

                      <div class="edit-form-row">
                        <div class="edit-form-label">断言</div>
                        <div class="edit-form-content flex-row">
                          <n-select v-model:value="op.config.operator" size="small" :options="assertOperators" class="operator-select" />
                          <n-input v-model:value="op.config.value" size="small" placeholder="期望值" />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 2. 添加按钮 (带虚线框) -->
            <div class="add-op-dashed-box">
              <n-dropdown 
                trigger="click" 
                :options="addOpOptions" 
                @select="handleAddOp"
                placement="bottom"
              >
                <div class="add-op-trigger">
                  <span>添加后置操作</span>
                  <n-icon :component="DownOutlined" size="12" />
                </div>
              </n-dropdown>
            </div>

            <!-- 3. 快速新增/导入面板 -->
            <div class="quick-op-panel">
              <div class="quick-section">
                <span class="section-label">新增</span>
                <div class="quick-items">
                  <div class="quick-item" @click="handleAddOp('assertion')">
                    <n-icon :component="CheckCircleFilled" color="#ff4d4f" />
                    <span>断言</span>
                  </div>
                  <div class="quick-item" @click="handleAddOp('extract')">
                    <n-icon :component="ThunderboltOutlined" color="#faad14" />
                    <span>提取变量</span>
                  </div>
                  <div class="quick-item" @click="handleAddOp('db')">
                    <n-icon :component="DatabaseOutlined" color="#722ed1" />
                    <span>数据库操作</span>
                  </div>
                  <div class="quick-item" @click="handleAddOp('script')">
                    <n-icon :component="CodeOutlined" color="#1890ff" />
                    <span>自定义脚本</span>
                  </div>
                  <div class="quick-item" @click="handleAddOp('public_script')">
                    <n-icon :component="ShareAltOutlined" color="#fa8c16" />
                    <span>公共脚本</span>
                  </div>
                  <div class="quick-item" @click="handleAddOp('wait')">
                    <n-icon :component="ReloadOutlined" color="#13c2c2" />
                    <span>等待时间</span>
                  </div>
                </div>
              </div>
              <div class="quick-section">
                <span class="section-label">导入</span>
                <div class="quick-items">
                  <div class="quick-item import-item">
                    <n-icon :component="DownloadOutlined" color="#8792a2" />
                    <span>从其它接口/用例/目录导入</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </n-tab-pane>
        <n-tab-pane name="settings" tab="设置" />
      </n-tabs>
    </div>

    <!-- 上下拖拽手柄 -->
    <div class="panel-resizer-v" @mousedown="startResizeV"></div>

    <!-- 3. 返回响应区域 -->
    <div class="debug-footer">
      <div class="footer-header">
        <div class="footer-tabs">
          <n-tabs type="line" size="small" v-model:value="responseActiveTab">
            <n-tab-pane name="body" tab="Body" />
            <n-tab-pane name="cookie" tab="Cookie" />
            <n-tab-pane name="header" :tab="`Header ${responseResult?.headers ? Object.keys(responseResult.headers).length : 0}`" />
            <n-tab-pane name="console" tab="控制台 1" />
            <n-tab-pane name="request" tab="实际请求" />
          </n-tabs>
        </div>
        <div class="footer-actions">
          <n-space align="center" :size="16">
            <div v-if="responseTime" class="status-info-group">
              <!-- 1:1 还原状态码 Tooltip -->
              <n-tooltip trigger="hover" placement="bottom" :style="{ padding: '12px' }">
                <template #trigger>
                  <span class="status-code-tag" :class="{ 'success': String(responseStatus).startsWith('2') }">{{ responseStatus }}</span>
                </template>
                <div class="status-tooltip-content">
                  <div class="status-tooltip-title">
                    <span class="status-dot" :class="{ 'success': String(responseStatus).startsWith('2') }"></span>
                    {{ responseStatus }} {{ responseStatus === '200' ? 'OK 成功' : 'Error' }}
                  </div>
                  <div class="status-tooltip-desc">
                    {{ responseStatus === '200' ? '请求成功，服务器已按要求响应' : '请求处理过程中出错' }}
                  </div>
                </div>
              </n-tooltip>
              <span class="res-meta-item">{{ Math.round(responseTime) }} ms</span>
              <span class="res-meta-item">{{ responseSize || '2.78K' }}</span>
            </div>
            <n-icon :component="ShareAltOutlined" class="share-icon" />
            <div class="validation-control-group">
              <span class="v-label">校验响应</span>
              <n-switch size="small" v-model:value="validateResponse" />
            </div>
            <div v-if="responseResult && validateResponse" class="pass-badge">
              <n-icon :component="CheckCircleFilled" />
              通过
            </div>
          </n-space>
        </div>
      </div>
      <div class="response-content-wrapper">
        <div class="response-main-area">
          <div class="response-toolbar" v-if="['body', 'cookie', 'header'].includes(responseActiveTab)">
            <div class="toolbar-left">
              <span class="tool-item active">Pretty</span>
              <span class="tool-item">Raw</span>
              <span class="tool-item">Preview</span>
              <span class="tool-item">Visualize</span>
              <n-divider vertical />
              <span class="tool-item">JSON <n-icon :component="DownOutlined" size="10" /></span>
              <span class="tool-item">utf8 <n-icon :component="DownOutlined" size="10" /></span>
            </div>
            <div class="toolbar-right">
              <n-icon :component="DownloadOutlined" class="tool-icon" />
              <n-icon :component="CopyOutlined" class="tool-icon" />
              <n-icon :component="SearchOutlined" class="tool-icon" />
            </div>
          </div>
          <div class="response-body-area">
            <div v-if="responseResult" class="response-result">
              <!-- Body Tab -->
              <template v-if="responseActiveTab === 'body'">
                <div class="line-numbers-col">
                  <div v-for="n in responseLineCount" :key="n" class="ln">{{ n }}</div>
                </div>
                <pre class="json-display">{{ formatResponse(responseResult) }}</pre>
              </template>
              <!-- Header Tab -->
              <template v-else-if="responseActiveTab === 'header'">
                <div class="header-table-wrapper">
                  <table class="header-simple-table">
                    <thead>
                      <tr><th>名称</th><th>值</th></tr>
                    </thead>
                    <tbody>
                      <tr v-for="(val, key) in (responseResult?.headers || {})" :key="key">
                        <td class="h-key">{{ key }}</td>
                        <td class="h-val">{{ val }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </template>
              <!-- Assertion Result Tab -->
              <template v-else-if="responseActiveTab === 'assert'">
                <div class="assertion-results-wrapper">
                  <div v-if="assertionResults.length === 0" class="no-assertion">
                    <n-empty description="本次运行未执行断言" />
                  </div>
                  <div v-else class="assertion-list">
                    <div v-for="(res, idx) in assertionResults" :key="idx" class="assertion-result-item">
                      <n-icon :component="res.status === 'pass' ? CheckCircleFilled : CloseCircleFilled" :class="['res-icon', res.status]" />
                      <div class="res-info">
                        <div class="res-name">{{ res.name }}</div>
                        <div class="res-msg">{{ res.message }}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </template>
              <!-- Console Tab -->
              <template v-else-if="responseActiveTab === 'console'">
                <div class="console-pane">
                  <div v-if="consoleLogs.length === 0" class="no-console">
                    <n-empty description="暂无日志信息" />
                  </div>
                  <div v-else class="console-log-list">
                    <div v-for="(log, idx) in consoleLogs" :key="idx" :class="['console-log-line', log.type]">
                      <span class="log-time">{{ log.time }}</span>
                      <span class="log-msg">{{ log.message }}</span>
                    </div>
                  </div>
                </div>
              </template>
              <!-- Actual Request Tab -->
              <template v-else-if="responseActiveTab === 'request'">
                <div class="actual-request-wrapper">
                  <div class="request-section">
                    <div class="section-label">请求 URL</div>
                    <div class="url-line">
                      <span class="method-text" :class="actualRequest?.method?.toLowerCase()">{{ actualRequest?.method }}</span>
                      <span class="url-text">{{ actualRequest?.url }}</span>
                    </div>
                  </div>
                  
                  <div class="request-section">
                    <div class="section-label">Header</div>
                    <table class="header-simple-table">
                      <thead>
                        <tr><th>名称</th><th>值</th></tr>
                      </thead>
                      <tbody>
                        <tr v-for="(val, key) in (actualRequest?.headers || {})" :key="key">
                          <td class="h-key">{{ key }}</td>
                          <td class="h-val">{{ val }}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>

                  <div v-if="actualRequest?.body" class="request-section">
                    <div class="section-label">Body <span class="body-type-small">{{ actualRequest.bodyType }}</span></div>
                    <pre class="json-display request-body-pre">{{ actualRequest.body || '(空)' }}</pre>
                  </div>

                  <!-- 请求代码生成部分 -->
                  <div class="code-generation-section">
                    <div class="section-label">请求代码</div>
                    <div class="code-tabs-wrapper">
                      <!-- 语言切换 -->
                      <div class="lang-tabs">
                        <div 
                          v-for="lang in codeLangs" 
                          :key="lang"
                          :class="['lang-item', { active: selectedCodeLang === lang }]"
                          @click="selectedCodeLang = lang"
                        >
                          {{ lang }}
                        </div>
                      </div>
                      
                      <!-- 库切换 (如果有) -->
                      <div v-if="codeLibs[selectedCodeLang]" class="lib-tabs">
                        <div 
                          v-for="lib in codeLibs[selectedCodeLang]" 
                          :key="lib"
                          :class="['lib-item', { active: selectedCodeLib === lib }]"
                          @click="selectedCodeLib = lib"
                        >
                          {{ lib }}
                        </div>
                      </div>

                      <!-- 代码展示区域 -->
                      <div class="generated-code-container">
                        <div class="code-line-numbers">
                          <div v-for="n in codeLineCount" :key="n" class="ln">{{ n }}</div>
                        </div>
                        <pre class="code-display">{{ generatedCode }}</pre>
                      </div>
                    </div>
                  </div>
                </div>
              </template>
              <div v-else class="response-body-placeholder">
                <n-empty :description="`暂未实现 ${responseActiveTab} 预览`" />
              </div>
            </div>
            <div v-else class="response-body-placeholder">
              <div class="res-dots">...</div>
            </div>
          </div>
        </div>

        <!-- 拖拽手柄 -->
        <div class="panel-resizer" @mousedown="startResize"></div>

        <!-- 1:1 还原右侧校验面板 -->
        <div class="validation-side-panel" v-if="responseResult && validateResponse" :style="{ width: validationPanelWidth + 'px' }">
          <div class="validation-body-new">
            <div class="v-section-item">
              <div class="v-section-label">校验响应结果</div>
              <div class="v-result-line success">
                <n-icon :component="CheckCircleFilled" class="v-icon-new pass" />
                <span class="v-text">响应的数据结构与接口定义一致</span>
              </div>
            </div>
            
            <div class="v-section-item mt-20">
              <div class="v-section-label">断言结果</div>
              <div class="v-assertion-list">
                <div v-for="(res, idx) in assertionResults" :key="idx" class="v-result-line" :class="res.status">
                  <span class="v-index">{{ idx + 1 }}.</span>
                  <n-icon :component="res.status === 'pass' ? CheckCircleFilled : CloseCircleFilled" :class="['v-icon-new', res.status]" />
                  <span class="v-text">{{ res.name }}</span>
                  <template v-if="res.status === 'fail'">
                    <div class="v-error-detail">
                      AssertionError: expected '{{ res.actual }}' to deeply equal '{{ res.expected }}'
                    </div>
                  </template>
                </div>
                <div v-if="assertionResults.length === 0" class="v-empty-text">
                  暂无断言结果
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed } from 'vue'
import { 
  NInput, NButton, NButtonGroup, NInputGroup, NIcon, NSpace, NTabs, NTabPane, 
  NTable, NEmpty, NSwitch, NSelect, NModal, NRadioGroup, NRadio, NCheckbox,
  NTooltip, useMessage
} from 'naive-ui'
import { 
  DownOutlined, ThunderboltOutlined, InfoCircleOutlined, 
  CodeOutlined, FormatPainterOutlined, MenuOutlined,
  BugOutlined, ReloadOutlined, LinkOutlined, ShareAltOutlined,
  CheckCircleFilled, DownloadOutlined, CopyOutlined, SearchOutlined,
  DatabaseOutlined, RightOutlined, EllipsisOutlined, DeleteOutlined, UpOutlined,
  QuestionCircleOutlined
} from '@vicons/antd'
import execRequest from '../api/exec-request'

const props = defineProps<{
  data: any
  envBaseUrl?: string
  envId?: number | string | null
}>()

const emit = defineEmits(['save-success', 'delete-success'])

const message = useMessage()
const editableName = ref('')
const method = ref(props.data?.method || 'GET')
const path = ref(props.data?.path || '')
const queryParams = ref<any[]>([])
const headerParams = ref<any[]>([])
const postOperations = ref<any[]>([])
const editingOpIndex = ref<number | null>(null) // 当前正在编辑的操作索引

const assertTargets = [
  { label: 'Response Text', value: 'response_text' },
  { label: 'Response JSON', value: 'response_json' },
  { label: 'Response XML', value: 'response_xml' },
  { label: 'Response Header', value: 'response_header' },
  { label: 'Response Cookie', value: 'response_cookie' },
  { label: 'HTTP Code', value: 'status_code' },
  { label: '环境变量', value: 'env_var' },
  { label: '全局变量', value: 'global_var' }
]

const assertOperators = [
  { label: '等于', value: 'equals' },
  { label: '不等于', value: 'not_equals' },
  { label: '存在', value: 'exists' },
  { label: '不存在', value: 'not_exists' },
  { label: '小于', value: 'less_than' },
  { label: '小于或等于', value: 'less_than_or_equals' },
  { label: '大于', value: 'greater_than' },
  { label: '大于或等于', value: 'greater_than_or_equals' },
  { label: '正则匹配', value: 'regex' },
  { label: '包含', value: 'contains' }
]

const bodyType = ref('json')
const bodyJsonContent = ref('')
const activeTab = ref('body')
const responseActiveTab = ref('body')
const validateResponse = ref(true)
const responseStatus = ref('200')
const sending = ref(false)
const responseResult = ref<any>(null)
const actualRequest = ref<any>(null)
const responseTime = ref(0)
const responseSize = ref('')
const assertionResults = ref<any[]>([])
const consoleLogs = ref<any[]>([]) // 新增控制台日志

// 响应区域宽度控制
const validationPanelWidth = ref(300)
const isResizing = ref(false)

// 上下区域高度控制
const debugContentHeight = ref(400)
const isResizingV = ref(false)

const startResizeV = (e: MouseEvent) => {
  isResizingV.value = true
  document.addEventListener('mousemove', handleResizeV)
  document.addEventListener('mouseup', stopResizeV)
  document.body.style.cursor = 'row-resize'
}

const handleResizeV = (e: MouseEvent) => {
  if (!isResizingV.value) return
  const container = document.querySelector('.api-debug-container')
  if (container) {
    const containerRect = container.getBoundingClientRect()
    // 计算相对于容器顶部的偏移，减去 header 的高度 (约 56px)
    const headerHeight = 56
    const newHeight = e.clientY - containerRect.top - headerHeight
    if (newHeight > 150 && newHeight < containerRect.height - 150) {
      debugContentHeight.value = newHeight
    }
  }
}

const stopResizeV = () => {
  isResizingV.value = false
  document.removeEventListener('mousemove', handleResizeV)
  document.removeEventListener('mouseup', stopResizeV)
  document.body.style.cursor = ''
}

const startResize = (e: MouseEvent) => {
  isResizing.value = true
  document.addEventListener('mousemove', handleResize)
  document.addEventListener('mouseup', stopResize)
  document.body.style.cursor = 'col-resize'
}

const handleResize = (e: MouseEvent) => {
  if (!isResizing.value) return
  // 获取容器宽度并计算右侧面板宽度
  const container = document.querySelector('.response-content-wrapper')
  if (container) {
    const containerRect = container.getBoundingClientRect()
    const newWidth = containerRect.right - e.clientX
    if (newWidth > 200 && newWidth < 600) {
      validationPanelWidth.value = newWidth
    }
  }
}

const stopResize = () => {
  isResizing.value = false
  document.removeEventListener('mousemove', handleResize)
  document.removeEventListener('mouseup', stopResize)
  document.body.style.cursor = ''
}

// 请求代码相关
const selectedCodeLang = ref('Python')
const selectedCodeLib = ref('http.client')
const codeLangs = ['Shell', 'JavaScript', 'Java', 'Swift', 'Go', 'PHP', 'Python', 'HTTP', 'C', 'C#', 'Objective-C', 'Ruby', 'OCaml', 'Dart', 'R']
const codeLibs: Record<string, string[]> = {
  'Python': ['http.client', 'Requests'],
  'JavaScript': ['Fetch', 'Axios', 'XHR'],
  'Go': ['Native'],
  'Java': ['OkHttp', 'Unirest']
}

// 切换语言时自动选中该语言的第一个库
watch(selectedCodeLang, (newLang) => {
  if (codeLibs[newLang] && codeLibs[newLang].length > 0) {
    selectedCodeLib.value = codeLibs[newLang][0]
  } else {
    selectedCodeLib.value = ''
  }
})

const generatedCode = computed(() => {
  if (!actualRequest.value) return ''
  
  const req = actualRequest.value
  const urlObj = new URL(req.url)
  const host = urlObj.host
  const pathWithQuery = urlObj.pathname + urlObj.search
  
  // Shell / cURL
  if (selectedCodeLang.value === 'Shell') {
    let code = `curl --request ${req.method} \\\n`
    code += `  --url ${req.url} \\\n`
    Object.entries(req.headers).forEach(([key, val]) => {
      code += `  --header '${key}: ${val}' \\\n`
    })
    if (req.body) {
      code += `  --data '${req.body}'`
    } else {
      code = code.trim().slice(0, -1) // 移除最后的反斜杠
    }
    return code
  }

  // JavaScript
  if (selectedCodeLang.value === 'JavaScript') {
    if (selectedCodeLib.value === 'Fetch') {
      let code = `fetch("${req.url}", {\n`
      code += `  method: "${req.method}",\n`
      code += `  headers: {\n`
      Object.entries(req.headers).forEach(([key, val]) => {
        code += `    "${key}": "${val}",\n`
      })
      code += `  }${req.body ? ',\n  body: JSON.stringify(' + req.body + ')' : ''}\n`
      code += `})\n.then(response => response.json())\n.then(data => console.log(data));`
      return code
    } else if (selectedCodeLib.value === 'Axios') {
      let code = `const axios = require('axios');\n\n`
      code += `let config = {\n`
      code += `  method: '${req.method.toLowerCase()}',\n`
      code += `  maxBodyLength: Infinity,\n`
      code += `  url: '${req.url}',\n`
      code += `  headers: {\n`
      Object.entries(req.headers).forEach(([key, val]) => {
        code += `    '${key}': '${val}',\n`
      })
      code += `  }${req.body ? ',\n  data: ' + req.body : ''}\n`
      code += `};\n\n`
      code += `axios.request(config)\n.then((response) => {\n  console.log(JSON.stringify(response.data));\n})\n.catch((error) => {\n  console.log(error);\n});`
      return code
    }
  }

  // Go
  if (selectedCodeLang.value === 'Go') {
    let code = `package main\n\nimport (\n  "fmt"\n  "net/http"\n  "io/ioutil"\n${req.body ? '  "strings"\n' : ''})\n\n`
    code += `func main() {\n  url := "${req.url}"\n  method := "${req.method}"\n\n`
    if (req.body) {
      code += `  payload := strings.NewReader(\`${req.body}\`)\n`
    }
    code += `  client := &http.Client {}\n`
    code += `  req, _ := http.NewRequest(method, url, ${req.body ? 'payload' : 'nil'})\n\n`
    Object.entries(req.headers).forEach(([key, val]) => {
      code += `  req.Header.Add("${key}", "${val}")\n`
    })
    code += `\n  res, _ := client.Do(req)\n  defer res.Body.Close()\n\n  body, _ := ioutil.ReadAll(res.Body)\n  fmt.Println(string(body))\n}`
    return code
  }

  // Java
  if (selectedCodeLang.value === 'Java') {
    if (selectedCodeLib.value === 'OkHttp') {
      let code = `OkHttpClient client = new OkHttpClient().newBuilder().build();\n`
      if (req.body) {
        code += `MediaType mediaType = MediaType.parse("${req.headers['Content-Type'] || 'application/json'}");\n`
        code += `RequestBody body = RequestBody.create(mediaType, "${req.body.replace(/"/g, '\\"')}");\n`
      }
      code += `Request request = new Request.Builder()\n`
      code += `  .url("${req.url}")\n`
      code += `  .method("${req.method}", ${req.body ? 'body' : 'null'})\n`
      Object.entries(req.headers).forEach(([key, val]) => {
        code += `  .addHeader("${key}", "${val}")\n`
      })
      code += `  .build();\n`
      code += `Response response = client.newCall(request).execute();`
      return code
    }
  }

  // Python (原有逻辑保持并优化)
  if (selectedCodeLang.value === 'Python') {
    if (selectedCodeLib.value === 'http.client') {
      let code = `import http.client\nimport json\n\n`
      code += `conn = http.client.HTTPSConnection("${host}")\n`
      code += `payload = '${req.body || ''}'\n`
      code += `headers = {\n`
      Object.entries(req.headers).forEach(([key, val]) => {
        code += `    '${key}': '${val}',\n`
      })
      code += `}\n`
      code += `conn.request("${req.method}", "${pathWithQuery}", payload, headers)\n`
      code += `res = conn.getresponse()\n`
      code += `data = res.read()\n`
      code += `print(data.decode("utf-8"))`
      return code
    } else if (selectedCodeLib.value === 'Requests') {
      let code = `import requests\nimport json\n\n`
      code += `url = "${req.url}"\n\n`
      code += `payload = ${req.body ? JSON.stringify(JSON.parse(req.body), null, 4) : 'json.dumps({})'}\n`
      code += `headers = {\n`
      Object.entries(req.headers).forEach(([key, val]) => {
        code += `    '${key}': '${val}',\n`
      })
      code += `}\n\n`
      code += `response = requests.request("${req.method}", url, headers=headers, data=payload)\n\n`
      code += `print(response.text)`
      return code
    }
  }
  
  return `# 暂未实现 ${selectedCodeLang.value} - ${selectedCodeLib.value} 的代码生成`
})
const codeLineCount = computed(() => {
  return generatedCode.value.split('\n').length
})

const responseLineCount = computed(() => {
  if (!responseResult.value) return 0
  const str = formatResponse(responseResult.value)
  return str.split('\n').length
})

const statusOptions = computed(() => {
  const code = responseStatus.value || '200'
  return [
    { label: code.startsWith('2') ? `成功 (${code})` : `失败 (${code})`, value: code }
  ]
})

const formatResponse = (data: any) => {
  if (!data) return ''
  // 如果是 proxy 返回的完整对象
  const realData = data.data || data
  if (typeof realData === 'string') return realData
  try {
    return JSON.stringify(realData, null, 2)
  } catch (e) {
    return String(realData)
  }
}

const handleSend = async () => {
  if (!path.value) {
    message.warning('请输入接口路径')
    return
  }
  
  sending.value = true
  responseResult.value = null
  actualRequest.value = null
  responseTime.value = 0
  
  try {
    // 获取环境变量并执行替换
    let variables: Record<string, string> = {}
    if (props.envId) {
      try {
        const envRes: any = await execRequest.get(`/environments/${props.envId}`)
        if (envRes && envRes.variables) {
          envRes.variables.forEach((v: any) => {
            variables[v.name] = v.local_value || v.remote_value || ''
          })
        }
      } catch (e) {
        console.warn('获取环境变量失败，跳过替换')
      }
    }

    const replaceVars = (str: string) => {
      if (!str) return str
      return str.replace(/\{\{(.+?)\}\}/g, (match, name) => {
        return variables[name.trim()] !== undefined ? variables[name.trim()] : match
      })
    }

    // 1. 构建完整 URL (包含 query params)
    let fullUrl = (props.envBaseUrl || '') + replaceVars(path.value)
    const qp = queryParams.value
      .filter(p => p.name && (p.example || p.value))
      .map(p => {
        const name = replaceVars(p.name)
        const val = replaceVars(p.example || p.value)
        return `${encodeURIComponent(name)}=${encodeURIComponent(val)}`
      })
      .join('&')
    
    if (qp) {
      fullUrl += (fullUrl.includes('?') ? '&' : '?') + qp
    }

    // 2. 构建 Headers
    const headers: Record<string, string> = {}
    headerParams.value.forEach(p => {
      if (p.name && (p.example || p.value)) {
        headers[replaceVars(p.name)] = replaceVars(p.example || p.value)
      }
    })

    // 3. 构建 Body
    let bodyText = bodyJsonContent.value
    if (bodyType.value === 'json') {
      bodyText = replaceVars(bodyJsonContent.value)
    }
    
    let body: any = null
    if (bodyType.value === 'json' && bodyText) {
      try {
        body = JSON.parse(bodyText)
      } catch (e) {
        body = bodyText
      }
    }

    // 保存实际请求信息供展示
    actualRequest.value = {
      url: fullUrl,
      method: method.value,
      headers: {
        'User-Agent': 'Apifox/1.0.0 (https://apifox.com)',
        'Content-Type': bodyType.value === 'json' ? 'application/json' : 'text/plain',
        'Accept': '*/*',
        ...headers
      },
      body: bodyText,
      bodyType: bodyType.value
    }

    // 4. 发送代理请求
    const res: any = await execRequest.post('/proxy', {
      url: fullUrl,
      method: method.value,
      headers: headers,
      body: body
    })

    if (res.error) {
      message.error(`请求失败: ${res.error}`)
      responseResult.value = res
    } else {
      responseResult.value = res // 存储完整响应对象
      responseStatus.value = String(res.status_code)
      responseTime.value = res.elapsed
      // 简单估算大小
      const sizeBytes = JSON.stringify(res.data).length
      responseSize.value = sizeBytes > 1024 ? (sizeBytes / 1024).toFixed(2) + 'K' : sizeBytes + 'B'
      message.success('请求发送成功')

      // 执行后置操作
      if (postOperations.value.length > 0) {
        await handlePostOperations(res)
      }
    }
  } catch (err) {
    console.error('发送请求失败:', err)
    message.error('请求发送失败，请检查网络或执行引擎状态')
  } finally {
    sending.value = false
  }
}

// 保存/更新用例
// 保存/更新用例
const handleUpdateCase = async () => {
  if (!props.data?.id) return
  try {
    const isTestCase = props.data.isTestCase
    const url = isTestCase ? `/test-cases/${props.data.id}` : `/interfaces/${props.data.id}`
    
    // 如果名称没有变动，则不传递 name 字段进行更新（对应用户：在没有变动用例名称的前提下点击保存不允许修改名称）
    const originalName = props.data.label || props.data.name
    const payload: any = {
      method: method.value,
      path: path.value,
      query_params: queryParams.value,
      header_params: headerParams.value,
      post_operations: postOperations.value,
      body_definition: {
        type: bodyType.value,
        content: bodyJsonContent.value
      }
    }

    if (editableName.value && editableName.value !== originalName) {
      payload.name = editableName.value
    }
    
    await execRequest.patch(url, payload)
    message.success('更新成功')
    emit('save-success')
  } catch (err) {
    message.error('更新失败')
  }
}

const handleSaveNewCase = async () => {
  if (!caseName.value) {
    message.warning('请输入用例名称')
    return
  }
  
  saving.value = true
  try {
    const payload = {
      interface_id: props.data.id,
      name: caseName.value,
      case_type: caseType.value,
      method: method.value,
      path: path.value,
      query_params: queryParams.value.filter(p => p.name),
      header_params: headerParams.value.filter(p => p.name),
      post_operations: postOperations.value,
      body_definition: {
        type: bodyType.value,
        content: bodyJsonContent.value
      },
      assertions: []
    }
    
    await execRequest.post('/test-cases', payload)
    message.success('保存成功')
    showSaveCaseModal.value = false
    emit('save-success')
  } catch (err) {
    message.error('保存失败')
  } finally {
    saving.value = false
  }
}

const handleDeleteCase = async () => {
  if (!props.data?.id) return
  try {
    await execRequest.delete(`/test-cases/${props.data.id}`)
    message.success('用例删除成功')
    emit('delete-success')
  } catch (err) {
    message.error('删除失败')
  }
}

// 用例弹窗相关
const showSaveCaseModal = ref(false)
const caseName = ref('成功')
const caseType = ref('debug')
const saveResponse = ref(true)
const caseNameOptions = [
  { label: '成功', value: '成功' },
  { label: '失败', value: '失败' },
  { label: '记录不存在', value: '记录不存在' },
  { label: '数据为空', value: '数据为空' },
  { label: '缺少参数', value: '缺少参数' },
  { label: '参数有误', value: '参数有误' },
  { label: '已登录', value: '已登录' },
  { label: '未登录', value: '未登录' }
]

const addOpOptions = [
  { label: '提取变量', key: 'extract' },
  { label: '断言', key: 'assertion' },
  { label: '数据库操作', key: 'db' },
  { label: '自定义脚本', key: 'script' },
  { label: '等待时间', key: 'wait' }
]

const handleAddOp = (key: string) => {
  const newOp = {
    id: Date.now().toString(),
    type: key,
    name: key === 'extract' ? 'new_variable' : 'New Assertion',
    enabled: true,
    // 默认配置
    config: key === 'extract' ? {
      source: 'json',
      expression: '$.data.id',
      target: 'environment'
    } : {
      name: '',
      target: 'response_json',
      target_label: 'Response JSON',
      expression: '$.data.id',
      operator: 'equals',
      value: '200'
    }
  }
  postOperations.value.push(newOp)
  editingOpIndex.value = postOperations.value.length - 1
}

const handlePostOperations = async (response: any) => {
  if (!response) return
  const responseData = response.data || {}
  assertionResults.value = []
  consoleLogs.value = [] // 清空控制台
  
  // 1. 记录开始
  consoleLogs.value.push({
    time: new Date().toLocaleTimeString(),
    type: 'info',
    message: '开始执行后置操作...'
  })
  
  for (const op of postOperations.value) {
    if (!op.enabled) {
      consoleLogs.value.push({
        time: new Date().toLocaleTimeString(),
        type: 'wait',
        message: `跳过未启用的操作: ${op.config?.name || op.type}`
      })
      continue
    }

    try {
      if (op.type === 'extract') {
        const { expression, name, target } = op.config || op
        let value: any = responseData
        
        const path = (expression || '').replace('$.', '').split('.').filter(Boolean)
        for (const p of path) {
          if (value && typeof value === 'object') value = value[p]
          else { value = undefined; break; }
        }

        if (value !== undefined) {
          consoleLogs.value.push({
            time: new Date().toLocaleTimeString(),
            type: 'success',
            message: `[提取变量] ${name} -> ${value} (来源: ${expression})`
          })
          if (props.envId) {
            await saveVariableToEnvironment(name, value)
            consoleLogs.value.push({
              time: new Date().toLocaleTimeString(),
              type: 'info',
              message: `[环境同步] 变量已持久化至当前环境`
            })
          }
          message.success('提取成功')
        } else {
          consoleLogs.value.push({
            time: new Date().toLocaleTimeString(),
            type: 'error',
            message: `[提取失败] 未能通过路径 "${expression}" 找到数据`
          })
        }
      } else if (op.type === 'assertion') {
        const { target, operator, value: expected, expression } = op.config || op
        let actualValue: any = null
        
        if (target === 'status_code') actualValue = response.status_code
        else if (target === 'response_json') {
          actualValue = responseData
          const path = (expression || '').replace('$.', '').split('.').filter(Boolean)
          for (const p of path) {
            if (actualValue && typeof actualValue === 'object') actualValue = actualValue[p]
            else { actualValue = undefined; break; }
          }
        }
        
        const operatorLabel = assertOperators.find(o => o.value === operator)?.label || operator
        let passed = false
        if (operator === 'equals') passed = String(actualValue) === String(expected)
        else if (operator === 'contains') passed = String(actualValue).includes(String(expected))

        const res = {
          name: op.config?.name || `验证 ${target}`,
          status: passed ? 'pass' : 'fail',
          message: passed ? `校验通过` : `期望 "${expected}", 实际为 "${actualValue}"`
        }
        assertionResults.value.push(res)
        
        consoleLogs.value.push({
          time: new Date().toLocaleTimeString(),
          type: passed ? 'success' : 'error',
          message: `[断言] ${res.name}: ${res.message}`
        })
      }
    } catch (err) {
      consoleLogs.value.push({
        time: new Date().toLocaleTimeString(),
        type: 'error',
        message: `操作执行异常: ${err}`
      })
    }
  }
  
  consoleLogs.value.push({
    time: new Date().toLocaleTimeString(),
    type: 'info',
    message: '后置操作执行完毕。'
  })
}

const saveVariableToEnvironment = async (name: string, value: any) => {
  if (!props.envId) return
  try {
    // 1. 获取当前环境详情
    const envRes: any = await execRequest.get(`/environments/${props.envId}`)
    if (envRes) {
      const variables = Array.isArray(envRes.variables) ? [...envRes.variables] : []
      // 2. 查找并更新，如果不存在则新增
      const existingIdx = variables.findIndex(v => v.name === name)
      if (existingIdx > -1) {
        variables[existingIdx].remote_value = String(value)
        variables[existingIdx].local_value = String(value)
      } else {
        variables.push({
          name: name,
          remote_value: String(value),
          local_value: String(value),
          is_synced: true
        })
      }
      // 3. 提交更新
      await execRequest.patch(`/environments/${props.envId}`, { variables })
      console.log(`变量 ${name} 已持久化到环境`)
    }
  } catch (err) {
    console.error('持久化变量失败:', err)
  }
}

const handleSaveCase = async () => {
  if (!props.data?.id) {
    message.error('接口 ID 不存在，无法保存用例')
    return
  }

  try {
    const payload = {
      interface_id: props.data.id,
      name: caseName.value,
      case_type: caseType.value, // 发送用例类型 (debug 或 test)
      query_params: queryParams.value.map(({ key, ...item }: any) => item),
      header_params: headerParams.value.map(({ key, ...item }: any) => item),
      post_operations: postOperations.value,
      body_definition: {
        type: bodyType.value,
        content: bodyType.value === 'json' ? bodyJsonContent.value : ''
      },
      assertions: saveResponse.value ? [
        { type: 'status_code', value: 200 } // 默认保存一个状态码 200 的断言
      ] : []
    }

    await execRequest.post('/test-cases', payload)
    message.success('用例保存成功')
    showSaveCaseModal.value = false
    emit('save-success')
  } catch (err) {
    console.error('保存用例失败:', err)
    message.error('保存用例失败')
  }
}

const bodyTypeOptions = [
  { label: 'none', value: 'none' },
  { label: 'form-data', value: 'form-data' },
  { label: 'x-www-form-urlencoded', value: 'x-www-form-urlencoded' },
  { label: 'JSON', value: 'json' },
  { label: 'XML', value: 'xml' },
  { label: 'Text', value: 'text' },
  { label: 'Binary', value: 'binary' },
  { label: 'GraphQL', value: 'graphql' },
  { label: 'msgpack', value: 'msgpack' },
]

const initData = (data: any) => {
  if (!data) return
  editableName.value = data.label || data.name || ''
  method.value = data.method || 'GET'
  path.value = data.path || ''
  
  queryParams.value = Array.isArray(data.query_params) ? [...data.query_params] : []
  headerParams.value = Array.isArray(data.header_params) ? [...data.header_params] : []
  postOperations.value = Array.isArray(data.post_operations) ? [...data.post_operations] : []
  
  bodyType.value = data.body_definition?.type || 'json'
  bodyJsonContent.value = data.body_definition?.content || ''
}

watch(() => props.data, (newData) => {
  initData(newData)
}, { immediate: true, deep: true })

onMounted(() => {
  initData(props.data)
})
</script>

<style scoped>
.api-debug-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #fff;
}

/* 1. 顶部操作栏 */
.debug-header {
  padding: 12px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #f0f0f0;
  gap: 16px;
}

.method-url-group {
  flex: 1;
  max-width: 1000px;
  margin-right: 24px;
}

.delete-btn {
  color: #ff4d4f !important;
}

.delete-btn:hover {
  background-color: rgba(255, 77, 79, 0.1) !important;
}

.method-btn {
  width: 80px;
  font-weight: bold;
}
.method-btn.post { color: #faad14; }
.method-btn.get { color: #52c41a; }
.method-btn.put { color: #1890ff; }
.method-btn.delete { color: #ff4d4f; }

.url-input-wrapper {
  display: flex;
  align-items: center;
  background: #f5f5f5;
  border-radius: 0 4px 4px 0;
  padding: 0 12px;
  flex: 1;
}

.base-url {
  color: #8792a2;
  font-size: 13px;
  white-space: nowrap;
  margin-right: 8px;
}

.path-input :deep(.n-input__border) {
  border: none !important;
}

.send-btn {
  padding: 0 24px;
}

/* 2. 参数 Tabs 样式 */
.debug-content {
  flex: 1;
  padding: 0 24px;
  overflow-y: auto;
  min-height: 200px;
}

:deep(.param-tabs .n-tabs-nav) {
  padding: 0;
}

:deep(.param-tabs .n-tabs-tab) {
  font-size: 13px;
  padding: 12px 0;
  margin-right: 24px;
}

.pane-content {
  padding: 12px 0;
}

/* Body 类型选择器 */
.body-type-selector {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
  align-items: center;
}

.type-item {
  font-size: 12px;
  color: #5c6676;
  cursor: pointer;
  padding: 2px 0;
}

.type-item.active {
  color: #1a1f36;
  font-weight: 500;
}

/* 针对 JSON 选中的特殊样式，还原图中蓝色标签效果 */
.type-item.active[data-type="json"] {
  background: #1890ff;
  color: #fff;
  padding: 2px 8px;
  border-radius: 12px;
}

.type-item:hover {
  color: #1890ff;
}

/* JSON 编辑器样式 */
.json-editor-container {
  border: 1px solid #eef1f6;
  border-radius: 4px;
}

.json-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background: #fafafa;
  border-bottom: 1px solid #eef1f6;
}

.dynamic-value-btn {
  font-size: 11px;
  height: 24px;
}

.json-toolbar-right {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 12px;
  color: #8792a2;
}

.warning-tag {
  background: #fffbe6;
  border: 1px solid #ffe58f;
  color: #faad14;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.more-icon {
  cursor: pointer;
  font-size: 14px;
}

.editor-area {
  display: flex;
  height: 300px;
}

.line-numbers {
  width: 32px;
  background: #fafafa;
  border-right: 1px solid #eef1f6;
  color: #9aa3b2;
  text-align: center;
  padding-top: 8px;
  font-size: 12px;
  font-family: monospace;
}

.json-textarea {
  flex: 1;
  border: none;
  outline: none;
  resize: none;
  padding: 8px 12px;
  font-family: monospace;
  font-size: 12px;
  line-height: 1.5;
}

/* 3. 底部响应区域 */
.debug-footer {
  border-top: 1px solid #f0f0f0;
  padding: 0 24px 12px;
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 200px;
  overflow: hidden;
}

.footer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 0;
  flex-shrink: 0;
}

.footer-tabs {
  flex: 1;
}

.footer-actions {
  display: flex;
  align-items: center;
}

.status-info-group {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 2px 8px;
  background: #f5f7fa;
  border-radius: 12px;
}

.status-code-tag {
  font-weight: 600;
  color: #faad14;
}
.status-code-tag.success { color: #52c41a; }

.res-meta-item {
  color: #8792a2;
  font-size: 12px;
}

.share-icon {
  color: #8792a2;
  cursor: pointer;
  font-size: 14px;
}

/* 校验控制组样式 */
.validation-control-group {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #5c6676;
}

.v-label {
  white-space: nowrap;
}

.pass-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  background: #f6ffed;
  border: 1px solid #b7eb8f;
  color: #52c41a;
  padding: 0 8px;
  border-radius: 4px;
  font-size: 12px;
  height: 24px;
}

.response-content-wrapper {
  flex: 1;
  display: flex;
  flex-direction: row; /* 横向排列 */
  border: 1px solid #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.response-main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #f0f0f0;
  overflow: hidden;
}

.validation-side-panel {
  background: #fff;
  display: flex;
  flex-direction: column;
  padding: 16px;
  overflow-y: auto;
  position: relative;
  min-width: 200px;
}

/* 拖拽手柄样式 */
.panel-resizer {
  width: 4px;
  background: transparent;
  cursor: col-resize;
  transition: background 0.2s;
  z-index: 10;
}

.panel-resizer:hover, .panel-resizer:active {
  background: #7d33ff;
}

/* 上下拖拽手柄样式 */
.panel-resizer-v {
  height: 4px;
  background: transparent;
  cursor: row-resize;
  transition: background 0.2s;
  z-index: 10;
  margin: 0 24px;
}

.panel-resizer-v:hover, .panel-resizer-v:active {
  background: #7d33ff;
}

.brief-item-wrapper {
  margin-bottom: 12px;
}

.assertion-error-detail {
  margin-left: 40px;
  margin-top: 4px;
  color: #ff4d4f;
  font-size: 12px;
  font-family: monospace;
  background: #fff1f0;
  padding: 4px 8px;
  border-radius: 4px;
  word-break: break-all;
}

.validation-panel-header {
  font-size: 14px;
  font-weight: 600;
  color: #1a1f36;
  margin-bottom: 16px;
}

.validation-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.validation-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.validation-item.success { color: #52c41a; }

.v-icon { font-size: 16px; }
.v-icon.pass { color: #52c41a; }
.v-icon.fail { color: #ff4d4f; }

.assertion-section-title {
  font-size: 13px;
  font-weight: 600;
  color: #1a1f36;
}

.assertion-brief-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.brief-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.brief-index {
  color: #8792a2;
  width: 16px;
}

.brief-name {
  color: #5c6676;
}

/* 1:1 优化后的侧边栏样式 */
.validation-side-panel {
  background: #fff;
  display: flex;
  flex-direction: column;
  border-left: 1px solid #f0f0f0;
  position: relative;
  min-width: 220px;
}

.validation-header-new {
  padding: 16px 20px 8px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.v-header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.v-header-title {
  font-size: 14px;
  color: #1a1f36;
}

.v-status-select-wrap {
  margin-left: -8px; /* 抵消 select 的内边距让文字左对齐 */
}

.compact-status-select :deep(.n-base-selection-label) {
  padding-left: 8px !important;
  color: #5c6676 !important;
  font-size: 13px !important;
}

.validation-body-new {
  padding: 12px 20px;
  flex: 1;
  overflow-y: auto;
}

.v-section-item {
  margin-bottom: 20px;
}

.v-section-label {
  font-size: 14px;
  color: #5c6676;
  margin-bottom: 12px;
}

.v-result-line {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 6px 0;
  font-size: 13px;
  line-height: 1.5;
}

.v-icon-new {
  font-size: 16px;
  margin-top: 2px;
}

.v-icon-new.pass { color: #52c41a; }
.v-icon-new.fail { color: #ff4d4f; }

.v-text {
  color: #1a1f36;
  font-weight: 400;
}

.v-index {
  color: #8792a2;
  min-width: 14px;
}

.v-assertion-list {
  display: flex;
  flex-direction: column;
}

.v-error-detail {
  margin-top: 4px;
  margin-left: 42px; /* 索引 + 图标 + 间距的宽度 */
  color: #ff4d4f;
  font-size: 12px;
  font-family: monospace;
  background: #fff1f0;
  padding: 4px 8px;
  border-radius: 4px;
  word-break: break-all;
}

.v-empty-text {
  color: #ccc;
  font-size: 12px;
  padding: 8px 0;
}

.mt-20 { margin-top: 20px; }

.brief-empty {
  color: #ccc;
  font-size: 12px;
  font-style: italic;
}

.response-toolbar {
  height: 32px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 12px;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.tool-item {
  font-size: 12px;
  color: #8792a2;
  cursor: pointer;
}

.tool-item.active {
  color: #1a1f36;
  font-weight: 500;
}

.toolbar-right {
  display: flex;
  gap: 16px;
  color: #8792a2;
}

.tool-icon {
  cursor: pointer;
  font-size: 14px;
}

.response-body-area {
  flex: 1;
  overflow: hidden;
  display: flex;
}

.response-result {
  display: flex;
  flex: 1;
  overflow: auto;
}

.line-numbers-col {
  width: 32px;
  background: #fafafa;
  border-right: 1px solid #f0f0f0;
  padding-top: 8px;
  text-align: center;
}

.ln {
  font-size: 12px;
  color: #ccc;
  line-height: 1.6;
  font-family: monospace;
}

.json-display {
  margin: 0;
  font-family: monospace;
  font-size: 12px;
  line-height: 1.6;
  color: #1a1f36;
  padding: 8px 12px;
  white-space: pre-wrap;
  word-break: break-all;
}

/* Header Table 样式还原 */
.header-table-wrapper {
  flex: 1;
  padding: 12px 16px;
  overflow-y: auto;
}

.header-simple-table {
  width: 100%;
  border-collapse: collapse;
}

.header-simple-table th {
  text-align: left;
  font-size: 12px;
  color: #8792a2;
  font-weight: normal;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.header-simple-table td {
  padding: 8px 0;
  font-size: 12px;
  line-height: 1.6;
  vertical-align: top;
}

.h-key {
  width: 200px;
  color: #1a1f36;
  font-weight: 500;
}

.h-val {
  color: #5c6676;
  word-break: break-all;
}

/* 实际请求样式还原 */
.actual-request-wrapper {
  flex: 1;
  padding: 16px 24px;
  overflow-y: auto;
  background: #fff;
}

.request-section {
  margin-bottom: 24px;
}

.section-label {
  font-size: 12px;
  color: #8792a2;
  margin-bottom: 12px;
}

.url-line {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  font-family: monospace;
  font-size: 12px;
}

.url-text {
  color: #5c6676;
  word-break: break-all;
  line-height: 1.6;
}

.request-body-pre {
  background: #f8f9fc;
  border-radius: 4px;
  padding: 12px !important;
  border: 1px solid #eef1f6;
}

.body-type-small {
  color: #1890ff;
  margin-left: 8px;
}

/* 请求代码生成样式 */
.code-generation-section {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #f0f0f0;
}

.lang-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 8px;
}

.lang-item {
  font-size: 13px;
  color: #5c6676;
  cursor: pointer;
  padding-bottom: 8px;
  position: relative;
  transition: all 0.2s;
}

.lang-item:hover {
  color: #1a1f36;
}

.lang-item.active {
  color: #7d33ff;
  font-weight: 500;
}

.lang-item.active::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 0;
  right: 0;
  height: 2px;
  background: #7d33ff;
}

.lib-tabs {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.lib-item {
  font-size: 12px;
  color: #8792a2;
  cursor: pointer;
  padding: 2px 8px;
  border-radius: 4px;
  transition: all 0.2s;
}

.lib-item:hover {
  background: #f5f7fa;
  color: #1a1f36;
}

.lib-item.active {
  background: #f0f4ff;
  color: #1890ff;
}

.generated-code-container {
  display: flex;
  background: #fff;
  border: 1px solid #eef1f6;
  border-radius: 4px;
  min-height: 100px;
  font-family: 'Fira Code', monospace;
}

.code-line-numbers {
  width: 32px;
  background: #fafafa;
  border-right: 1px solid #eef1f6;
  padding: 8px 0;
  text-align: center;
}

.code-display {
  flex: 1;
  margin: 0;
  padding: 8px 12px;
  font-size: 12px;
  line-height: 1.6;
  color: #1a1f36;
  overflow-x: auto;
  white-space: pre;
}

.response-body-placeholder {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100px;
}

.res-dots {
  color: #ccc;
  font-size: 20px;
  letter-spacing: 2px;
}

.param-table :deep(th) {
  background: #f8f9fc !important;
  color: #8792a2 !important;
  font-weight: normal !important;
  font-size: 12px;
}

.json-display {
  margin: 0;
  font-family: monospace;
  font-size: 12px;
  line-height: 1.6;
  color: #1a1f36;
  white-space: pre-wrap;
  word-break: break-all;
}

.response-body-placeholder {
  height: 40px;
  display: flex;
  align-items: center;
}

.res-dots {
  color: #ccc;
  font-size: 20px;
  letter-spacing: 2px;
}

.param-table :deep(th) {
  background: #f8f9fc !important;
  color: #8792a2 !important;
  font-weight: normal !important;
  font-size: 12px;
}

/* 保存用例弹窗样式 */
.modal-form {
  padding: 4px 0;
}

.form-item {
  margin-bottom: 24px;
}

.form-label {
  font-size: 14px;
  color: #1a1f36;
  margin-bottom: 12px;
}

.required {
  color: #ff4d4f;
  margin-left: 4px;
}

.case-name-input-group {
  display: flex;
  align-items: center;
  background: #f5f7fa;
  border-radius: 8px;
  padding: 4px 12px;
  border: 1px solid #eef1f6;
}

.prefix, .suffix {
  color: #1a1f36;
  font-size: 14px;
  white-space: nowrap;
}

.case-name-select {
  flex: 1;
}

:deep(.case-name-select .n-base-selection) {
  --n-border: none !important;
  --n-border-hover: none !important;
  --n-border-focus: none !important;
  --n-box-shadow-focus: none !important;
  background: transparent !important;
}

.checkbox-item {
  margin-bottom: 8px;
}

:deep(.n-radio) {
  --n-radio-size: 16px;
}

:deep(.n-checkbox) {
  --n-size: 16px;
}

.modal-footer {
  padding-top: 12px;
}

/* 后置操作样式 1:1 还原 */
.post-ops-pane {
  padding: 16px 0 !important;
}

.post-ops-list {
  margin-bottom: 12px;
}

.post-op-item-wrapper {
  margin-bottom: 8px;
  padding: 0 4px;
}

.post-op-item {
  display: flex;
  align-items: center;
  background: #f8f9fc;
  border: 1px solid #eef1f6;
  border-radius: 6px;
  padding: 8px 12px;
  gap: 12px;
  transition: all 0.2s;
}

.post-op-item:hover {
  border-color: #7d33ff;
  background: #fff;
  box-shadow: 0 2px 8px rgba(125, 51, 255, 0.08);
}

.op-drag-handle {
  color: #ccc;
  cursor: grab;
  font-size: 14px;
}

.post-op-item.is-editing {
  border-bottom-left-radius: 0;
  border-bottom-right-radius: 0;
  border-color: #7d33ff;
  background: #fff;
}

.op-edit-panel {
  border: 1px solid #7d33ff;
  border-top: none;
  border-radius: 0 0 6px 6px;
  padding: 16px;
  background: #fff;
  margin-top: -1px;
}

.edit-row {
  display: flex;
  gap: 16px;
}

.edit-col {
  flex: 1;
}

.flex-2 { flex: 2; }

.edit-label {
  font-size: 12px;
  color: #8792a2;
  margin-bottom: 8px;
}

/* 1:1 断言表单样式 */
.edit-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.edit-form-row {
  display: flex;
  align-items: center;
}

.edit-form-label {
  width: 120px;
  font-size: 13px;
  color: #1a1f36;
  display: flex;
  align-items: center;
  gap: 4px;
}

.edit-form-content {
  flex: 1;
}

.flex-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.flex-row-append {
  display: flex;
  align-items: center;
  color: #8792a2;
  font-size: 12px;
}

.append-text { margin-right: 8px; }
.ml-12 { margin-left: 12px; }

.index-input {
  width: 60px !important;
}

.operator-select {
  width: 180px !important;
}

.label-icon {
  font-size: 14px;
  color: #ccc;
  cursor: help;
}

.wand-icon {
  cursor: pointer;
  color: #7d33ff;
}

.op-summary-text {
  color: #5c6676;
  font-size: 13px;
}

.mt-12 { margin-top: 12px; }

.editing-text {
  color: #7d33ff;
  font-style: italic;
}

.action-icon.delete:hover {
  color: #ff4d4f;
}

.op-main-content {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  cursor: pointer;
}

.op-status-icon {
  color: #52c41a;
  font-size: 16px;
}

.op-type-label {
  color: #1a1f36;
  font-weight: 500;
}

.op-name-tag {
  color: #7d33ff;
  background: #f0f4ff;
  padding: 1px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.op-var-scope {
  color: #8792a2;
}

.op-details {
  color: #5c6676;
  font-family: monospace;
}

.op-right-actions {
  display: flex;
  gap: 12px;
  color: #8792a2;
}

.action-icon {
  cursor: pointer;
  font-size: 14px;
}

.action-icon:hover { color: #1a1f36; }

/* 虚线添加框 */
.add-op-dashed-box {
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  margin: 0 4px 24px;
  transition: all 0.2s;
}

.add-op-dashed-box:hover {
  border-color: #7d33ff;
  background: #fcfaff;
}

.add-op-trigger {
  padding: 10px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  color: #7d33ff;
  cursor: pointer;
  font-size: 13px;
}

/* 快速面板 */
.quick-op-panel {
  padding: 0 4px;
}

.quick-section {
  display: flex;
  align-items: flex-start;
  margin-bottom: 20px;
  gap: 24px;
}

.section-label {
  font-size: 12px;
  color: #8792a2;
  width: 40px;
  padding-top: 8px;
}

.quick-items {
  flex: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.quick-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  color: #5c6676;
}

.quick-item:hover {
  background: #f5f7fa;
  color: #1a1f36;
}

.import-item {
  color: #1890ff;
}

.import-item:hover {
  color: #40a9ff;
}

/* 断言结果样式 1:1 还原 */
.assertion-results-wrapper {
  flex: 1;
  padding: 16px 24px;
  background: #fff;
  overflow-y: auto;
}

.assertion-result-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.res-icon {
  font-size: 18px;
  margin-top: 2px;
}

.res-icon.pass { color: #52c41a; }
.res-icon.fail { color: #ff4d4f; }

.res-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.res-name {
  font-size: 14px;
  color: #1a1f36;
  font-weight: 500;
}

.res-msg {
  font-size: 12px;
  color: #8792a2;
}

.no-assertion {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Console Pane Style */
.console-pane {
  flex: 1;
  background: #1e1e1e;
  color: #d4d4d4;
  font-family: 'Fira Code', monospace;
  font-size: 12px;
  overflow-y: auto;
  padding: 12px;
}

.console-log-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.console-log-line {
  display: flex;
  gap: 12px;
  padding: 2px 8px;
  border-radius: 2px;
}

.console-log-line:hover {
  background: rgba(255, 255, 255, 0.05);
}

.log-time {
  color: #858585;
  min-width: 80px;
}

.console-log-line.info { border-left: 3px solid #007acc; }
.console-log-line.success { border-left: 3px solid #4ec9b0; color: #4ec9b0; }
.console-log-line.error { border-left: 3px solid #f44747; color: #f44747; }
.console-log-line.wait { border-left: 3px solid #858585; color: #858585; }

.no-console {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
}
</style>
