<template>
  <div class="page">
    <div class="toolbar">
      <a-input-search v-model="keyword" class="toolbar-search" placeholder="搜索代理编码/名称/域名" @search="fetchList" />
      <a-button type="primary" class="toolbar-btn" @click="openCreate">新增代理</a-button>
    </div>
    <a-table :columns="columns" :data-source="list" :pagination="pagination" row-key="id" :loading="loading" :scroll="{ x: 1450 }" @change="handleTableChange">
      <template slot="status" slot-scope="text">
        <a-tag :color="text === 'active' ? 'green' : 'red'">{{ text === 'active' ? '启用' : '停用' }}</a-tag>
      </template>
      <template slot="onlineRecharge" slot-scope="text">
        <a-tag :color="text ? 'green' : 'default'">{{ text ? '开启' : '关闭' }}</a-tag>
      </template>
      <template slot="customPricing" slot-scope="text, record">
        <div class="pricing-status">
          <a-tag :color="text ? 'blue' : 'default'">{{ text ? '已授权' : '未授权' }}</a-tag>
          <small v-if="text">1 : {{ formatRate(record.custom_recharge_rate) }}</small>
        </div>
      </template>
      <template slot="balance" slot-scope="text">
        <span class="num-value">$ {{ Number(text || 0).toFixed(4) }}</span>
      </template>
      <template slot="imageCreditBalance" slot-scope="text">
        <span class="num-value">{{ Number(text || 0).toFixed(3) }}</span>
      </template>
      <template slot="apiBaseUrl" slot-scope="text">
        <a-tooltip :title="text || '-'">
          <span class="api-base-value">{{ text || '-' }}</span>
        </a-tooltip>
      </template>
      <template slot="action" slot-scope="text, record">
        <a @click="openEdit(record)">编辑</a>
        <a-divider type="vertical" />
        <a @click="openAsset(record)">资产</a>
      </template>
    </a-table>

    <a-modal :visible="modalVisible" :title="editing ? '编辑代理' : '新增代理'" @ok="submit" @cancel="modalVisible = false" :confirm-loading="submitting">
      <a-form-model :model="form" layout="vertical">
        <a-form-model-item label="代理编码"><a-input v-model="form.agent_code" /></a-form-model-item>
        <a-form-model-item label="代理名称"><a-input v-model="form.agent_name" /></a-form-model-item>
        <a-form-model-item label="前台域名">
          <a-input v-model="form.frontend_domain" placeholder="例如 test.xiaoleai.team 或 test.test.com" />
          <div class="field-tip">支持二级域名或自定义域名，填写纯域名即可，不要带 http/https、端口和路径。</div>
        </a-form-model-item>
        <template v-if="!editing">
          <a-divider orientation="left">代理登录账号</a-divider>
          <a-form-model-item label="登录账号"><a-input v-model="form.owner_username" /></a-form-model-item>
          <a-form-model-item label="登录邮箱（可选）"><a-input v-model="form.owner_email" /></a-form-model-item>
          <a-form-model-item label="登录密码"><a-input-password v-model="form.owner_password" /></a-form-model-item>
        </template>
        <a-form-model-item label="独立 API 地址">
          <a-input
            v-model="form.quickstart_api_base_url"
            placeholder="例如 https://api.agent.example.com"
          />
          <div class="field-tip">
            填写完整 HTTP/HTTPS 地址，留空则跟随平台共享 API。新域名还需配置 DNS、HTTPS 证书和 nginx 反向代理。
          </div>
        </a-form-model-item>
        <a-form-model-item label="站点标题"><a-input v-model="form.site_title" /></a-form-model-item>
        <a-form-model-item label="允许注册">
          <a-switch v-model="allowRegisterBool" />
        </a-form-model-item>
        <a-form-model-item label="在线充值">
          <a-switch v-model="onlineRechargeBool" />
        </a-form-model-item>
        <a-form-model-item label="自定义充值比例">
          <a-switch v-model="customPricingBool" />
          <div class="field-tip">授权后，代理可设置本站用户的余额与图片积分统一充值比例。</div>
        </a-form-model-item>
      </a-form-model>
    </a-modal>

  </div>
</template>

<script>
import {
  listAgents,
  createAgent,
  updateAgent
} from '@/api/agent'

function normalizeDomainInput(value) {
  const text = String(value || '').trim().toLowerCase()
  if (!text) {
    return ''
  }
  if (/\s/.test(text)) {
    throw new Error('域名不能包含空格')
  }
  let candidate = text
  if (candidate.includes('://')) {
    try {
      candidate = new URL(candidate).host
    } catch (error) {
      throw new Error('域名格式不正确')
    }
  }
  if (candidate.includes('/')) {
    throw new Error('域名不能包含路径')
  }
  const normalized = candidate.split(':')[0]
  if (!normalized) {
    throw new Error('域名不能为空')
  }
  if (normalized !== 'localhost' && normalized !== '127.0.0.1' && !normalized.includes('.')) {
    throw new Error('域名格式不正确')
  }
  return normalized
}

function normalizeApiBaseUrl(value) {
  const text = String(value || '').trim()
  if (!text) {
    return ''
  }
  if (/\s/.test(text)) {
    throw new Error('API 地址不能包含空格')
  }
  let parsed
  try {
    parsed = new URL(text)
  } catch (error) {
    throw new Error('API 地址必须是完整的 HTTP 或 HTTPS 地址')
  }
  if (!['http:', 'https:'].includes(parsed.protocol)) {
    throw new Error('API 地址仅支持 HTTP 或 HTTPS')
  }
  if (parsed.username || parsed.password || parsed.search || parsed.hash || !parsed.hostname) {
    throw new Error('API 地址格式不正确')
  }
  if (parsed.pathname && parsed.pathname !== '/') {
    throw new Error('API 地址不能包含路径')
  }
  return parsed.origin
}

export default {
  name: 'AgentManage',
  data() {
    return {
      loading: false,
      submitting: false,
      modalVisible: false,
      editing: null,
      keyword: '',
      list: [],
      pagination: { current: 1, pageSize: 10, total: 0 },
      form: {
        agent_code: '',
        agent_name: '',
        frontend_domain: '',
        owner_username: '',
        owner_email: '',
        owner_password: '',
        quickstart_api_base_url: '',
        site_title: '',
        allow_self_register: 1,
        online_recharge_enabled: 1,
        custom_recharge_rate_enabled: 0
      },
      columns: [
        { title: '代理编码', dataIndex: 'agent_code', key: 'agent_code' },
        { title: '代理名称', dataIndex: 'agent_name', key: 'agent_name' },
        { title: '前台域名', dataIndex: 'frontend_domain', key: 'frontend_domain' },
        { title: 'API 接入地址', dataIndex: 'quickstart_api_base_url', key: 'quickstart_api_base_url', width: 280, scopedSlots: { customRender: 'apiBaseUrl' } },
        { title: '状态', dataIndex: 'status', key: 'status', scopedSlots: { customRender: 'status' } },
        { title: '在线充值', dataIndex: 'online_recharge_enabled', key: 'online_recharge_enabled', scopedSlots: { customRender: 'onlineRecharge' } },
        { title: '自定义定价', dataIndex: 'custom_recharge_rate_enabled', key: 'custom_recharge_rate_enabled', width: 130, scopedSlots: { customRender: 'customPricing' } },
        { title: '余额池', dataIndex: 'balance', key: 'balance', scopedSlots: { customRender: 'balance' } },
        { title: '图片积分池', dataIndex: 'image_credit_balance', key: 'image_credit_balance', scopedSlots: { customRender: 'imageCreditBalance' } },
        { title: '操作', key: 'action', scopedSlots: { customRender: 'action' } }
      ]
    }
  },
  computed: {
    allowRegisterBool: {
      get() {
        return this.form.allow_self_register === 1
      },
      set(val) {
        this.form.allow_self_register = val ? 1 : 0
      }
    },
    onlineRechargeBool: {
      get() {
        return this.form.online_recharge_enabled === 1
      },
      set(val) {
        this.form.online_recharge_enabled = val ? 1 : 0
      }
    },
    customPricingBool: {
      get() {
        return this.form.custom_recharge_rate_enabled === 1
      },
      set(val) {
        this.form.custom_recharge_rate_enabled = val ? 1 : 0
      }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    async fetchList() {
      this.loading = true
      try {
        const res = await listAgents({
          page: this.pagination.current,
          page_size: this.pagination.pageSize,
          keyword: this.keyword || undefined
        })
        const data = res.data || {}
        this.list = data.list || []
        this.pagination.total = data.total || 0
      } finally {
        this.loading = false
      }
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchList()
    },
    openCreate() {
      this.editing = null
      this.form = {
        agent_code: '',
        agent_name: '',
        frontend_domain: '',
        owner_username: '',
        owner_email: '',
        owner_password: '',
        quickstart_api_base_url: '',
        site_title: '',
        allow_self_register: 1,
        online_recharge_enabled: 1,
        custom_recharge_rate_enabled: 0
      }
      this.modalVisible = true
    },
    openEdit(record) {
      this.editing = record
      this.form = {
        agent_code: record.agent_code,
        agent_name: record.agent_name,
        frontend_domain: record.frontend_domain || '',
        quickstart_api_base_url: record.configured_quickstart_api_base_url || '',
        site_title: record.site_title,
        allow_self_register: record.allow_self_register ? 1 : 0,
        online_recharge_enabled: record.online_recharge_enabled ? 1 : 0,
        custom_recharge_rate_enabled: record.custom_recharge_rate_enabled ? 1 : 0
      }
      this.modalVisible = true
    },
    async submit() {
      this.submitting = true
      try {
        const payload = { ...this.form }
        try {
          payload.frontend_domain = normalizeDomainInput(payload.frontend_domain)
          payload.quickstart_api_base_url = normalizeApiBaseUrl(payload.quickstart_api_base_url)
        } catch (error) {
          this.$message.error(error.message || '代理域名或 API 地址格式不正确')
          return
        }
        if (this.editing) {
          delete payload.owner_username
          delete payload.owner_email
          delete payload.owner_password
        } else {
          payload.owner_username = (payload.owner_username || '').trim()
          payload.owner_email = (payload.owner_email || '').trim()
          payload.owner_password = payload.owner_password || ''
          if (!payload.owner_username || !payload.owner_password) {
            this.$message.error('请填写代理登录账号和密码')
            return
          }
          if (!payload.owner_email) {
            delete payload.owner_email
          }
        }
        if (this.editing) {
          await updateAgent(this.editing.id, payload)
        } else {
          await createAgent(payload)
        }
        this.$message.success('保存成功')
        this.modalVisible = false
        this.fetchList()
      } finally {
        this.submitting = false
      }
    },
    formatRate(value) {
      const number = Number(value || 0)
      return Number.isFinite(number) ? number.toFixed(6).replace(/\.?0+$/, '') : '-'
    },
    openAsset(record) {
      this.$router.push({ path: '/admin/agent-assets', query: { agent_id: record.id } })
    }
  }
}
</script>

<style lang="less" scoped>
.page {
  padding: 18px 20px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: var(--ios-radius-card, 18px);
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px 12px;
  margin-bottom: 16px;
}

.toolbar-search {
  width: 320px;
  max-width: 100%;
}

.field-tip {
  margin-top: 6px;
  color: var(--ios-label-quaternary, #8e8e93);
  font-size: 12px;
  line-height: 1.5;
}

.pricing-status {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
}

.pricing-status small {
  color: var(--ios-label-tertiary, #6e6e73);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.num-value {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.api-base-value {
  display: inline-block;
  max-width: 248px;
  overflow: hidden;
  color: var(--ios-label-secondary, #48484a);
  font-family: var(--ios-font-mono);
  font-size: 12.5px;
  text-overflow: ellipsis;
  vertical-align: middle;
  white-space: nowrap;
}

.page /deep/ .ant-table-tbody > tr > td {
  font-variant-numeric: tabular-nums;
}

@media (max-width: 768px) {
  .page {
    padding: 14px;
    border-radius: 16px;
  }

  .toolbar {
    margin-bottom: 12px;
  }

  .toolbar-search {
    width: 100%;
    flex: 1 1 100%;
  }

  .toolbar-btn {
    width: 100%;
  }

  .api-base-value {
    max-width: 200px;
  }
}
</style>
