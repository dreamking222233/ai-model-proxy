<template>
  <div class="price-adjustment-page">
    <div class="page-header">
      <div>
        <h2>价格调控</h2>
        <p>按模型系列、模型类型和北京时间规则调整最终计费倍率</p>
      </div>
      <a-button type="primary" @click="handleAdd">
        <a-icon type="plus" /> 新增规则
      </a-button>
    </div>

    <a-alert
      class="timezone-alert"
      type="info"
      show-icon
      message="所有时间均按北京时间 Asia/Shanghai 生效"
      description="文本模型会与系统配置中的全局价格倍率相乘；图片/视频媒体积分只应用本页面的分类调控倍率。"
    />

    <a-card title="当前有效倍率" :bordered="false" class="panel-card">
      <a-spin :spinning="effectiveLoading">
        <div class="effective-grid">
          <div
            v-for="item in effectiveList"
            :key="`${item.model_category || item.model_series}-${item.model_type}`"
            class="effective-card"
          >
            <div class="effective-title">
              <a-tag :color="getSeriesColor(item.model_series)">{{ getSeriesLabel(item.model_series) }}</a-tag>
              <a-tag v-if="item.model_category" color="cyan">{{ getCategoryLabel(item.model_category) }}</a-tag>
              <span>{{ getTypeLabel(item.model_type) }}</span>
            </div>
            <div class="effective-rate">x{{ formatMultiplier(item.multiplier) }}</div>
            <div class="effective-rule">{{ item.rule_name }}</div>
            <div class="effective-time">北京时间 {{ item.beijing_time || '-' }}</div>
          </div>
        </div>
      </a-spin>
    </a-card>

    <a-card :bordered="false" class="panel-card">
      <div class="table-toolbar">
        <div class="toolbar-left">
          <a-select v-model="filters.model_series" allow-clear placeholder="系列" class="filter-select-sm" @change="handleFilterChange">
            <a-select-option v-for="item in seriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select v-model="filters.model_category" allow-clear placeholder="类别" class="filter-select-md" @change="handleFilterChange">
            <a-select-option v-for="item in categoryOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select v-model="filters.model_type" allow-clear placeholder="类型" class="filter-select-sm" @change="handleFilterChange">
            <a-select-option v-for="item in typeOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select v-model="filters.enabled" allow-clear placeholder="状态" class="filter-select-xs" @change="handleFilterChange">
            <a-select-option :value="1">启用</a-select-option>
            <a-select-option :value="0">禁用</a-select-option>
          </a-select>
        </div>
        <a-button :loading="loading" @click="fetchAll" class="toolbar-refresh-btn">
          <a-icon type="reload" /> 刷新
        </a-button>
      </div>

      <a-table
        row-key="id"
        :columns="displayColumns"
        :data-source="rules"
        :loading="loading"
        :pagination="pagination"
        :scroll="{ x: 1420 }"
        @change="handleTableChange"
      >
        <template slot="series" slot-scope="text">
          <a-tag :color="getSeriesColor(text)">{{ getSeriesLabel(text) }}</a-tag>
        </template>
        <template slot="category" slot-scope="text">
          <a-tag v-if="text" color="cyan">{{ getCategoryLabel(text) }}</a-tag>
          <span v-else>-</span>
        </template>
        <template slot="modelType" slot-scope="text">{{ getTypeLabel(text) }}</template>
        <template slot="billingType" slot-scope="text">{{ getBillingLabel(text) }}</template>
        <template slot="multiplier" slot-scope="text">
          <span class="rate-text">x{{ formatMultiplier(text) }}</span>
        </template>
        <template slot="schedule" slot-scope="text, record">
          <span v-if="record.schedule_type === 'daily_time'">
            每日 {{ formatTimeOnly(record.start_time) }} - {{ formatTimeOnly(record.end_time) }}
          </span>
          <span v-else>长期</span>
        </template>
        <template slot="active" slot-scope="text">
          <a-tag :color="text ? 'green' : 'default'">{{ text ? '当前生效' : '未生效' }}</a-tag>
        </template>
        <template slot="enabled" slot-scope="text">
          <a-tag :color="text ? 'green' : 'red'">{{ text ? '启用' : '禁用' }}</a-tag>
        </template>
        <template slot="action" slot-scope="text, record">
          <a @click="handleEdit(record)">编辑</a>
          <a-divider type="vertical" />
          <a-popconfirm title="确定删除该规则吗？" @confirm="handleDelete(record.id)">
            <a class="danger-link">删除</a>
          </a-popconfirm>
        </template>
      </a-table>
    </a-card>

    <a-card title="用户专属倍率" :bordered="false" class="panel-card">
      <div class="table-toolbar">
        <div class="toolbar-left">
          <a-input-search
            v-model="userRuleFilters.keyword"
            allow-clear
            placeholder="搜索用户 ID、用户名或邮箱"
            class="filter-search"
            @search="handleUserRuleFilterChange"
          />
          <a-select v-model="userRuleFilters.model_series" allow-clear placeholder="系列" class="filter-select-sm" @change="handleUserRuleFilterChange">
            <a-select-option v-for="item in seriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select v-model="userRuleFilters.model_category" allow-clear placeholder="类别" class="filter-select-md" @change="handleUserRuleFilterChange">
            <a-select-option v-for="item in categoryOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select v-model="userRuleFilters.model_type" allow-clear placeholder="类型" class="filter-select-sm" @change="handleUserRuleFilterChange">
            <a-select-option v-for="item in typeOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
          </a-select>
          <a-select v-model="userRuleFilters.enabled" allow-clear placeholder="状态" class="filter-select-xs" @change="handleUserRuleFilterChange">
            <a-select-option :value="1">启用</a-select-option>
            <a-select-option :value="0">禁用</a-select-option>
          </a-select>
        </div>
        <a-button :loading="userRuleLoading" @click="fetchUserRules" class="toolbar-refresh-btn">
          <a-icon type="reload" /> 刷新
        </a-button>
      </div>

      <a-table
        row-key="id"
        :columns="userRuleColumns"
        :data-source="userRules"
        :loading="userRuleLoading"
        :pagination="userRulePagination"
        :scroll="{ x: 1510 }"
        @change="handleUserRuleTableChange"
      >
        <template slot="userInfo" slot-scope="text, record">
          <div class="user-rule-user">
            <strong>{{ record.username || `用户 #${record.user_id}` }}</strong>
            <span>{{ record.email || `ID ${record.user_id}` }}</span>
          </div>
        </template>
        <template slot="userSeries" slot-scope="text">
          <a-tag :color="getSeriesColor(text)">{{ getSeriesLabel(text) }}</a-tag>
        </template>
        <template slot="userCategory" slot-scope="text">
          <a-tag v-if="text" color="cyan">{{ getCategoryLabel(text) }}</a-tag>
          <span v-else>-</span>
        </template>
        <template slot="userModelType" slot-scope="text">{{ getTypeLabel(text) }}</template>
        <template slot="userBillingType" slot-scope="text">{{ getBillingLabel(text) }}</template>
        <template slot="userMultiplier" slot-scope="text">
          <span class="rate-text">x{{ formatMultiplier(text) }}</span>
        </template>
        <template slot="userSchedule" slot-scope="text, record">
          <span v-if="record.schedule_type === 'daily_time'">
            每日 {{ formatTimeOnly(record.start_time) }} - {{ formatTimeOnly(record.end_time) }}
          </span>
          <span v-else>长期</span>
        </template>
        <template slot="userActive" slot-scope="text">
          <a-tag :color="text ? 'green' : 'default'">{{ text ? '当前生效' : '未生效' }}</a-tag>
        </template>
        <template slot="userEnabled" slot-scope="text">
          <a-tag :color="text ? 'green' : 'red'">{{ text ? '启用' : '禁用' }}</a-tag>
        </template>
      </a-table>
    </a-card>

    <a-modal
      :title="modalTitle"
      :visible="modalVisible"
      :confirm-loading="modalLoading"
      :width="640"
      @ok="handleModalOk"
      @cancel="modalVisible = false"
    >
      <a-form layout="vertical">
        <a-form-item label="规则名称">
          <a-input v-model="form.name" placeholder="例如：GPT 夜间优惠" />
        </a-form-item>
        <a-row :gutter="16">
          <a-col :xs="24" :sm="12" :md="6">
            <a-form-item label="模型系列">
              <a-select v-model="form.model_series">
                <a-select-option v-for="item in seriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12" :md="6">
            <a-form-item label="模型类别">
              <a-select v-model="form.model_category">
                <a-select-option v-for="item in categoryOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12" :md="6">
            <a-form-item label="模型类型">
              <a-select v-model="form.model_type">
                <a-select-option v-for="item in typeOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12" :md="6">
            <a-form-item label="计费类型">
              <a-select v-model="form.billing_type">
                <a-select-option v-for="item in billingOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        <a-row :gutter="16">
          <a-col :xs="24" :sm="12" :md="8">
            <a-form-item label="倍率">
              <a-input-number v-model="form.multiplier" :min="0.001" :max="100" :step="0.1" :precision="3" style="width:100%" />
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12" :md="8">
            <a-form-item label="生效方式">
              <a-select v-model="form.schedule_type">
                <a-select-option value="always">长期生效</a-select-option>
                <a-select-option value="daily_time">每日时间段</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12" :md="8">
            <a-form-item label="优先级">
              <a-input-number v-model="form.priority" :min="0" :max="9999" style="width:100%" />
            </a-form-item>
          </a-col>
        </a-row>
        <a-row v-if="form.schedule_type === 'daily_time'" :gutter="16">
          <a-col :xs="24" :sm="12">
            <a-form-item label="开始时间（北京时间）">
              <a-input v-model="form.start_time" placeholder="23:00" />
            </a-form-item>
          </a-col>
          <a-col :xs="24" :sm="12">
            <a-form-item label="结束时间（北京时间）">
              <a-input v-model="form.end_time" placeholder="07:00" />
            </a-form-item>
          </a-col>
        </a-row>
        <a-form-item label="启用">
          <a-switch v-model="form.enabled" checked-children="启用" un-checked-children="禁用" />
        </a-form-item>
        <a-form-item label="说明">
          <a-textarea v-model="form.description" :rows="3" placeholder="可选" />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script>
import {
  listPriceAdjustmentRules,
  getPriceAdjustmentOptions,
  getEffectivePriceAdjustments,
  listUserPriceAdjustmentRules,
  createPriceAdjustmentRule,
  updatePriceAdjustmentRule,
  deletePriceAdjustmentRule
} from '@/api/priceAdjustment'
import { getModelSeriesColor, getModelSeriesLabel } from '@/constants/modelSeries'

export default {
  name: 'PriceAdjustmentManage',
  data() {
    return {
      isMobile: typeof window !== 'undefined' ? window.innerWidth <= 768 : false,
      loading: false,
      effectiveLoading: false,
      rules: [],
      effectiveList: [],
      options: {
        model_series: [],
        model_categories: [],
        model_types: [],
        billing_types: []
      },
      filters: {
        model_series: undefined,
        model_category: undefined,
        model_type: undefined,
        enabled: undefined
      },
      userRuleLoading: false,
      userRules: [],
      userRuleFilters: {
        keyword: '',
        model_series: undefined,
        model_category: undefined,
        model_type: undefined,
        enabled: undefined
      },
      userRulePagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: '名称', dataIndex: 'name', key: 'name', width: 180 },
        { title: '系列', dataIndex: 'model_series', key: 'model_series', width: 110, scopedSlots: { customRender: 'series' } },
        { title: '类别', dataIndex: 'model_category', key: 'model_category', width: 150, scopedSlots: { customRender: 'category' } },
        { title: '类型', dataIndex: 'model_type', key: 'model_type', width: 120, scopedSlots: { customRender: 'modelType' } },
        { title: '计费', dataIndex: 'billing_type', key: 'billing_type', width: 130, scopedSlots: { customRender: 'billingType' } },
        { title: '倍率', dataIndex: 'multiplier', key: 'multiplier', width: 100, scopedSlots: { customRender: 'multiplier' } },
        { title: '生效时间', key: 'schedule', width: 220, scopedSlots: { customRender: 'schedule' } },
        { title: '当前', dataIndex: 'is_active_now', key: 'active', width: 100, scopedSlots: { customRender: 'active' } },
        { title: '优先级', dataIndex: 'priority', key: 'priority', width: 90 },
        { title: '状态', dataIndex: 'enabled', key: 'enabled', width: 90, scopedSlots: { customRender: 'enabled' } },
        { title: '操作', key: 'action', width: 130, fixed: 'right', scopedSlots: { customRender: 'action' } }
      ],
      userRuleColumns: [
        { title: '用户', key: 'userInfo', width: 220, scopedSlots: { customRender: 'userInfo' } },
        { title: '名称', dataIndex: 'name', key: 'name', width: 180, ellipsis: true },
        { title: '系列', dataIndex: 'model_series', key: 'model_series', width: 110, scopedSlots: { customRender: 'userSeries' } },
        { title: '类别', dataIndex: 'model_category', key: 'model_category', width: 150, scopedSlots: { customRender: 'userCategory' } },
        { title: '类型', dataIndex: 'model_type', key: 'model_type', width: 120, scopedSlots: { customRender: 'userModelType' } },
        { title: '计费', dataIndex: 'billing_type', key: 'billing_type', width: 130, scopedSlots: { customRender: 'userBillingType' } },
        { title: '倍率', dataIndex: 'multiplier', key: 'multiplier', width: 100, scopedSlots: { customRender: 'userMultiplier' } },
        { title: '生效时间', key: 'schedule', width: 220, scopedSlots: { customRender: 'userSchedule' } },
        { title: '当前', dataIndex: 'is_active_now', key: 'active', width: 100, scopedSlots: { customRender: 'userActive' } },
        { title: '优先级', dataIndex: 'priority', key: 'priority', width: 90 },
        { title: '状态', dataIndex: 'enabled', key: 'enabled', width: 90, scopedSlots: { customRender: 'userEnabled' } }
      ],
      modalVisible: false,
      modalLoading: false,
      isEdit: false,
      editId: null,
      form: this.defaultForm()
    }
  },
  computed: {
    displayColumns() {
      if (!this.isMobile) return this.columns
      return this.columns.map(col => {
        if (!col.fixed) return col
        const next = { ...col }
        delete next.fixed
        return next
      })
    },
    modalTitle() {
      return this.isEdit ? '编辑价格调控规则' : '新增价格调控规则'
    },
    seriesOptions() {
      return this.options.model_series || []
    },
    categoryOptions() {
      return this.options.model_categories || []
    },
    typeOptions() {
      return this.options.model_types || []
    },
    billingOptions() {
      return this.options.billing_types || []
    }
  },
  mounted() {
    this.handleResize()
    window.addEventListener('resize', this.handleResize)
    this.fetchOptions()
    this.fetchAll()
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.handleResize)
  },
  methods: {
    handleResize() {
      this.isMobile = window.innerWidth <= 768
    },
    defaultForm() {
      return {
        name: '',
        model_series: 'all',
        model_category: 'all',
        model_type: 'all',
        billing_type: 'all',
        multiplier: 1,
        schedule_type: 'always',
        start_time: '23:00',
        end_time: '07:00',
        priority: 100,
        enabled: true,
        description: ''
      }
    },
    async fetchOptions() {
      const res = await getPriceAdjustmentOptions()
      this.options = res.data || this.options
    },
    async fetchAll() {
      await Promise.all([this.fetchRules(), this.fetchEffective(), this.fetchUserRules()])
    },
    async fetchRules() {
      this.loading = true
      try {
        const params = {
          page: this.pagination.current,
          page_size: this.pagination.pageSize,
          ...this.filters
        }
        const res = await listPriceAdjustmentRules(params)
        const data = res.data || {}
        this.rules = data.list || []
        this.pagination.total = data.total || 0
      } finally {
        this.loading = false
      }
    },
    async fetchEffective() {
      this.effectiveLoading = true
      try {
        const res = await getEffectivePriceAdjustments()
        this.effectiveList = res.data || []
      } finally {
        this.effectiveLoading = false
      }
    },
    handleFilterChange() {
      this.pagination.current = 1
      this.fetchRules()
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchRules()
    },
    async fetchUserRules() {
      this.userRuleLoading = true
      try {
        const params = {
          page: this.userRulePagination.current,
          page_size: this.userRulePagination.pageSize,
          ...this.userRuleFilters
        }
        const res = await listUserPriceAdjustmentRules(params)
        const data = res.data || {}
        this.userRules = data.list || []
        this.userRulePagination.total = data.total || 0
      } finally {
        this.userRuleLoading = false
      }
    },
    handleUserRuleFilterChange() {
      this.userRulePagination.current = 1
      this.fetchUserRules()
    },
    handleUserRuleTableChange(pagination) {
      this.userRulePagination.current = pagination.current
      this.userRulePagination.pageSize = pagination.pageSize
      this.fetchUserRules()
    },
    handleAdd() {
      this.isEdit = false
      this.editId = null
      this.form = this.defaultForm()
      this.modalVisible = true
    },
    handleEdit(record) {
      this.isEdit = true
      this.editId = record.id
      this.form = {
        name: record.name,
        model_series: record.model_series || 'all',
        model_category: record.model_category || 'all',
        model_type: record.model_type || 'all',
        billing_type: record.billing_type || 'all',
        multiplier: Number(record.multiplier || 1),
        schedule_type: record.schedule_type || 'always',
        start_time: this.formatTimeOnly(record.start_time) || '23:00',
        end_time: this.formatTimeOnly(record.end_time) || '07:00',
        priority: Number(record.priority || 100),
        enabled: Boolean(record.enabled),
        description: record.description || ''
      }
      this.modalVisible = true
    },
    normalizeTime(value) {
      const text = String(value || '').trim()
      if (!text) return ''
      if (/^\d{2}:\d{2}:\d{2}$/.test(text)) return text
      if (/^\d{2}:\d{2}$/.test(text)) return `${text}:00`
      return text
    },
    buildPayload() {
      const payload = {
        ...this.form,
        enabled: this.form.enabled ? 1 : 0,
        multiplier: Number(this.form.multiplier || 1),
        priority: Number(this.form.priority || 100)
      }
      if (payload.schedule_type === 'daily_time') {
        payload.start_time = this.normalizeTime(payload.start_time)
        payload.end_time = this.normalizeTime(payload.end_time)
      } else {
        payload.start_time = null
        payload.end_time = null
      }
      return payload
    },
    async handleModalOk() {
      if (!this.form.name) {
        this.$message.warning('请输入规则名称')
        return
      }
      if (this.form.schedule_type === 'daily_time' && (!this.form.start_time || !this.form.end_time)) {
        this.$message.warning('请填写每日开始和结束时间')
        return
      }
      this.modalLoading = true
      try {
        const payload = this.buildPayload()
        if (this.isEdit) {
          await updatePriceAdjustmentRule(this.editId, payload)
          this.$message.success('规则已保存')
        } else {
          await createPriceAdjustmentRule(payload)
          this.$message.success('规则已创建')
        }
        this.modalVisible = false
        this.fetchAll()
      } finally {
        this.modalLoading = false
      }
    },
    async handleDelete(id) {
      await deletePriceAdjustmentRule(id)
      this.$message.success('规则已删除')
      this.fetchAll()
    },
    getSeriesLabel(value) {
      const item = this.seriesOptions.find(opt => opt.value === value)
      return item ? item.label : getModelSeriesLabel(value)
    },
    getSeriesColor(value) {
      return getModelSeriesColor(value)
    },
    getCategoryLabel(value) {
      const item = this.categoryOptions.find(option => option.value === value)
      return item ? item.label : (value || '-')
    },
    getTypeLabel(value) {
      const item = this.typeOptions.find(opt => opt.value === value)
      return item ? item.label : (value || '-')
    },
    getBillingLabel(value) {
      const item = this.billingOptions.find(opt => opt.value === value)
      return item ? item.label : (value || '-')
    },
    formatMultiplier(value) {
      const num = Number(value || 1)
      return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/0+$/, '').replace(/\.$/, '')
    },
    formatTimeOnly(value) {
      return value ? String(value).slice(0, 5) : ''
    }
  }
}
</script>

<style lang="less" scoped>
.price-adjustment-page {
  padding: 0;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;

  h2 {
    margin: 0;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ios-label-primary, #1c1c1e);
    line-height: 1.25;
  }

  p {
    margin: 4px 0 0;
    font-size: 13px;
    color: var(--ios-label-tertiary, #6e6e73);
  }
}

.timezone-alert,
.panel-card {
  margin-bottom: 16px;
}

.effective-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(~"min(100%, 220px)", 1fr));
  gap: 12px;
}

.effective-card {
  min-width: 0;
  padding: 14px 16px;
  border-radius: 14px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.effective-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  color: var(--ios-label-secondary, #48484a);
  font-size: 13px;
}

.effective-rate {
  margin-top: 10px;
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ios-label-primary, #1c1c1e);
  font-variant-numeric: tabular-nums;
  line-height: 1.2;
}

.effective-rule,
.effective-time {
  margin-top: 4px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
  word-break: break-word;
}

.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px 12px;
  margin-bottom: 16px;
}

.toolbar-left {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  flex: 1 1 auto;
  min-width: 0;
}

.filter-search {
  width: 260px;
  max-width: 100%;
}

.filter-select-md {
  width: 170px;
}

.filter-select-sm {
  width: 150px;
}

.filter-select-xs {
  width: 120px;
}

.rate-text {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--ios-green, #248a3d);
}

.danger-link {
  color: var(--ios-red, #d70015);
}

.user-rule-user {
  display: flex;
  flex-direction: column;
  gap: 2px;

  strong {
    color: var(--ios-label-primary, #1c1c1e);
  }

  span {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
    font-variant-numeric: tabular-nums;
    word-break: break-all;
  }
}

@media (max-width: 768px) {
  .page-header {
    h2 {
      font-size: 20px;
    }
  }

  .effective-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  .effective-card {
    padding: 12px;
  }

  .effective-rate {
    font-size: 22px;
  }

  .table-toolbar {
    align-items: stretch;
  }

  .toolbar-left {
    width: 100%;
    gap: 8px;
  }

  .filter-search,
  .filter-select-md,
  .filter-select-sm,
  .filter-select-xs,
  .toolbar-refresh-btn {
    width: 100%;
  }
}

@media (max-width: 420px) {
  .effective-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
