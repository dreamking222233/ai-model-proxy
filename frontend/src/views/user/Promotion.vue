<template>
  <div class="promotion-page">
    <div class="summary-grid">
      <div class="summary-item">
        <div class="summary-icon"><a-icon type="link" /></div>
        <div class="summary-body">
          <div class="summary-label">推广注册链接</div>
          <div class="link-row">
            <a-input class="link-input" :value="overview.invite_url || '-'" read-only />
            <a-button type="primary" icon="copy" class="copy-btn" :disabled="!overview.invite_url" @click="copyLink">复制</a-button>
          </div>
        </div>
      </div>
      <div class="metric-item">
        <span>注册人数</span>
        <strong>{{ overview.register_count || 0 }}</strong>
      </div>
      <div class="metric-item green">
        <span>已充值人数</span>
        <strong>{{ overview.recharge_user_count || 0 }}</strong>
      </div>
      <div class="metric-item blue">
        <span>余额返现</span>
        <strong>$ {{ formatUsd(overview.total_reward_usd) }}</strong>
      </div>
      <div class="metric-item cyan">
        <span>图片积分返现</span>
        <strong>{{ formatCredits(overview.total_reward_image_credits) }}</strong>
      </div>
    </div>

    <a-card class="table-panel" :bordered="false">
      <div class="table-toolbar">
        <div>
          <div class="toolbar-title">推广注册用户</div>
          <div class="toolbar-subtitle">通过当前推广链接注册的用户及充值状态</div>
        </div>
        <a-button :loading="loading || overviewLoading" icon="reload" @click="refreshAll">刷新</a-button>
      </div>
      <a-table
        row-key="relation_id"
        :columns="columns"
        :data-source="records"
        :loading="loading"
        :pagination="pagination"
        :scroll="{ x: 1100 }"
        @change="handleTableChange"
      >
        <template slot="userInfo" slot-scope="text, record">
          <div class="stack-text">
            <strong>{{ record.invited_username || '-' }}</strong>
            <small>{{ record.invited_email || '-' }}</small>
          </div>
        </template>
        <template slot="recharged" slot-scope="text, record">
          <a-tag :color="record.has_recharged ? 'green' : 'default'">
            {{ record.has_recharged ? '已充值' : '未充值' }}
          </a-tag>
        </template>
        <template slot="money" slot-scope="text">
          <span class="tnum-cell">￥{{ formatMoney(text) }}</span>
        </template>
        <template slot="usd" slot-scope="text">
          <span class="tnum-cell">$ {{ formatUsd(text) }}</span>
        </template>
        <template slot="credits" slot-scope="text">
          <span class="tnum-cell">{{ formatCredits(text) }}</span>
        </template>
        <template slot="time" slot-scope="text">
          <span class="time-cell">{{ formatTime(text) }}</span>
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script>
import { getUserPromotionOverview, listUserPromotionInvitedUsers } from '@/api/promotion'
import { formatBeijingTime } from '@/utils'

export default {
  name: 'Promotion',
  data() {
    return {
      overviewLoading: false,
      loading: false,
      overview: {},
      records: [],
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: '用户', key: 'userInfo', width: 220, scopedSlots: { customRender: 'userInfo' } },
        { title: '充值状态', key: 'recharged', width: 120, scopedSlots: { customRender: 'recharged' } },
        { title: '累计充值', dataIndex: 'total_recharge_cny', key: 'total_recharge_cny', width: 130, scopedSlots: { customRender: 'money' } },
        { title: '余额返现', dataIndex: 'total_reward_usd', key: 'total_reward_usd', width: 130, scopedSlots: { customRender: 'usd' } },
        { title: '图片积分返现', dataIndex: 'total_reward_image_credits', key: 'total_reward_image_credits', width: 140, scopedSlots: { customRender: 'credits' } },
        { title: '注册时间', dataIndex: 'registered_at', key: 'registered_at', width: 180, scopedSlots: { customRender: 'time' } },
        { title: '首充时间', dataIndex: 'first_recharged_at', key: 'first_recharged_at', width: 180, scopedSlots: { customRender: 'time' } }
      ]
    }
  },
  mounted() {
    this.refreshAll()
  },
  methods: {
    refreshAll() {
      this.fetchOverview()
      this.fetchRecords()
    },
    async fetchOverview() {
      this.overviewLoading = true
      try {
        const res = await getUserPromotionOverview()
        this.overview = res.data || {}
      } finally {
        this.overviewLoading = false
      }
    },
    async fetchRecords() {
      this.loading = true
      try {
        const res = await listUserPromotionInvitedUsers({
          page: this.pagination.current,
          page_size: this.pagination.pageSize
        })
        const data = res.data || {}
        this.records = data.list || []
        this.pagination.total = data.total || 0
      } finally {
        this.loading = false
      }
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchRecords()
    },
    copyLink() {
      const text = this.overview.invite_url
      if (!text) return
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => this.$message.success('推广链接已复制'))
      } else {
        const input = document.createElement('input')
        input.value = text
        document.body.appendChild(input)
        input.select()
        document.execCommand('copy')
        document.body.removeChild(input)
        this.$message.success('推广链接已复制')
      }
    },
    formatTime(value) {
      return value ? formatBeijingTime(value, 'YYYY-MM-DD HH:mm:ss') : '-'
    },
    formatMoney(value) {
      return Number(value || 0).toFixed(2)
    },
    formatUsd(value) {
      return Number(value || 0).toFixed(4)
    },
    formatCredits(value) {
      const num = Number(value || 0)
      return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/\.0+$/, '').replace(/(\.\d*?)0+$/, '$1')
    }
  }
}
</script>

<style lang="less" scoped>
.promotion-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 0;
}

.summary-grid {
  display: grid;
  grid-template-columns: minmax(260px, 2fr) repeat(4, minmax(120px, 1fr));
  gap: 14px;
}

.summary-item,
.metric-item,
.table-panel {
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.summary-item {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
}

.summary-body {
  flex: 1;
  min-width: 0;
}

.summary-icon {
  width: 44px;
  height: 44px;
  flex: 0 0 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  color: var(--ios-blue, #007aff);
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  font-size: 20px;
}

.summary-label,
.metric-item span,
.toolbar-subtitle {
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 13px;
}

.summary-label {
  font-weight: 500;
}

.link-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
  min-width: 0;
}

.link-input {
  flex: 1;
  min-width: 0;
  font-family: var(--ios-font-mono);
  font-size: 12.5px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
}

.copy-btn {
  flex-shrink: 0;
}

.metric-item {
  min-width: 0;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6px;

  span {
    font-size: 12.5px;
    font-weight: 500;
  }

  strong {
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 22px;
    font-weight: 700;
    line-height: 1.2;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    word-break: break-all;
  }
}

.metric-item.green strong { color: var(--ios-green, #248a3d); }
.metric-item.blue strong { color: var(--ios-blue, #007aff); }
.metric-item.cyan strong { color: var(--ios-indigo, #5856d6); }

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

.toolbar-subtitle {
  margin-top: 2px;
  font-size: 12.5px;
}

.stack-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;

  strong {
    color: var(--ios-label-primary, #1c1c1e);
    font-weight: 600;
  }

  small {
    color: var(--ios-label-tertiary, #6e6e73);
    word-break: break-all;
  }
}

.tnum-cell,
.time-cell {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.time-cell {
  color: var(--ios-label-tertiary, #6e6e73);
}

@media (max-width: 1280px) {
  .summary-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .summary-item {
    grid-column: 1 / -1;
  }
}

@media (max-width: 768px) {
  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  .summary-item,
  .metric-item,
  .table-panel {
    border-radius: 16px;
  }

  .summary-item {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
    padding: 14px;
  }

  .summary-icon {
    width: 36px;
    height: 36px;
    flex-basis: 36px;
    font-size: 17px;
  }

  .summary-body {
    width: 100%;
  }

  .metric-item {
    padding: 14px;

    strong {
      font-size: 18px;
    }
  }

  .table-toolbar {
    align-items: flex-start;
  }
}

@media (max-width: 420px) {
  .link-row {
    flex-direction: column;
    align-items: stretch;
  }

  .copy-btn {
    width: 100%;
  }
}
</style>
