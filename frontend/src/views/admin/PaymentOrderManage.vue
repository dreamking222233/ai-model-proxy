<template>
  <div class="payment-order-page">
    <div class="page-header ios-page-header">
      <div>
        <h2>支付明细</h2>
        <p>查看平台直营用户与代理站用户的全部线上充值订单明细。</p>
      </div>
      <a-button icon="reload" class="header-refresh-btn" :loading="loading" @click="fetchList">刷新</a-button>
    </div>

    <div class="stats-section">
      <a-row :gutter="[16, 16]" class="stat-row">
        <a-col v-for="card in statCards" :key="card.title" :xs="12" :sm="12" :xl="6">
          <div class="stat-card" :class="card.class">
            <span class="stat-label">{{ card.title }}</span>
            <strong class="stat-value">{{ card.value }}</strong>
            <small class="stat-desc">{{ card.desc }}</small>
          </div>
        </a-col>
      </a-row>
      <p class="stat-hint">{{ summaryHint }}</p>
    </div>

    <a-card :bordered="false" class="table-card">
      <div class="toolbar">
        <a-input-search
          v-model="filters.keyword"
          placeholder="搜索订单号、支付流水号、用户名、代理名、域名"
          allowClear
          class="filter-item filter-keyword"
          @search="handleSearch"
        />
        <a-select v-model="filters.time_field" placeholder="时间字段" class="filter-item filter-time" @change="handleSearch">
          <a-select-option value="created_at">创建时间(北京)</a-select-option>
          <a-select-option value="paid_at">支付时间(北京)</a-select-option>
        </a-select>
        <a-range-picker :value="dateRange" format="YYYY-MM-DD" class="filter-item filter-range" @change="handleDateChange" />
        <a-select v-model="filters.site_scope" allowClear placeholder="客户类型" class="filter-item filter-select" @change="handleSearch">
          <a-select-option value="platform">直属用户</a-select-option>
          <a-select-option value="agent">代理客户</a-select-option>
        </a-select>
        <a-select v-model="filters.payment_channel" allowClear placeholder="支付平台" class="filter-item filter-select" @change="handleSearch">
          <a-select-option value="alipay">支付宝</a-select-option>
          <a-select-option value="wechat">微信</a-select-option>
        </a-select>
        <a-select v-model="filters.recharge_type" allowClear placeholder="充值类型" class="filter-item filter-select" @change="handleSearch">
          <a-select-option value="balance">余额</a-select-option>
          <a-select-option value="image_credit">图片积分</a-select-option>
          <a-select-option value="subscription">套餐</a-select-option>
        </a-select>
        <a-select v-model="filters.status" allowClear placeholder="订单状态" class="filter-item filter-select" @change="handleSearch">
          <a-select-option value="pending">待支付</a-select-option>
          <a-select-option value="paid">已支付</a-select-option>
          <a-select-option value="closed">已关闭</a-select-option>
          <a-select-option value="failed">失败</a-select-option>
        </a-select>
        <a-input
          v-model="filters.agent_keyword"
          allowClear
          placeholder="归属代理名称/编码/域名"
          class="filter-item filter-agent"
          @pressEnter="handleSearch"
        />
        <a-input
          v-model="filters.source_host"
          allowClear
          placeholder="来源域名"
          class="filter-item filter-host"
          @pressEnter="handleSearch"
        />
        <a-button class="filter-item filter-reset" @click="resetFilters">重置筛选</a-button>
      </div>

      <a-table
        :columns="columns"
        :data-source="list"
        :loading="loading"
        :pagination="pagination"
        row-key="order_no"
        @change="handleTableChange"
        :scroll="{ x: 2200 }"
      >
        <template slot="paymentChannel" slot-scope="text, record">
          <a-tag :color="record.payment_channel === 'alipay' ? 'blue' : 'green'">
            {{ record.payment_channel_text || text || '-' }}
          </a-tag>
        </template>
        <template slot="customerType" slot-scope="text, record">
          <a-tag :color="record.customer_type === 'agent' ? 'orange' : 'purple'">
            {{ record.customer_type_text || text || '-' }}
          </a-tag>
        </template>
        <template slot="rechargeType" slot-scope="text">
          <a-tag :color="text === 'subscription' ? 'purple' : (text === 'image_credit' ? 'cyan' : 'blue')">{{ rechargeTypeText(text) }}</a-tag>
        </template>
        <template slot="userInfo" slot-scope="text, record">
          <div class="stack-text">
            <strong>{{ record.username || '-' }}</strong>
            <small>ID: {{ record.user_id || '-' }}</small>
          </div>
        </template>
        <template slot="agentInfo" slot-scope="text, record">
          <div class="stack-text">
            <strong>{{ record.agent_name || '平台直营' }}</strong>
            <small v-if="record.agent_id">代理ID: {{ record.agent_id }}</small>
            <small v-else>直属用户订单</small>
          </div>
        </template>
        <template slot="amount" slot-scope="text, record">
          <div class="stack-text">
            <strong>￥{{ formatMoney(record.amount_cny) }}</strong>
            <small>到账 {{ orderCreditText(record) }}</small>
          </div>
        </template>
        <template slot="agentIncome" slot-scope="text, record">
          <span>{{ record.agent_id ? `￥${formatMoney(text)}` : '-' }}</span>
        </template>
        <template slot="rates" slot-scope="text, record">
          <div v-if="record.recharge_type !== 'subscription'" class="stack-text">
            <small>用户 1 : {{ formatRate(record.user_recharge_rate) }}</small>
            <small v-if="record.agent_id">结算 1 : {{ formatRate(record.agent_settlement_rate) }}</small>
          </div>
          <span v-else>-</span>
        </template>
        <template slot="status" slot-scope="text">
          <a-tag :color="statusColor(text)">{{ statusText(text) }}</a-tag>
        </template>
        <template slot="time" slot-scope="text">
          {{ formatTime(text) }}
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script>
import { listAdminPaymentOrders } from '@/api/payment'
import { formatBeijingTime } from '@/utils'

export default {
  name: 'PaymentOrderManage',
  data() {
    return {
      loading: false,
      list: [],
      dateRange: [],
      summary: {
        range_start: undefined,
        range_end: undefined,
        time_field: 'created_at',
        defaulted_to_today: true,
        paid_count: 0,
        paid_amount_cny: 0,
        pending_count: 0,
        closed_count: 0,
        failed_count: 0,
        paid_credited_usd: 0,
        paid_credited_image_credits: 0,
        paid_agent_income_cny: 0,
        alipay_paid_count: 0,
        alipay_paid_amount_cny: 0,
        wechat_paid_count: 0,
        wechat_paid_amount_cny: 0
      },
      filters: {
        keyword: '',
        time_field: 'created_at',
        start_date: undefined,
        end_date: undefined,
        site_scope: undefined,
        payment_channel: undefined,
        recharge_type: undefined,
        status: undefined,
        agent_keyword: '',
        source_host: ''
      },
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: '订单号', dataIndex: 'order_no', key: 'order_no', width: 220 },
        { title: '支付平台', key: 'payment_channel', width: 120, scopedSlots: { customRender: 'paymentChannel' } },
        { title: '充值类型', dataIndex: 'recharge_type', key: 'recharge_type', width: 120, scopedSlots: { customRender: 'rechargeType' } },
        { title: '客户类型', key: 'customer_type', width: 120, scopedSlots: { customRender: 'customerType' } },
        { title: '用户', key: 'username', width: 160, scopedSlots: { customRender: 'userInfo' } },
        { title: '归属', key: 'agent_name', width: 180, scopedSlots: { customRender: 'agentInfo' } },
        { title: '来源域名', dataIndex: 'source_host', key: 'source_host', width: 170 },
        { title: '支付金额', key: 'amount_cny', width: 150, scopedSlots: { customRender: 'amount' } },
        { title: '比例快照', key: 'rates', width: 140, scopedSlots: { customRender: 'rates' } },
        { title: '代理分润', dataIndex: 'agent_income_cny', key: 'agent_income_cny', width: 120, scopedSlots: { customRender: 'agentIncome' } },
        { title: '订单状态', dataIndex: 'status', key: 'status', width: 110, scopedSlots: { customRender: 'status' } },
        { title: '支付流水号', dataIndex: 'channel_trade_no', key: 'channel_trade_no', width: 210 },
        { title: '支付成功时间(北京)', dataIndex: 'paid_at', key: 'paid_at', width: 190, scopedSlots: { customRender: 'time' } },
        { title: '创建时间(北京)', dataIndex: 'created_at', key: 'created_at', width: 190, scopedSlots: { customRender: 'time' } }
      ]
    }
  },
  computed: {
    summaryRangeLabel() {
      const field = this.summary.time_field === 'paid_at' ? '支付时间' : '创建时间'
      if (this.summary.defaulted_to_today) {
        return `今日 · 按${field}`
      }
      const start = this.summary.range_start
      const end = this.summary.range_end
      if (start && end) {
        return start === end ? `${start} · 按${field}` : `${start} 至 ${end} · 按${field}`
      }
      return `全部时间 · 按${field}`
    },
    summaryHint() {
      return this.summary.defaulted_to_today
        ? `未选日期时默认统计今日；成功金额只计已支付订单。当前口径：${this.summaryRangeLabel}`
        : `统计随顶部筛选条件更新，成功金额只计已支付订单。当前口径：${this.summaryRangeLabel}`
    },
    statCards() {
      return [
        {
          title: '成功支付金额',
          value: `￥${this.formatMoney(this.summary.paid_amount_cny)}`,
          desc: `支付宝 ￥${this.formatMoney(this.summary.alipay_paid_amount_cny)} · 微信 ￥${this.formatMoney(this.summary.wechat_paid_amount_cny)}`,
          class: 'stat-paid'
        },
        {
          title: '成功支付笔数',
          value: this.formatNumber(this.summary.paid_count),
          desc: `支付宝 ${this.formatNumber(this.summary.alipay_paid_count)} 笔 · 微信 ${this.formatNumber(this.summary.wechat_paid_count)} 笔`,
          class: 'stat-count'
        },
        {
          title: '待支付笔数',
          value: this.formatNumber(this.summary.pending_count),
          desc: `已关闭 ${this.formatNumber(this.summary.closed_count)} · 失败 ${this.formatNumber(this.summary.failed_count)}`,
          class: 'stat-pending'
        },
        {
          title: '代理分润',
          value: `￥${this.formatMoney(this.summary.paid_agent_income_cny)}`,
          desc: `到账 $${this.formatUsd(this.summary.paid_credited_usd)} · ${this.formatCredits(this.summary.paid_credited_image_credits)} 积分`,
          class: 'stat-income'
        }
      ]
    }
  },
  mounted() {
    this.fetchList()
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
    formatUsd(value) {
      return Number(value || 0).toFixed(4)
    },
    formatRate(value) {
      const number = Number(value || 0)
      return number > 0 && Number.isFinite(number) ? number.toFixed(6).replace(/\.?0+$/, '') : '-'
    },
    formatCredits(value) {
      const num = Number(value || 0)
      return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/\.0+$/, '').replace(/(\.\d*?)0+$/, '$1')
    },
    rechargeTypeText(type) {
      const map = { balance: '余额', image_credit: '图片积分', subscription: '套餐' }
      return map[type || 'balance'] || type || '-'
    },
    orderCreditText(record) {
      if ((record && record.recharge_type) === 'image_credit') {
        return `${this.formatCredits(record.credited_image_credits)} 积分`
      }
      if ((record && record.recharge_type) === 'subscription') {
        return `${record.plan_name_snapshot || '套餐'} / ${record.duration_days_snapshot || 0} 天`
      }
      return `$${this.formatUsd(record && record.credited_usd)}`
    },
    statusText(status) {
      const map = { pending: '待支付', paid: '已支付', closed: '已关闭', failed: '失败' }
      return map[status] || status || '-'
    },
    statusColor(status) {
      const map = { pending: 'orange', paid: 'green', closed: 'default', failed: 'red' }
      return map[status] || 'blue'
    },
    handleSearch() {
      this.pagination.current = 1
      this.fetchList()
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
        keyword: '',
        time_field: 'created_at',
        start_date: undefined,
        end_date: undefined,
        site_scope: undefined,
        payment_channel: undefined,
        recharge_type: undefined,
        status: undefined,
        agent_keyword: '',
        source_host: ''
      }
      this.handleSearch()
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchList()
    },
    async fetchList() {
      this.loading = true
      try {
        const res = await listAdminPaymentOrders({
          page: this.pagination.current,
          page_size: this.pagination.pageSize,
          keyword: this.filters.keyword || undefined,
          time_field: this.filters.time_field || 'created_at',
          start_date: this.filters.start_date || undefined,
          end_date: this.filters.end_date || undefined,
          site_scope: this.filters.site_scope || undefined,
          payment_channel: this.filters.payment_channel || undefined,
          recharge_type: this.filters.recharge_type || undefined,
          include_subscription: 1,
          status: this.filters.status || undefined,
          agent_keyword: this.filters.agent_keyword || undefined,
          source_host: this.filters.source_host || undefined
        })
        const data = res.data || {}
        this.list = data.list || []
        this.pagination.total = data.total || 0
        if (data.summary) {
          this.summary = { ...this.summary, ...data.summary }
        }
      } catch (err) {
        this.$message.error('获取支付明细失败')
        console.error('Failed to fetch payment orders:', err)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style lang="less" scoped>
.payment-order-page {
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

  h2 {
    margin: 0;
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.025em;
    line-height: 1.25;
  }

  p {
    margin: 4px 0 0;
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 13px;
    line-height: 1.5;
  }
}

.stats-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-row {
  margin-bottom: 0;
}

.stat-card {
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

  .stat-label {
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

  .stat-value {
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
  }

  .stat-desc {
    color: var(--ios-label-quaternary, #8e8e93);
    font-size: 12px;
    line-height: 1.4;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
  }

  &.stat-paid {
    .stat-label::before {
      background: var(--ios-green-dot, #34c759);
    }

    .stat-value {
      color: var(--ios-green, #248a3d);
    }
  }

  &.stat-count {
    .stat-label::before {
      background: var(--ios-blue, #007aff);
    }

    .stat-value {
      color: var(--ios-blue, #007aff);
    }
  }

  &.stat-pending {
    .stat-label::before {
      background: var(--ios-orange-dot, #ff9500);
    }

    .stat-value {
      color: var(--ios-orange, #c96a00);
    }
  }

  &.stat-income {
    .stat-label::before {
      background: var(--ios-indigo, #5856d6);
    }

    .stat-value {
      color: var(--ios-indigo, #5856d6);
    }
  }
}

.stat-hint {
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
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 10px 12px;
  align-items: center;
  margin-bottom: 16px;
}

.filter-item {
  width: 100%;
  min-width: 0;
}

.filter-keyword {
  grid-column: span 5;
}

.filter-time {
  grid-column: span 3;
}

.filter-range {
  grid-column: span 4;
}

.filter-select {
  grid-column: span 3;
}

.filter-agent {
  grid-column: span 5;
}

.filter-host {
  grid-column: span 4;
}

.filter-reset {
  grid-column: span 3;
}

.payment-order-page /deep/ .ant-calendar-picker {
  width: 100%;
  min-width: 0;
}

.payment-order-page /deep/ .ant-table-tbody > tr > td {
  font-variant-numeric: tabular-nums;
}

.stack-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  line-height: 1.45;
  font-variant-numeric: tabular-nums;

  small {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
  }
}

@media (max-width: 1080px) {
  .toolbar {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .filter-keyword,
  .filter-range {
    grid-column: 1 / -1;
  }

  .filter-time,
  .filter-select,
  .filter-agent,
  .filter-host,
  .filter-reset {
    grid-column: span 1;
  }
}

@media (max-width: 768px) {
  .page-header {
    align-items: flex-start;

    h2 {
      font-size: 20px;
    }
  }

  .header-refresh-btn {
    align-self: flex-start;
  }

  .stat-card {
    min-height: 98px;
    padding: 13px 14px;
    border-radius: 16px;

    .stat-value {
      font-size: 19px;
    }
  }

  .table-card {
    border-radius: 16px;
  }

  .toolbar {
    grid-template-columns: minmax(0, 1fr);
    gap: 10px;
  }

  .filter-keyword,
  .filter-time,
  .filter-range,
  .filter-select,
  .filter-agent,
  .filter-host,
  .filter-reset {
    grid-column: 1 / -1;
  }
}
</style>
