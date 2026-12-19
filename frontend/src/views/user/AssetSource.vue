<template>
  <div class="asset-source-page">
    <div class="summary-grid">
      <div class="summary-item balance">
        <div class="summary-icon"><a-icon type="wallet" /></div>
        <div class="summary-body">
          <div class="summary-label">当前余额</div>
          <div class="summary-value">$ {{ formatMoney(balanceInfo.balance) }}</div>
        </div>
      </div>
      <div class="summary-item image">
        <div class="summary-icon"><a-icon type="picture" /></div>
        <div class="summary-body">
          <div class="summary-label">图片积分</div>
          <div class="summary-value">{{ formatCredits(balanceInfo.image_credit_balance) }}</div>
        </div>
      </div>
    </div>

    <a-card class="table-panel" :bordered="false">
      <div class="table-toolbar">
        <div class="toolbar-title">资产明细</div>
        <div class="toolbar-actions">
          <a-select v-model="filters.asset_type" class="filter-select" @change="handleFilterChange">
            <a-select-option value="all">全部资产</a-select-option>
            <a-select-option value="balance">余额</a-select-option>
            <a-select-option value="image_credit">图片积分</a-select-option>
          </a-select>
          <a-select v-model="filters.direction" class="filter-select" @change="handleFilterChange">
            <a-select-option value="all">全部变动</a-select-option>
            <a-select-option value="increase">增加</a-select-option>
            <a-select-option value="decrease">减少</a-select-option>
          </a-select>
          <a-button class="refresh-btn" :loading="loading" @click="fetchRecords">
            <a-icon type="reload" /> 刷新
          </a-button>
        </div>
      </div>

      <a-table
        row-key="record_key"
        :columns="columns"
        :data-source="records"
        :loading="loading"
        :pagination="pagination"
        :scroll="{ x: 1050 }"
        @change="handleTableChange"
      >
        <template slot="amount" slot-scope="text, record">
          <span :class="record.direction === 'increase' ? 'amount-increase' : 'amount-decrease'">
            {{ record.direction === 'increase' ? '+' : '-' }}{{ formatAmount(record) }}
          </span>
        </template>

        <template slot="source" slot-scope="text">
          <span class="source-text">{{ text || '-' }}</span>
        </template>

        <template slot="remark" slot-scope="text">
          <span class="remark-text">{{ text || '-' }}</span>
        </template>

        <template slot="balanceRange" slot-scope="text, record">
          <span class="range-text">
            {{ formatBalanceValue(record.balance_before, record) }}
            <a-icon type="arrow-right" />
            {{ formatBalanceValue(record.balance_after, record) }}
          </span>
        </template>

        <template slot="time" slot-scope="text">
          <span class="time-text">{{ formatTime(text) }}</span>
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script>
import { getAssetSourceRecords, getBalance } from '@/api/user'
import { formatBeijingTime } from '@/utils'

export default {
  name: 'AssetSource',
  data() {
    return {
      loading: false,
      balanceLoading: false,
      balanceInfo: {
        balance: 0,
        image_credit_balance: 0
      },
      filters: {
        asset_type: 'all',
        direction: 'all'
      },
      records: [],
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: '变动', key: 'amount', width: 160, scopedSlots: { customRender: 'amount' } },
        { title: '资产', dataIndex: 'asset_type_text', key: 'asset_type_text', width: 110 },
        { title: '来源', dataIndex: 'source', key: 'source', width: 140, scopedSlots: { customRender: 'source' } },
        { title: '备注', dataIndex: 'remark', key: 'remark', width: 220, ellipsis: true, scopedSlots: { customRender: 'remark' } },
        { title: '变动前后', key: 'balanceRange', width: 240, scopedSlots: { customRender: 'balanceRange' } },
        { title: '时间(北京)', dataIndex: 'created_at', key: 'created_at', width: 180, scopedSlots: { customRender: 'time' } }
      ]
    }
  },
  mounted() {
    this.fetchBalance()
    this.fetchRecords()
  },
  methods: {
    async fetchBalance() {
      this.balanceLoading = true
      try {
        const res = await getBalance()
        this.balanceInfo = res.data || { balance: 0, image_credit_balance: 0 }
      } finally {
        this.balanceLoading = false
      }
    },
    async fetchRecords() {
      this.loading = true
      try {
        const res = await getAssetSourceRecords({
          page: this.pagination.current,
          page_size: this.pagination.pageSize,
          asset_type: this.filters.asset_type,
          direction: this.filters.direction
        })
        const data = res.data || {}
        this.records = data.list || []
        this.pagination.total = data.total || 0
      } finally {
        this.loading = false
      }
    },
    handleFilterChange() {
      this.pagination.current = 1
      this.fetchRecords()
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchRecords()
    },
    formatMoney(value) {
      const num = Number(value || 0)
      return Number.isFinite(num) ? num.toFixed(4) : '0.0000'
    },
    formatAmount(record) {
      if (record && record.asset_type === 'image_credit') {
        return `${this.formatCredits(record.amount)} 积分`
      }
      return `$ ${this.formatMoney(record && record.amount)}`
    },
    formatBalanceValue(value, record) {
      if (record && record.asset_type === 'image_credit') {
        return `${this.formatCredits(value)} 积分`
      }
      return `$ ${this.formatMoney(value)}`
    },
    formatCredits(value) {
      const num = Number(value || 0)
      return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/\.0+$/, '').replace(/(\.\d*?)0+$/, '$1')
    },
    formatTime(value) {
      return value ? formatBeijingTime(value, 'YYYY-MM-DD HH:mm:ss') : '-'
    }
  }
}
</script>

<style lang="less" scoped>
.asset-source-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 0;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.summary-item {
  min-width: 0;
  min-height: 92px;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

  &.balance .summary-icon {
    color: var(--ios-blue, #007aff);
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  }

  &.image .summary-icon {
    color: var(--ios-indigo, #5856d6);
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
  }
}

.summary-body {
  flex: 1;
  min-width: 0;
}

.summary-icon {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 44px;
  border-radius: 12px;
  font-size: 20px;
}

.summary-label {
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 4px;
}

.summary-value {
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 24px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  word-break: break-all;
}

.table-panel {
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px 12px;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.toolbar-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  letter-spacing: -0.01em;
}

.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 8px 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.filter-select {
  width: 136px;
}

.amount-increase {
  color: var(--ios-green, #248a3d);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.amount-decrease {
  color: var(--ios-red, #d70015);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.source-text {
  color: var(--ios-label-primary, #1c1c1e);
  font-weight: 600;
}

.remark-text {
  color: var(--ios-label-secondary, #48484a);
}

.range-text {
  color: var(--ios-label-secondary, #48484a);
  white-space: nowrap;
  font-variant-numeric: tabular-nums;

  .anticon {
    margin: 0 6px;
    color: var(--ios-label-quaternary, #8e8e93);
    font-size: 11px;
  }
}

.time-text {
  color: var(--ios-label-tertiary, #6e6e73);
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

@media (max-width: 768px) {
  .summary-grid {
    gap: 12px;
  }

  .summary-item {
    min-height: auto;
    padding: 14px 16px;
    border-radius: 16px;
  }

  .summary-icon {
    width: 38px;
    height: 38px;
    flex-basis: 38px;
    font-size: 18px;
  }

  .summary-value {
    font-size: 20px;
  }

  .table-panel {
    border-radius: 16px;
  }

  .table-toolbar {
    align-items: stretch;
    flex-direction: column;
    gap: 10px;
  }

  .toolbar-actions {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  .filter-select {
    width: 100%;
  }

  .refresh-btn {
    grid-column: 1 / -1;
    width: 100%;
  }
}

@media (max-width: 640px) {
  .summary-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
