<template>
  <div class="channel-manage-page">
    <!-- Top toolbar -->
    <div class="table-toolbar">
      <div class="toolbar-left">
        <a-input-search
          v-model="searchKeyword"
          placeholder="按名称搜索渠道..."
          class="search-input"
          @search="handleSearch"
          @focus="searchFocused = true"
          @blur="searchFocused = false"
          allowClear
        />
        <!-- Quick filter buttons -->
        <div class="quick-filters">
          <a-button
            :type="filterStatus === 'all' ? 'primary' : 'default'"
            size="small"
            class="filter-btn"
            @click="handleQuickFilter('all')"
          >
            全部
          </a-button>
          <a-button
            :type="filterStatus === 'enabled' ? 'primary' : 'default'"
            size="small"
            class="filter-btn"
            @click="handleQuickFilter('enabled')"
          >
            已启用
          </a-button>
          <a-button
            :type="filterStatus === 'disabled' ? 'primary' : 'default'"
            size="small"
            class="filter-btn"
            @click="handleQuickFilter('disabled')"
          >
            已禁用
          </a-button>
          <a-button
            :type="filterStatus === 'healthy' ? 'primary' : 'default'"
            size="small"
            class="filter-btn"
            @click="handleQuickFilter('healthy')"
          >
            健康
          </a-button>
        </div>
      </div>
      <div class="toolbar-right">
        <a-button
          v-if="selectedRowKeys.length > 0"
          type="danger"
          class="batch-btn"
          @click="handleBatchDelete"
        >
          <a-icon type="delete" />
          批量删除 ({{ selectedRowKeys.length }})
        </a-button>
        <a-button type="primary" class="add-btn ripple-btn" @click="handleAdd">
          <a-icon type="plus" />
          添加渠道
        </a-button>
      </div>
    </div>

    <!-- Channel Table with skeleton loading -->
    <div v-if="loading && channelList.length === 0" class="skeleton-wrapper">
      <a-skeleton active :paragraph="{ rows: 8 }" />
    </div>

    <a-table
      v-else-if="!isMobile && (filteredChannelList.length > 0 || loading)"
      :columns="columns"
      :data-source="filteredChannelList"
      :loading="loading && channelList.length > 0"
      :pagination="pagination"
      :row-selection="{ selectedRowKeys: selectedRowKeys, onChange: onSelectChange }"
      row-key="id"
      class="channel-table"
      :scroll="{ x: 1880 }"
      @change="handleTableChange"
    >
      <template slot="protocol_type" slot-scope="text">
        <a-tag :color="getProtocolColor(text)" class="protocol-tag">
          {{ getProtocolLabel(text) }}
        </a-tag>
      </template>

      <template slot="provider_variant" slot-scope="text, record">
        <a-tag :color="getProviderVariantColor(record.protocol_type, text)" class="protocol-tag">
          {{ getProviderVariantLabel(record.protocol_type, text) }}
        </a-tag>
      </template>

      <template slot="supported_image_sizes" slot-scope="text, record">
        <div class="size-capabilities">
          <template v-if="record.protocol_type === 'google'">
            <a-tag color="cyan" class="protocol-tag">跟随模型</a-tag>
          </template>
          <template v-else-if="(record.supported_image_sizes || []).length">
            <a-tag
              v-for="size in record.supported_image_sizes"
              :key="`${record.id}-size-${size}`"
              color="blue"
              class="protocol-tag"
            >
              {{ size }}
            </a-tag>
          </template>
          <span v-else class="muted-text">-</span>
        </div>
      </template>

      <template slot="supports_image_edit" slot-scope="text">
        <a-tag :color="text ? 'green' : 'default'" class="protocol-tag">
          {{ text ? '支持编辑图' : '不支持编辑图' }}
        </a-tag>
      </template>

      <template slot="enabled" slot-scope="text, record">
        <div class="channel-status-switch">
          <a-switch
            :checked="Boolean(text)"
            :loading="Boolean(switchLoadingMap[record.id])"
            checked-children="启用"
            un-checked-children="禁用"
            @change="checked => handleToggleEnabled(record, checked)"
          />
        </div>
      </template>

      <template slot="health_check_enabled" slot-scope="text">
        <a-tag :color="text ? 'blue' : 'default'" class="protocol-tag">
          {{ text ? '监控开启' : '不监控' }}
        </a-tag>
      </template>

      <template slot="passthrough_enabled" slot-scope="text">
        <a-tag :color="text ? 'green' : 'default'" class="protocol-tag">
          {{ text ? '原生透传' : '系统处理' }}
        </a-tag>
      </template>

      <template slot="health" slot-scope="text, record">
        <a-badge
          :status="record.is_healthy ? 'success' : 'error'"
          :text="record.is_healthy ? '健康' : '异常'"
          :class="{ 'pulse-badge': record.is_healthy }"
        />
      </template>

      <template slot="healthScore" slot-scope="text">
        <span :class="getScoreClass(text)">{{ text != null ? text : '-' }}</span>
      </template>

      <template slot="action" slot-scope="text, record">
        <a @click="handleEdit(record)" class="action-link">编辑</a>
        <a-divider type="vertical" />
        <a-popconfirm
          title="确定要删除此渠道吗？"
          ok-text="确定"
          cancel-text="取消"
          @confirm="handleDelete(record.id)"
        >
          <a class="action-link danger">删除</a>
        </a-popconfirm>
      </template>
    </a-table>

    <div v-else-if="filteredChannelList.length > 0 || loading" class="mobile-channel-list">
      <div
        v-for="record in filteredChannelList"
        :key="record.id"
        class="mobile-channel-card"
      >
        <div class="mobile-card-header">
          <a-checkbox
            :checked="selectedRowKeys.includes(record.id)"
            @change="event => toggleMobileSelection(record.id, event.target.checked)"
          />
          <div class="mobile-channel-title">
            <div class="mobile-channel-name">{{ record.name || '-' }}</div>
            <div class="mobile-channel-id">ID {{ record.id }}</div>
          </div>
          <div class="mobile-card-actions">
            <a @click="handleEdit(record)">编辑</a>
            <a-popconfirm
              title="确定要删除此渠道吗？"
              ok-text="确定"
              cancel-text="取消"
              @confirm="handleDelete(record.id)"
            >
              <a class="action-link danger">删除</a>
            </a-popconfirm>
          </div>
        </div>

        <div class="mobile-base-url">{{ record.base_url || '-' }}</div>

        <div class="mobile-tag-row">
          <a-tag :color="getProtocolColor(record.protocol_type)" class="protocol-tag">
            {{ getProtocolLabel(record.protocol_type) }}
          </a-tag>
          <a-tag :color="getProviderVariantColor(record.protocol_type, record.provider_variant)" class="protocol-tag">
            {{ getProviderVariantLabel(record.protocol_type, record.provider_variant) }}
          </a-tag>
          <a-tag :color="record.health_check_enabled ? 'blue' : 'default'" class="protocol-tag">
            {{ record.health_check_enabled ? '监控开启' : '不监控' }}
          </a-tag>
          <a-tag :color="record.passthrough_enabled ? 'green' : 'default'" class="protocol-tag">
            {{ record.passthrough_enabled ? '原生透传' : '系统处理' }}
          </a-tag>
        </div>

        <div class="mobile-card-grid">
          <div class="mobile-field">
            <span class="mobile-field-label">优先级</span>
            <span>{{ record.priority }}</span>
          </div>
          <div class="mobile-field">
            <span class="mobile-field-label">健康</span>
            <a-badge
              :status="record.is_healthy ? 'success' : 'error'"
              :text="record.is_healthy ? '健康' : '异常'"
            />
          </div>
          <div class="mobile-field">
            <span class="mobile-field-label">分数</span>
            <span :class="getScoreClass(record.health_score)">{{ record.health_score != null ? record.health_score : '-' }}</span>
          </div>
          <div class="mobile-field mobile-switch-field">
            <span class="mobile-field-label">状态</span>
            <a-switch
              :checked="Boolean(record.enabled)"
              :loading="Boolean(switchLoadingMap[record.id])"
              checked-children="启用"
              un-checked-children="禁用"
              @change="checked => handleToggleEnabled(record, checked)"
            />
          </div>
        </div>
      </div>

      <a-pagination
        v-if="pagination.total > pagination.pageSize"
        class="mobile-pagination"
        simple
        :current="pagination.current"
        :page-size="pagination.pageSize"
        :total="pagination.total"
        @change="handleMobilePageChange"
      />
    </div>

    <!-- Empty state -->
    <div v-else class="empty-state">
      <div class="empty-illustration">
        <a-icon type="inbox" class="empty-icon" />
      </div>
      <p class="empty-text">暂无渠道数据</p>
      <a-button type="primary" @click="handleAdd">
        <a-icon type="plus" />
        添加第一个渠道
      </a-button>
    </div>

    <!-- Create/Edit Modal -->
    <a-modal
      :title="modalTitle"
      :visible="modalVisible"
      :confirm-loading="modalLoading"
      :body-style="modalBodyStyle"
      @ok="handleModalOk"
      @cancel="handleModalCancel"
      :width="modalWidth"
      class="channel-modal"
    >
      <a-form layout="vertical" ref="channelForm">
        <a-form-item
          label="名称"
          :validate-status="formErrors.name ? 'error' : ''"
          :help="formErrors.name"
        >
          <a-input
            v-model="form.name"
            placeholder="请输入渠道名称"
            @blur="validateField('name')"
            class="form-input"
          />
        </a-form-item>
        <a-form-item
          label="基础 URL"
          :validate-status="formErrors.base_url ? 'error' : ''"
          :help="formErrors.base_url"
        >
          <a-input
            v-model="form.base_url"
            placeholder="https://api.example.com"
            @blur="validateField('base_url')"
            class="form-input"
          />
        </a-form-item>
        <a-form-item
          label="API 密钥"
          :validate-status="formErrors.api_key ? 'error' : ''"
          :help="formErrors.api_key"
        >
          <a-input-password
            v-model="form.api_key"
            placeholder="请输入 API 密钥"
            @blur="validateField('api_key')"
            class="form-input"
          />
        </a-form-item>
        <a-form-item label="协议类型">
          <a-select
            v-model="form.protocol_type"
            placeholder="选择协议"
            @change="handleProtocolTypeChange"
            class="form-select"
          >
            <a-select-option value="openai">OpenAI</a-select-option>
            <a-select-option value="anthropic">Anthropic</a-select-option>
            <a-select-option value="google">Google</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item v-if="form.protocol_type === 'openai'" label="OpenAI 渠道类型">
          <a-select
            v-model="form.provider_variant"
            placeholder="选择 OpenAI 渠道类型"
            @change="handleProviderVariantChange"
            class="form-select"
          >
            <a-select-option value="default">Default</a-select-option>
            <a-select-option value="openai-image-compatible">OpenAI Image Compatible</a-select-option>
            <a-select-option value="openai-image-native-size">OpenAI Image Native Size</a-select-option>
            <a-select-option value="openai-image-modelinvoke">XiaoLe 类型图片上游</a-select-option>
            <a-select-option value="geek2api-image">Geek2API Image</a-select-option>
            <a-select-option value="cpa-grok-video">CPA Grok 视频</a-select-option>
            <a-select-option value="grok-video-119337">119337 Grok 视频</a-select-option>
            <a-select-option value="zz1cc-video">zz1cc 视频</a-select-option>
            <a-select-option value="grok-imagine">Grok Imagine 图片/视频</a-select-option>
          </a-select>
          <div class="form-hint">
            Image Compatible 适合只支持默认 1K 的图片网关；Image Native Size 会向上游透传 `size/quality`；Geek2API Image 使用 Geek2API 实测尺寸表；XiaoLe 类型图片上游会把图片请求转到当前系统的图片接口；CPA Grok 视频用于 CPA 的 Grok 视频生成接口；119337 Grok 视频用于 /v1/video/generations 任务接口；zz1cc 视频用于 video-ds 视频任务接口；Grok Imagine 图片/视频用于官方对齐的 /v1/images/* 与 /v1/videos/generations（不要填成 119337 的 /v1/video/generations）。
          </div>
        </a-form-item>
        <a-form-item v-if="form.protocol_type === 'google'" label="Google 渠道类型">
          <a-select
            v-model="form.provider_variant"
            placeholder="选择 Google 渠道类型"
            @change="handleProviderVariantChange"
            class="form-select"
          >
            <a-select-option value="google-official">Google Official Image</a-select-option>
            <a-select-option value="google-vertex-image">Google Vertex Image</a-select-option>
          </a-select>
          <div class="form-hint">
            Official 走当前 Google 官方图片接口；Vertex 走 Vertex SDK 图片链路，对用户接口保持无感。
          </div>
        </a-form-item>
        <a-form-item label="上游认证 Header 类型">
          <a-select
            v-model="form.auth_header_type"
            placeholder="选择认证方式"
            @change="handleAuthHeaderTypeChange"
            class="form-select"
          >
            <a-select-option value="authorization">Authorization: Bearer(OpenAI / Bearer Token)</a-select-option>
            <a-select-option value="x-api-key">x-api-key(Anthropic 官方 / 常见兼容网关)</a-select-option>
            <a-select-option value="anthropic-api-key">anthropic-api-key(少数 Anthropic 兼容网关)</a-select-option>
            <a-select-option value="x-goog-api-key">x-goog-api-key(Google Gemini 官方)</a-select-option>
          </a-select>
          <div class="form-hint">
            这是"中转访问上游"时使用的认证头。推荐: OpenAI 选 Authorization，Anthropic 选 x-api-key，Google 选 x-goog-api-key。
          </div>
        </a-form-item>
        <a-form-item label="优先级">
          <a-input-number
            v-model="form.priority"
            :min="0"
            :max="100"
            style="width: 100%;"
            class="form-input-number"
          />
        </a-form-item>
        <a-form-item label="启用">
          <a-switch
            :checked="form.enabled"
            @change="val => form.enabled = val"
            class="form-switch"
          />
        </a-form-item>
        <a-form-item label="参与健康监控">
          <a-switch
            :checked="form.health_check_enabled"
            @change="val => form.health_check_enabled = val"
            class="form-switch"
          />
          <div class="form-hint">
            关闭后，该渠道不会参与定时健康检查和“全部检查”，但仍可用于实际请求转发。
          </div>
        </a-form-item>
        <a-form-item label="文本模型原生透传">
          <a-switch
            :checked="form.passthrough_enabled"
            @change="val => form.passthrough_enabled = val"
            class="form-switch"
          />
          <div class="form-hint">
            开启后，本渠道的文本请求保持用户模型名、提示词、工具、思考参数和原生协议，不再经过系统提示词、参数兼容或协议转换；鉴权、额度检查和计费仍正常执行。
          </div>
        </a-form-item>
        <a-form-item label="描述">
          <a-textarea
            v-model="form.description"
            placeholder="渠道描述"
            :rows="3"
            class="form-textarea"
          />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- Success animation overlay -->
    <transition name="success-fade">
      <div v-if="showSuccessAnimation" class="success-overlay">
        <div class="success-checkmark">
          <a-icon type="check-circle" theme="filled" />
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { listChannels, createChannel, updateChannel, deleteChannel } from '@/api/channel'

export default {
  name: 'ChannelManage',
  data() {
    return {
      loading: false,
      channelList: [],
      searchKeyword: '',
      searchFocused: false,
      filterStatus: 'all',
      selectedRowKeys: [],
      switchLoadingMap: {},
      showSuccessAnimation: false,
      isMobile: false,
      pagination: {
        current: 1,
        pageSize: 10,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: 'ID', dataIndex: 'id', key: 'id', width: 68 },
        { title: '名称', dataIndex: 'name', key: 'name', width: 210 },
        { title: '基础 URL', dataIndex: 'base_url', key: 'base_url', width: 240, ellipsis: true },
        {
          title: '协议',
          dataIndex: 'protocol_type',
          key: 'protocol_type',
          width: 110,
          scopedSlots: { customRender: 'protocol_type' }
        },
        {
          title: '渠道类型',
          dataIndex: 'provider_variant',
          key: 'provider_variant',
          width: 150,
          scopedSlots: { customRender: 'provider_variant' }
        },
        {
          title: '分辨率能力',
          dataIndex: 'supported_image_sizes',
          key: 'supported_image_sizes',
          width: 200,
          scopedSlots: { customRender: 'supported_image_sizes' }
        },
        {
          title: '编辑图',
          dataIndex: 'supports_image_edit',
          key: 'supports_image_edit',
          width: 120,
          scopedSlots: { customRender: 'supports_image_edit' }
        },
        { title: '优先级', dataIndex: 'priority', key: 'priority', width: 80 },
        {
          title: '状态',
          dataIndex: 'enabled',
          key: 'enabled',
          width: 96,
          scopedSlots: { customRender: 'enabled' }
        },
        {
          title: '健康监控',
          dataIndex: 'health_check_enabled',
          key: 'health_check_enabled',
          width: 108,
          scopedSlots: { customRender: 'health_check_enabled' }
        },
        {
          title: '文本处理',
          dataIndex: 'passthrough_enabled',
          key: 'passthrough_enabled',
          width: 108,
          scopedSlots: { customRender: 'passthrough_enabled' }
        },
        {
          title: '健康状态',
          dataIndex: 'is_healthy',
          key: 'health',
          width: 108,
          scopedSlots: { customRender: 'health' }
        },
        {
          title: '健康分数',
          dataIndex: 'health_score',
          key: 'healthScore',
          width: 92,
          scopedSlots: { customRender: 'healthScore' }
        },
        {
          title: '操作',
          key: 'action',
          width: 130,
          scopedSlots: { customRender: 'action' }
        }
      ],
      // Modal
      modalVisible: false,
      modalLoading: false,
      isEdit: false,
      editId: null,
      authHeaderTouched: false,
      form: {
        name: '',
        base_url: '',
        api_key: '',
        protocol_type: 'openai',
        provider_variant: 'default',
        auth_header_type: 'authorization',
        priority: 1,
        enabled: true,
        passthrough_enabled: false,
        health_check_enabled: true,
        description: ''
      },
      formErrors: {
        name: '',
        base_url: '',
        api_key: ''
      }
    }
  },
  computed: {
    modalTitle() {
      return this.isEdit ? '编辑渠道' : '添加渠道'
    },
    modalWidth() {
      return this.isMobile ? 'calc(100vw - 24px)' : 600
    },
    modalBodyStyle() {
      return {
        maxHeight: this.isMobile ? 'calc(100vh - 160px)' : '70vh',
        overflowY: 'auto',
        WebkitOverflowScrolling: 'touch'
      }
    },
    filteredChannelList() {
      if (this.filterStatus === 'all') {
        return this.channelList
      }
      if (this.filterStatus === 'enabled') {
        return this.channelList.filter(item => item.enabled)
      }
      if (this.filterStatus === 'disabled') {
        return this.channelList.filter(item => !item.enabled)
      }
      if (this.filterStatus === 'healthy') {
        return this.channelList.filter(item => item.is_healthy)
      }
      return this.channelList
    }
  },
  mounted() {
    this.updateViewport()
    window.addEventListener('resize', this.updateViewport)
    this.fetchList()
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.updateViewport)
  },
  methods: {
    updateViewport() {
      this.isMobile = window.innerWidth <= 768
    },
    getProtocolLabel(protocol) {
      const map = {
        openai: 'OpenAI',
        anthropic: 'Anthropic',
        google: 'Google'
      }
      return map[protocol] || protocol || '-'
    },
    getProtocolColor(protocol) {
      const map = {
        openai: 'blue',
        anthropic: 'purple',
        google: 'gold'
      }
      return map[protocol] || 'default'
    },
    getProviderVariantLabel(protocol, providerVariant) {
      const normalized = (providerVariant || '').toLowerCase()
      if (protocol === 'openai') {
        const openaiVariantMap = {
          'openai-image-compatible': 'OpenAI Image Compatible',
          'openai-image-native-size': 'OpenAI Image Native Size',
          'openai-image-modelinvoke': 'XiaoLe 类型图片上游',
          'geek2api-image': 'Geek2API Image',
          'cpa-grok-video': 'CPA Grok 视频',
          'grok-video-119337': '119337 Grok 视频',
          'zz1cc-video': 'zz1cc 视频',
          'grok-imagine': 'Grok Imagine 图片/视频'
        }
        return openaiVariantMap[normalized] || 'Default'
      }
      if (protocol !== 'google') {
        return 'Default'
      }
      const map = {
        'google-official': 'Google Official Image',
        'google-vertex-image': 'Google Vertex Image'
      }
      return map[normalized] || 'Google Official Image'
    },
    getProviderVariantColor(protocol, providerVariant) {
      if (protocol === 'openai') {
        const normalized = (providerVariant || '').toLowerCase()
        if (normalized === 'openai-image-compatible') {
          return 'geekblue'
        }
        if (normalized === 'openai-image-native-size') {
          return 'green'
        }
        if (normalized === 'openai-image-modelinvoke') {
          return 'cyan'
        }
        if (normalized === 'geek2api-image') {
          return 'lime'
        }
        if (normalized === 'cpa-grok-video') {
          return 'volcano'
        }
        if (normalized === 'grok-video-119337') {
          return 'orange'
        }
        if (normalized === 'zz1cc-video') {
          return 'magenta'
        }
        if (normalized === 'grok-imagine') {
          return 'purple'
        }
        return 'default'
      }
      if (protocol !== 'google') {
        return 'default'
      }
      const normalized = (providerVariant || '').toLowerCase()
      if (normalized === 'google-vertex-image') {
        return 'cyan'
      }
      return 'gold'
    },
    getScoreClass(score) {
      if (score == null) return ''
      if (score >= 80) return 'score-high'
      if (score >= 50) return 'score-medium'
      return 'score-low'
    },
    handleQuickFilter(status) {
      this.filterStatus = status
    },
    onSelectChange(selectedRowKeys) {
      this.selectedRowKeys = selectedRowKeys
    },
    toggleMobileSelection(id, checked) {
      if (checked) {
        this.selectedRowKeys = Array.from(new Set([...this.selectedRowKeys, id]))
      } else {
        this.selectedRowKeys = this.selectedRowKeys.filter(key => key !== id)
      }
    },
    handleBatchDelete() {
      this.$confirm({
        title: '批量删除确认',
        content: `确定要删除选中的 ${this.selectedRowKeys.length} 个渠道吗？`,
        okText: '确定',
        okType: 'danger',
        cancelText: '取消',
        onOk: async () => {
          try {
            await Promise.all(this.selectedRowKeys.map(id => deleteChannel(id)))
            this.$message.success('批量删除成功')
            this.selectedRowKeys = []
            this.fetchList()
          } catch (err) {
            console.error('Failed to batch delete channels:', err)
            this.$message.error('批量删除失败')
          }
        }
      })
    },
    validateField(field) {
      this.formErrors[field] = ''
      if (field === 'name' && !this.form.name) {
        this.formErrors.name = '请输入渠道名称'
      }
      if (field === 'base_url') {
        if (!this.form.base_url) {
          this.formErrors.base_url = '请输入基础 URL'
        } else if (!/^https?:\/\/.+/.test(this.form.base_url)) {
          this.formErrors.base_url = '请输入有效的 URL 格式'
        }
      }
      if (field === 'api_key' && !this.isEdit && !this.form.api_key) {
        this.formErrors.api_key = '请输入 API 密钥'
      }
    },
    handleProtocolTypeChange(value) {
      if (value === 'google') {
        if (!['google-official', 'google-vertex-image'].includes(this.form.provider_variant)) {
          this.form.provider_variant = 'google-official'
        }
        this.form.health_check_enabled = false
      } else if (value === 'openai') {
        if (!['default', 'openai-image-compatible', 'openai-image-native-size', 'openai-image-modelinvoke', 'geek2api-image', 'cpa-grok-video', 'grok-video-119337', 'zz1cc-video', 'grok-imagine'].includes(this.form.provider_variant)) {
          this.form.provider_variant = 'default'
        }
        this.form.health_check_enabled = !['openai-image-compatible', 'openai-image-native-size', 'openai-image-modelinvoke', 'geek2api-image', 'cpa-grok-video', 'grok-video-119337', 'zz1cc-video', 'grok-imagine'].includes(this.form.provider_variant)
      } else {
        this.form.provider_variant = 'default'
        this.form.health_check_enabled = true
      }
      if (this.authHeaderTouched) {
        return
      }
      const recommendedMap = {
        openai: 'authorization',
        anthropic: 'x-api-key',
        google: 'x-goog-api-key'
      }
      const recommended = recommendedMap[value] || 'authorization'
      if (this.form.auth_header_type !== recommended) {
        this.form.auth_header_type = recommended
      }
    },
    handleAuthHeaderTypeChange() {
      this.authHeaderTouched = true
    },
    handleProviderVariantChange(value) {
      if (this.form.protocol_type === 'google') {
        this.form.health_check_enabled = false
        return
      }
      if (this.form.protocol_type === 'openai') {
        this.form.health_check_enabled = !['openai-image-compatible', 'openai-image-native-size', 'openai-image-modelinvoke', 'geek2api-image', 'cpa-grok-video', 'grok-video-119337', 'zz1cc-video', 'grok-imagine'].includes(value)
      }
    },
    async fetchList() {
      this.loading = true
      try {
        const params = {
          page: this.pagination.current,
          page_size: this.pagination.pageSize
        }
        if (this.searchKeyword) {
          params.keyword = this.searchKeyword
        }
        const res = await listChannels(params)
        const data = res.data || {}
        this.channelList = data.list || []
        this.pagination.total = data.total || 0
      } catch (err) {
        console.error('Failed to fetch channels:', err)
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.pagination.current = 1
      this.fetchList()
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchList()
    },
    handleMobilePageChange(page, pageSize) {
      this.pagination.current = page
      this.pagination.pageSize = pageSize
      this.fetchList()
    },
    handleAdd() {
      this.isEdit = false
      this.editId = null
      this.resetForm()
      this.modalVisible = true
    },
    handleEdit(record) {
      this.isEdit = true
      this.editId = record.id
      this.form = {
        name: record.name,
        base_url: record.base_url,
        api_key: '',
        protocol_type: record.protocol_type,
        provider_variant: record.provider_variant || (record.protocol_type === 'google' ? 'google-official' : 'default'),
        auth_header_type: record.auth_header_type || ({ anthropic: 'x-api-key', google: 'x-goog-api-key' }[record.protocol_type] || 'authorization'),
        priority: record.priority,
        enabled: record.enabled,
        passthrough_enabled: Boolean(record.passthrough_enabled),
        health_check_enabled: Boolean(record.health_check_enabled),
        description: record.description || ''
      }
      this.authHeaderTouched = true
      this.modalVisible = true
    },
    async handleDelete(id) {
      try {
        await deleteChannel(id)
        this.showSuccessAnimation = true
        setTimeout(() => {
          this.showSuccessAnimation = false
        }, 1000)
        this.$message.success('渠道删除成功')
        this.fetchList()
      } catch (err) {
        console.error('Failed to delete channel:', err)
      }
    },
    async handleToggleEnabled(record, enabled) {
      const channelId = record.id
      this.$set(this.switchLoadingMap, channelId, true)
      try {
        await updateChannel(channelId, { enabled })
        record.enabled = enabled
        this.$message.success(enabled ? '渠道已启用' : '渠道已禁用')
      } catch (err) {
        console.error('Failed to toggle channel status:', err)
        this.$message.error('渠道状态更新失败')
      } finally {
        this.$set(this.switchLoadingMap, channelId, false)
      }
    },
    async handleModalOk() {
      // Validate all fields
      this.validateField('name')
      this.validateField('base_url')
      if (!this.isEdit) {
        this.validateField('api_key')
      }

      // Check if there are any errors
      if (Object.values(this.formErrors).some(error => error)) {
        return
      }

      this.modalLoading = true
      try {
        const data = { ...this.form }
        if (this.isEdit && !data.api_key) {
          delete data.api_key
        }

        if (this.isEdit) {
          await updateChannel(this.editId, data)
          this.showSuccessAnimation = true
          setTimeout(() => {
            this.showSuccessAnimation = false
          }, 1000)
          this.$message.success('渠道更新成功')
        } else {
          await createChannel(data)
          this.showSuccessAnimation = true
          setTimeout(() => {
            this.showSuccessAnimation = false
          }, 1000)
          this.$message.success('渠道创建成功')
        }
        this.modalVisible = false
        this.fetchList()
      } catch (err) {
        console.error('Failed to save channel:', err)
      } finally {
        this.modalLoading = false
      }
    },
    handleModalCancel() {
      this.modalVisible = false
      this.formErrors = {
        name: '',
        base_url: '',
        api_key: ''
      }
    },
    resetForm() {
      this.authHeaderTouched = false
      this.form = {
        name: '',
        base_url: '',
        api_key: '',
        protocol_type: 'openai',
        provider_variant: 'default',
        auth_header_type: 'authorization',
        priority: 1,
        enabled: true,
        passthrough_enabled: false,
        health_check_enabled: true,
        description: ''
      }
      this.formErrors = {
        name: '',
        base_url: '',
        api_key: ''
      }
    }
  }
}
</script>

<style lang="less" scoped>
.channel-manage-page {
  padding: 0;

  // Toolbar: iOS optical porcelain glass
  .table-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px 12px;
    margin-bottom: 16px;
    padding: 14px 16px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .toolbar-left {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px 12px;
      flex: 1 1 auto;
      min-width: 0;
    }

    .toolbar-right {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      flex-shrink: 0;
    }

    .search-input {
      width: 280px;
      max-width: 100%;
    }

    // Quick filter segmented control
    .quick-filters {
      display: inline-flex;
      flex-wrap: wrap;
      gap: 4px;
      padding: 3px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-radius: 10px;

      .filter-btn {
        border-radius: 8px;
        border: none;
        background: transparent;
        box-shadow: none;
        color: var(--ios-label-secondary, #48484a);
        font-weight: 500;
        padding: 0 12px;
        transition: background-color 0.16s ease, color 0.16s ease, box-shadow 0.16s ease;

        &:hover,
        &:focus {
          color: var(--ios-blue, #007aff);
          background: rgba(255, 255, 255, 0.55);
        }

        &.ant-btn-primary {
          background: #ffffff;
          color: var(--ios-blue, #007aff);
          box-shadow: var(--ios-shadow-thumb);
          font-weight: 600;
        }
      }
    }

    .add-btn,
    .batch-btn {
      font-weight: 600;
    }
  }

  // Skeleton loading
  .skeleton-wrapper {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    padding: 20px;
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  }

  // Channel Table: optical porcelain glass
  .channel-table {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    overflow: hidden;

    /deep/ .ant-table {
      background: transparent;

      .ant-table-thead > tr > th {
        background: rgba(242, 245, 250, 0.72);
        font-weight: 600;
        color: var(--ios-label-tertiary, #6e6e73);
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }

      .ant-table-tbody > tr > td {
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        transition: background-color 0.14s ease;
      }

      .ant-table-tbody > tr:hover > td {
        background-color: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
      }
    }

    /deep/ .ant-pagination {
      margin: 14px 16px;
    }

    .protocol-tag {
      border-radius: 999px;
      font-weight: 500;
      padding: 0 9px;
    }

    .pulse-badge {
      /deep/ .ant-badge-status-dot {
        width: 8px;
        height: 8px;
      }
    }

    // Health score colors
    .score-high {
      color: var(--ios-green, #248a3d);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    .score-medium {
      color: var(--ios-orange, #c96a00);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    .score-low {
      color: var(--ios-red, #d70015);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    .size-capabilities {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      align-items: center;

      /deep/ .ant-tag {
        margin-right: 0;
        font-size: 11.5px;
        padding: 0 7px;
        line-height: 20px;
      }
    }

    .channel-status-switch {
      display: flex;
      align-items: center;
      min-height: 28px;
    }

    .muted-text {
      color: var(--ios-label-quaternary, #8e8e93);
    }

    // Action links
    .action-link {
      color: var(--ios-blue, #007aff);
      font-weight: 500;
      transition: opacity 0.14s ease;

      &:hover {
        opacity: 0.78;
      }

      &.danger {
        color: var(--ios-red, #d70015);

        &:hover {
          opacity: 0.78;
        }
      }
    }
  }

  .mobile-channel-list {
    display: none;
  }

  // Empty state
  .empty-state {
    text-align: center;
    padding: 64px 20px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .empty-illustration {
      margin-bottom: 16px;
    }

    .empty-icon {
      font-size: 56px;
      color: var(--ios-label-quaternary, #8e8e93);
    }

    .empty-text {
      font-size: 15px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin-bottom: 18px;
    }
  }

  // Success feedback overlay
  .success-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(15, 23, 42, 0.18);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;

    .success-checkmark {
      font-size: 72px;
      color: var(--ios-green-dot, #34c759);
      animation: scaleIn 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
  }

  @keyframes scaleIn {
    0% {
      transform: scale(0.4);
      opacity: 0;
    }
    70% {
      transform: scale(1.06);
      opacity: 1;
    }
    100% {
      transform: scale(1);
      opacity: 1;
    }
  }

  .success-fade-enter-active,
  .success-fade-leave-active {
    transition: opacity 0.2s ease;
  }

  .success-fade-enter,
  .success-fade-leave-to {
    opacity: 0;
  }

  @media (max-width: 768px) {
    .table-toolbar {
      flex-direction: column;
      align-items: stretch;
      gap: 10px;
      margin-bottom: 14px;
      padding: 14px;
      border-radius: 16px;

      .toolbar-left,
      .toolbar-right {
        width: 100%;
      }

      .toolbar-left {
        flex-direction: column;
        align-items: stretch;
        gap: 10px;
      }

      .toolbar-right {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;

        .add-btn,
        .batch-btn {
          flex: 1 1 140px;
        }
      }

      .search-input {
        width: 100%;
      }

      .quick-filters {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        width: 100%;
        gap: 4px;

        .filter-btn {
          min-width: 0;
          padding: 0 4px;
          font-size: 12.5px;
        }
      }
    }

    .mobile-channel-list {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .mobile-channel-card {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      border-radius: 16px;
      padding: 14px;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    }

    .mobile-card-header {
      display: flex;
      align-items: flex-start;
      gap: 10px;
    }

    .mobile-channel-title {
      flex: 1;
      min-width: 0;
    }

    .mobile-channel-name {
      color: var(--ios-label-primary, #1c1c1e);
      font-size: 15px;
      font-weight: 600;
      line-height: 1.35;
      overflow-wrap: anywhere;
    }

    .mobile-channel-id {
      color: var(--ios-label-quaternary, #8e8e93);
      font-size: 12px;
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      margin-top: 2px;
    }

    .mobile-card-actions {
      display: flex;
      flex-shrink: 0;
      gap: 12px;
      font-size: 13px;
      font-weight: 500;

      a {
        color: var(--ios-blue, #007aff);
      }

      .danger {
        color: var(--ios-red, #d70015);
      }
    }

    .mobile-base-url {
      margin-top: 10px;
      padding: 8px 10px;
      color: var(--ios-label-secondary, #48484a);
      font-size: 12px;
      font-family: var(--ios-font-mono);
      line-height: 1.45;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-radius: 10px;
      overflow-wrap: anywhere;
    }

    .mobile-tag-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 10px;

      .protocol-tag {
        margin-right: 0;
        max-width: 100%;
        white-space: normal;
      }
    }

    .mobile-card-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      margin-top: 12px;
      padding-top: 12px;
      border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .mobile-field {
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 0;
      color: var(--ios-label-primary, #1c1c1e);
      font-size: 13px;
      font-variant-numeric: tabular-nums;
    }

    .mobile-field-label {
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12px;
    }

    .mobile-switch-field {
      align-items: flex-start;
    }

    .score-high {
      color: var(--ios-green, #248a3d);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    .score-medium {
      color: var(--ios-orange, #c96a00);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    .score-low {
      color: var(--ios-red, #d70015);
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    .mobile-pagination {
      display: flex;
      justify-content: center;
      margin-top: 4px;
      padding: 8px 0 2px;
    }

    .empty-state {
      padding: 48px 16px;
      border-radius: 16px;
    }
  }
}

/* 弹窗内部表单样式（置顶于 scoped 根级以兼容 AntD Modal 挂载至 body 的节点） */
.form-hint {
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12px;
  margin-top: 6px;
  line-height: 1.5;
}

.form-input-number {
  width: 100%;
}
</style>
