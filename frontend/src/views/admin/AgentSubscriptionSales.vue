<template>
  <div class="subscription-sale-page">
    <div class="page-header ios-page-header">
      <div>
        <h2>代理套餐销售</h2>
        <p>查看代理用户在线购买套餐产生的待返现记录，并进行线下返现后的核销。</p>
      </div>
      <div class="header-actions">
        <a-button :disabled="!selectedRowKeys.length" :loading="settling" @click="handleBatchSettle">批量核销</a-button>
        <a-button icon="reload" :loading="loading || summaryLoading" @click="refreshAll">刷新</a-button>
      </div>
    </div>

    <div class="metrics-section">
      <a-row :gutter="[16, 16]" class="metrics">
        <a-col :xs="12" :md="6">
          <div class="metric-card">
            <span class="metric-label">销售笔数</span>
            <strong>{{ formatNumber(summary.total_count) }}</strong>
            <small>待核销 {{ formatNumber(summary.pending_count) }} · 已核销 {{ formatNumber(summary.settled_count) }}</small>
          </div>
        </a-col>
        <a-col :xs="12" :md="6">
          <div class="metric-card blue">
            <span class="metric-label">销售总额</span>
            <strong>￥{{ formatMoney(summary.total_sale_price_cny) }}</strong>
            <small>拿货成本 ￥{{ formatMoney(summary.total_agent_cost_price_cny) }}</small>
          </div>
        </a-col>
        <a-col :xs="12" :md="6">
          <div class="metric-card orange">
            <span class="metric-label">待核销返现</span>
            <strong>￥{{ formatMoney(summary.pending_rebate_cny) }}</strong>
            <small>{{ formatNumber(summary.pending_count) }} 笔</small>
          </div>
        </a-col>
        <a-col :xs="12" :md="6">
          <div class="metric-card green">
            <span class="metric-label">已核销返现</span>
            <strong>￥{{ formatMoney(summary.settled_rebate_cny) }}</strong>
            <small>{{ formatNumber(summary.settled_count) }} 笔</small>
          </div>
        </a-col>
      </a-row>
      <p class="metric-hint">{{ summaryHint }}</p>
    </div>

    <a-card :bordered="false" class="table-card">
      <div class="toolbar">
        <a-select
          v-model="filters.agent_id"
          allowClear
          showSearch
          optionFilterProp="children"
          placeholder="选择代理"
          class="filter-agent"
          @change="handleSearch"
        >
          <a-select-option v-for="item in agents" :key="item.id" :value="item.id">
            {{ item.agent_name }} ({{ item.agent_code }})
          </a-select-option>
        </a-select>
        <a-input-search
          v-model="filters.keyword"
          placeholder="搜索订单号、用户、代理、套餐"
          allowClear
          class="filter-keyword"
          @search="handleSearch"
        />
        <a-range-picker :value="dateRange" format="YYYY-MM-DD" class="filter-range" @change="handleDateChange" />
        <a-select v-model="filters.rebate_status" allowClear placeholder="核销状态" class="filter-select" @change="handleSearch">
          <a-select-option value="pending">待核销</a-select-option>
          <a-select-option value="settled">已核销</a-select-option>
        </a-select>
        <a-select v-model="filters.payment_channel" allowClear placeholder="支付平台" class="filter-select" @change="handleSearch">
          <a-select-option value="alipay">支付宝</a-select-option>
          <a-select-option value="wechat">微信</a-select-option>
        </a-select>
        <a-button class="filter-reset" @click="resetFilters">重置筛选</a-button>
      </div>

      <a-table
        :columns="columns"
        :data-source="list"
        :loading="loading"
        :pagination="pagination"
        :row-selection="rowSelection"
        row-key="id"
        :scroll="{ x: 1700 }"
        @change="handleTableChange"
      >
        <template slot="user" slot-scope="text, record">
          <div class="stack-text">
            <strong>{{ record.username || '-' }}</strong>
            <small>ID: {{ record.user_id || '-' }}</small>
          </div>
        </template>
        <template slot="agent" slot-scope="text, record">
          <div class="stack-text">
            <strong>{{ record.agent_name || '-' }}</strong>
            <small>ID: {{ record.agent_id || '-' }}</small>
          </div>
        </template>
        <template slot="plan" slot-scope="text, record">
          <div class="stack-text">
            <strong>{{ record.plan_name_snapshot || '-' }}</strong>
            <small>{{ record.duration_days_snapshot || 0 }} 天</small>
          </div>
        </template>
        <template slot="money" slot-scope="text, record">
          <div class="stack-text">
            <strong>售价 ￥{{ formatMoney(record.sale_price_cny) }}</strong>
            <small>拿货 ￥{{ formatMoney(record.agent_cost_price_cny) }}</small>
          </div>
        </template>
        <template slot="rebate" slot-scope="text">
          <strong class="rebate-text">￥{{ formatMoney(text) }}</strong>
        </template>
        <template slot="status" slot-scope="text">
          <a-tag :color="text === 'settled' ? 'green' : 'orange'">{{ text === 'settled' ? '已核销' : '待核销' }}</a-tag>
        </template>
        <template slot="channel" slot-scope="text, record">
          <a-tag :color="record.payment_channel === 'alipay' ? 'blue' : 'green'">{{ record.payment_channel_text || text || '-' }}</a-tag>
        </template>
        <template slot="time" slot-scope="text">
          {{ formatTime(text) }}
        </template>
        <template slot="action" slot-scope="text, record">
          <a-button v-if="record.rebate_status === 'pending'" type="link" size="small" @click="handleSettle(record)">
            核销
          </a-button>
          <span v-else>-</span>
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script>
import {
  batchSettleAdminSubscriptionSales,
  getAdminSubscriptionSaleSummary,
  listAdminSubscriptionSales,
  settleAdminSubscriptionSale
} from '@/api/subscription'
import { listAgents } from '@/api/agent'
import { formatBeijingTime } from '@/utils'

export default {
  name: 'AgentSubscriptionSales',
  data() {
    return {
      summaryLoading: false,
      loading: false,
      settling: false,
      summary: {},
      list: [],
      agents: [],
      dateRange: [],
      selectedRowKeys: [],
      filters: {
        agent_id: undefined,
        keyword: '',
        start_date: undefined,
        end_date: undefined,
        rebate_status: undefined,
        payment_channel: undefined
      },
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: '订单号', dataIndex: 'order_no', key: 'order_no', width: 210 },
        { title: '代理', key: 'agent', width: 170, scopedSlots: { customRender: 'agent' } },
        { title: '用户', key: 'user', width: 150, scopedSlots: { customRender: 'user' } },
        { title: '套餐', key: 'plan', width: 180, scopedSlots: { customRender: 'plan' } },
        { title: '销售金额', key: 'money', width: 150, scopedSlots: { customRender: 'money' } },
        { title: '应返现', dataIndex: 'agent_rebate_cny', key: 'agent_rebate_cny', width: 120, scopedSlots: { customRender: 'rebate' } },
        { title: '支付平台', key: 'payment_channel', width: 110, scopedSlots: { customRender: 'channel' } },
        { title: '核销状态', dataIndex: 'rebate_status', key: 'rebate_status', width: 110, scopedSlots: { customRender: 'status' } },
        { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 170, scopedSlots: { customRender: 'time' } },
        { title: '核销时间', dataIndex: 'settled_at', key: 'settled_at', width: 170, scopedSlots: { customRender: 'time' } },
        { title: '操作', key: 'action', width: 90, scopedSlots: { customRender: 'action' } }
      ]
    }
  },
  computed: {
    selectedAgent() {
      return this.agents.find(item => Number(item.id) === Number(this.filters.agent_id)) || null
    },
    summaryHint() {
      const agentText = this.selectedAgent
        ? `${this.selectedAgent.agent_name}（${this.selectedAgent.agent_code}）`
        : '全部代理'
      const start = this.filters.start_date
      const end = this.filters.end_date
      const dateText = start && end
        ? (start === end ? start : `${start} 至 ${end}`)
        : '全部时间'
      const channelText = this.filters.payment_channel === 'alipay'
        ? '支付宝'
        : (this.filters.payment_channel === 'wechat' ? '微信' : '全部支付平台')
      return `当前统计：${agentText} · ${dateText} · ${channelText}。核销状态只影响表格，不影响顶部返现拆分。`
    },
    rowSelection() {
      return {
        selectedRowKeys: this.selectedRowKeys,
        getCheckboxProps: record => ({ props: { disabled: record.rebate_status !== 'pending' } }),
        onChange: keys => {
          this.selectedRowKeys = keys
        }
      }
    }
  },
  mounted() {
    this.fetchAgents()
    this.refreshAll()
  },
  methods: {
    formatTime(value) {
      return value ? formatBeijingTime(value, 'YYYY-MM-DD HH:mm:ss') : '-'
    },
    formatNumber(value) {
      return Number(value || 0).toLocaleString('zh-CN')
    },
    formatMoney(value) {
      return Number(value || 0).toFixed(2)
    },
    refreshAll() {
      this.fetchSummary()
      this.fetchList()
    },
    async fetchAgents() {
      try {
        const res = await listAgents({ page: 1, page_size: 100 })
        this.agents = (res.data && res.data.list) || []
      } catch (err) {
        console.error('Failed to fetch agents:', err)
      }
    },
    summaryQuery() {
      return {
        agent_id: this.filters.agent_id || undefined,
        keyword: this.filters.keyword || undefined,
        start_date: this.filters.start_date || undefined,
        end_date: this.filters.end_date || undefined,
        payment_channel: this.filters.payment_channel || undefined
      }
    },
    async fetchSummary() {
      this.summaryLoading = true
      try {
        const res = await getAdminSubscriptionSaleSummary(this.summaryQuery())
        this.summary = res.data || {}
      } catch (err) {
        this.$message.error('获取套餐销售统计失败')
        console.error('Failed to fetch subscription sale summary:', err)
      } finally {
        this.summaryLoading = false
      }
    },
    async fetchList() {
      this.loading = true
      try {
        const res = await listAdminSubscriptionSales({
          page: this.pagination.current,
          page_size: this.pagination.pageSize,
          ...this.summaryQuery(),
          rebate_status: this.filters.rebate_status || undefined
        })
        const data = res.data || {}
        this.list = data.list || []
        this.pagination.total = data.total || 0
        this.selectedRowKeys = []
      } catch (err) {
        this.$message.error('获取套餐销售明细失败')
        console.error('Failed to fetch subscription sales:', err)
      } finally {
        this.loading = false
      }
    },
    handleSearch() {
      this.pagination.current = 1
      this.refreshAll()
    },
    handleDateChange(dates, dateStrings) {
      this.dateRange = dates || []
      this.filters.start_date = dateStrings && dateStrings[0] ? dateStrings[0] : undefined
      this.filters.end_date = dateStrings && dateStrings[1] ? dateStrings[1] : undefined
      this.handleSearch()
    },
    resetFilters() {
      this.dateRange = []
      this.filters = {
        agent_id: undefined,
        keyword: '',
        start_date: undefined,
        end_date: undefined,
        rebate_status: undefined,
        payment_channel: undefined
      }
      this.handleSearch()
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchList()
    },
    handleSettle(record) {
      this.$confirm({
        title: '确认已线下返现并核销？',
        content: `订单 ${record.order_no}，应返现 ￥${this.formatMoney(record.agent_rebate_cny)}`,
        onOk: async () => {
          await settleAdminSubscriptionSale(record.id, { remark: 'admin_settle_subscription_sale' })
          this.$message.success('核销成功')
          this.refreshAll()
        }
      })
    },
    handleBatchSettle() {
      if (!this.selectedRowKeys.length) return
      this.$confirm({
        title: '确认批量核销选中的销售记录？',
        content: `共 ${this.selectedRowKeys.length} 条记录`,
        onOk: async () => {
          this.settling = true
          try {
            await batchSettleAdminSubscriptionSales({ ids: this.selectedRowKeys, remark: 'admin_batch_settle_subscription_sale' })
            this.$message.success('批量核销成功')
            this.refreshAll()
          } finally {
            this.settling = false
          }
        }
      })
    }
  }
}
</script>

<style lang="less" scoped>
.subscription-sale-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 0;
}

.page-header h2 {
  margin: 0;
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.25;
}

.page-header p {
  margin: 4px 0 0;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 13px;
  line-height: 1.5;
}

.header-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.metrics-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metrics {
  margin-bottom: 0;
}

.metric-card {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6px;
  min-height: 108px;
  padding: 16px 18px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: var(--ios-radius-card, 18px);
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.metric-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12.5px;
  font-weight: 500;

  &::before {
    content: '';
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--ios-label-quaternary, #8e8e93);
    flex-shrink: 0;
  }
}

.metric-card.blue .metric-label::before {
  background: var(--ios-blue, #007aff);
}

.metric-card.orange .metric-label::before {
  background: var(--ios-orange-dot, #ff9500);
}

.metric-card.green .metric-label::before {
  background: var(--ios-green-dot, #34c759);
}

.metric-card strong {
  display: block;
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.metric-card.blue strong {
  color: var(--ios-blue, #007aff);
}

.metric-card.orange strong {
  color: var(--ios-orange, #c96a00);
}

.metric-card.green strong {
  color: var(--ios-green, #248a3d);
}

.metric-card small {
  display: block;
  color: var(--ios-label-quaternary, #8e8e93);
  font-size: 12px;
  line-height: 1.4;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.metric-hint {
  margin: 0;
  padding: 0 2px;
  color: var(--ios-label-quaternary, #8e8e93);
  font-size: 12px;
  line-height: 1.5;
}

.table-card {
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: var(--ios-radius-card, 18px);
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.toolbar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px 12px;
  margin-bottom: 14px;
}

.filter-agent {
  width: 240px;
  max-width: 100%;
}

.filter-keyword {
  width: 280px;
  max-width: 100%;
}

.filter-range {
  width: 260px;
  max-width: 100%;
}

.filter-select {
  width: 140px;
  max-width: 100%;
}

.stack-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  line-height: 1.45;
  font-variant-numeric: tabular-nums;
}

.stack-text small {
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12px;
}

.rebate-text {
  color: var(--ios-orange, #c96a00);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.subscription-sale-page /deep/ .ant-table-tbody > tr > td {
  font-variant-numeric: tabular-nums;
}

@media (max-width: 768px) {
  .page-header {
    align-items: flex-start;
  }

  .page-header h2 {
    font-size: 20px;
  }

  .metric-card {
    min-height: 98px;
    padding: 13px 14px;
    border-radius: 16px;
  }

  .metric-card strong {
    font-size: 19px;
  }

  .table-card {
    border-radius: 16px;
  }

  .filter-agent,
  .filter-keyword,
  .filter-range,
  .filter-select,
  .filter-reset {
    width: 100%;
    flex: 1 1 100%;
  }
}
</style>
