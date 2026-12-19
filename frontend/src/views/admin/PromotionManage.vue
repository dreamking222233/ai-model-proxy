<template>
  <div class="promotion-manage-page">
    <div class="page-header ios-page-header">
      <div>
        <h2>推广记录</h2>
        <p>查看直营站与代理站用户推广注册、充值返现记录。</p>
      </div>
      <a-button icon="reload" class="header-refresh-btn" :loading="loadingRelations || loadingRewards" @click="refreshAll">刷新</a-button>
    </div>

    <div class="summary-grid">
      <div class="summary-item">
        <span>推广关系数</span>
        <strong>{{ summary.relation_count || 0 }}</strong>
      </div>
      <div class="summary-item">
        <span>返现记录数</span>
        <strong>{{ summary.reward_count || 0 }}</strong>
      </div>
      <div class="summary-item">
        <span>累计返现</span>
        <strong>{{ summaryAmountText }}</strong>
      </div>
    </div>

    <a-card :bordered="false" class="table-card">
      <a-tabs v-model="activeTab">
        <a-tab-pane key="relations" tab="推广关系">
          <div class="toolbar">
            <a-input-search v-model="relationFilters.keyword" allowClear placeholder="搜索推广人/被推广人/邀请码" class="filter-keyword" @search="handleRelationSearch" />
            <a-select v-model="relationFilters.site_scope" allowClear placeholder="站点类型" class="filter-select" @change="handleRelationSearch">
              <a-select-option value="platform">直营站</a-select-option>
              <a-select-option value="agent">代理站</a-select-option>
            </a-select>
            <a-select v-model="relationFilters.has_recharged" allowClear placeholder="充值状态" class="filter-select" @change="handleRelationSearch">
              <a-select-option value="yes">已充值</a-select-option>
              <a-select-option value="no">未充值</a-select-option>
            </a-select>
            <a-input v-model="relationFilters.agent_id" allowClear placeholder="代理ID，直营填0" class="filter-agent" @pressEnter="handleRelationSearch" />
            <a-button type="primary" icon="link" class="filter-action" @click="openManualBind">手动绑定</a-button>
          </div>
          <a-table
            row-key="relation_id"
            :columns="relationColumns"
            :data-source="relations"
            :loading="loadingRelations"
            :pagination="relationPagination"
            :scroll="{ x: 1590 }"
            @change="handleRelationTableChange"
          >
            <template slot="promoter" slot-scope="text, record"><div class="stack-text"><strong>{{ record.promoter_username }}</strong><small>{{ record.promoter_email }}</small></div></template>
            <template slot="invited" slot-scope="text, record"><div class="stack-text"><strong>{{ record.invited_username }}</strong><small>{{ record.invited_email }}</small></div></template>
            <template slot="site" slot-scope="text, record"><a-tag :color="record.site_scope === 'agent' ? 'orange' : 'purple'">{{ record.site_scope === 'agent' ? '代理站' : '直营站' }}</a-tag></template>
            <template slot="status" slot-scope="text, record"><a-tag :color="record.has_recharged ? 'green' : 'default'">{{ record.has_recharged ? '已充值' : '未充值' }}</a-tag></template>
            <template slot="money" slot-scope="text">￥{{ formatMoney(text) }}</template>
            <template slot="usd" slot-scope="text">$ {{ formatUsd(text) }}</template>
            <template slot="credits" slot-scope="text">{{ formatCredits(text) }}</template>
            <template slot="time" slot-scope="text">{{ formatTime(text) }}</template>
          </a-table>
        </a-tab-pane>
        <a-tab-pane key="rewards" tab="返现明细">
          <div class="toolbar">
            <a-input-search v-model="rewardFilters.keyword" allowClear placeholder="搜索订单号/用户/邀请码" class="filter-keyword" @search="handleRewardSearch" />
            <a-select v-model="rewardFilters.reward_asset_type" allowClear placeholder="返现资产" class="filter-select" @change="handleRewardSearch">
              <a-select-option value="balance">余额</a-select-option>
              <a-select-option value="image_credit">图片积分</a-select-option>
            </a-select>
            <a-select v-model="rewardFilters.recharge_type" allowClear placeholder="充值类型" class="filter-select" @change="handleRewardSearch">
              <a-select-option value="balance">余额充值</a-select-option>
              <a-select-option value="image_credit">图片积分</a-select-option>
            </a-select>
            <a-input v-model="rewardFilters.agent_id" allowClear placeholder="代理ID，直营填0" class="filter-agent" @pressEnter="handleRewardSearch" />
          </div>
          <a-table
            row-key="id"
            :columns="rewardColumns"
            :data-source="rewards"
            :loading="loadingRewards"
            :pagination="rewardPagination"
            :scroll="{ x: 1450 }"
            @change="handleRewardTableChange"
          >
            <template slot="promoter" slot-scope="text, record"><div class="stack-text"><strong>{{ record.promoter_username }}</strong><small>{{ record.promoter_email }}</small></div></template>
            <template slot="invited" slot-scope="text, record"><div class="stack-text"><strong>{{ record.invited_username }}</strong><small>{{ record.invited_email }}</small></div></template>
            <template slot="asset" slot-scope="text">{{ assetText(text) }}</template>
            <template slot="reward" slot-scope="text, record">{{ rewardText(record) }}</template>
            <template slot="money" slot-scope="text">￥{{ formatMoney(text) }}</template>
            <template slot="time" slot-scope="text">{{ formatTime(text) }}</template>
          </a-table>
        </a-tab-pane>
      </a-tabs>
    </a-card>

    <a-modal
      title="手动绑定推广关系"
      :visible="manualBindVisible"
      :confirm-loading="manualBindLoading"
      ok-text="确认绑定"
      cancel-text="取消"
      @ok="submitManualBind"
      @cancel="closeManualBind"
    >
      <a-alert
        type="info"
        show-icon
        message="绑定后，被推广用户后续在线充值会为推广人产生返现；历史充值不会回溯返现。"
        style="margin-bottom: 16px"
      />
      <a-form :form="manualBindForm" layout="vertical">
        <a-form-item label="推广人用户ID">
          <a-input-number
            v-decorator="['promoter_user_id', { rules: [{ required: true, message: '请输入推广人用户ID' }] }]"
            :min="1"
            style="width: 100%"
            placeholder="获得返现的用户ID"
          />
        </a-form-item>
        <a-form-item label="被推广人用户ID">
          <a-input-number
            v-decorator="['invited_user_id', { rules: [{ required: true, message: '请输入被推广人用户ID' }] }]"
            :min="1"
            style="width: 100%"
            placeholder="后续充值触发返现的用户ID"
          />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script>
import { getAdminPromotionSummary, listAdminPromotionRelations, listAdminPromotionRewards, manualBindPromotionRelation } from '@/api/promotion'
import { formatBeijingTime } from '@/utils'

export default {
  name: 'PromotionManage',
  data() {
    return {
      activeTab: 'relations',
      loadingSummary: false,
      loadingRelations: false,
      loadingRewards: false,
      manualBindVisible: false,
      manualBindLoading: false,
      summary: {
        relation_count: 0,
        reward_count: 0,
        reward_amount_total: 0
      },
      relations: [],
      rewards: [],
      relationFilters: { keyword: '', site_scope: undefined, has_recharged: undefined, agent_id: '' },
      rewardFilters: { keyword: '', reward_asset_type: undefined, recharge_type: undefined, agent_id: '' },
      relationPagination: { current: 1, pageSize: 20, total: 0, showSizeChanger: true, showTotal: total => `共 ${total} 条` },
      rewardPagination: { current: 1, pageSize: 20, total: 0, showSizeChanger: true, showTotal: total => `共 ${total} 条` },
      relationColumns: [
        { title: '邀请码', dataIndex: 'invite_code', key: 'invite_code', width: 110 },
        { title: '推广人', key: 'promoter', width: 200, scopedSlots: { customRender: 'promoter' } },
        { title: '被推广人', key: 'invited', width: 200, scopedSlots: { customRender: 'invited' } },
        { title: '站点', key: 'site', width: 110, scopedSlots: { customRender: 'site' } },
        { title: '代理', dataIndex: 'agent_name', key: 'agent_name', width: 160 },
        { title: '充值状态', key: 'status', width: 110, scopedSlots: { customRender: 'status' } },
        { title: '累计充值', dataIndex: 'total_recharge_cny', key: 'total_recharge_cny', width: 120, scopedSlots: { customRender: 'money' } },
        { title: '余额返现', dataIndex: 'total_reward_usd', key: 'total_reward_usd', width: 120, scopedSlots: { customRender: 'usd' } },
        { title: '积分返现', dataIndex: 'total_reward_image_credits', key: 'total_reward_image_credits', width: 120, scopedSlots: { customRender: 'credits' } },
        { title: '注册时间', dataIndex: 'registered_at', key: 'registered_at', width: 170, scopedSlots: { customRender: 'time' } },
        { title: '首充时间', dataIndex: 'first_recharged_at', key: 'first_recharged_at', width: 170, scopedSlots: { customRender: 'time' } }
      ],
      rewardColumns: [
        { title: '订单号', dataIndex: 'order_no', key: 'order_no', width: 210 },
        { title: '推广人', key: 'promoter', width: 190, scopedSlots: { customRender: 'promoter' } },
        { title: '被推广人', key: 'invited', width: 190, scopedSlots: { customRender: 'invited' } },
        { title: '充值金额', dataIndex: 'amount_cny', key: 'amount_cny', width: 110, scopedSlots: { customRender: 'money' } },
        { title: '返现资产', dataIndex: 'reward_asset_type', key: 'reward_asset_type', width: 110, scopedSlots: { customRender: 'asset' } },
        { title: '返现金额', key: 'reward_amount', width: 130, scopedSlots: { customRender: 'reward' } },
        { title: '支付时间', dataIndex: 'paid_at', key: 'paid_at', width: 170, scopedSlots: { customRender: 'time' } },
        { title: '返现时间', dataIndex: 'created_at', key: 'created_at', width: 170, scopedSlots: { customRender: 'time' } }
      ]
    }
  },
  beforeCreate() {
    this.manualBindForm = this.$form.createForm(this, { name: 'manual_bind_promotion' })
  },
  mounted() {
    this.refreshAll()
  },
  computed: {
    summaryAmountText() {
      return Number(this.summary.reward_amount_total || 0).toFixed(4)
    }
  },
  methods: {
    refreshAll() { this.fetchSummary(); this.fetchRelations(); this.fetchRewards() },
    openManualBind() {
      this.manualBindVisible = true
      this.$nextTick(() => {
        this.manualBindForm.resetFields()
      })
    },
    closeManualBind() {
      if (this.manualBindLoading) return
      this.manualBindVisible = false
      this.manualBindForm.resetFields()
    },
    submitManualBind() {
      this.manualBindForm.validateFields(async (err, values) => {
        if (err) return
        if (Number(values.promoter_user_id) === Number(values.invited_user_id)) {
          this.$message.error('推广人和被推广人不能是同一用户')
          return
        }
        this.manualBindLoading = true
        try {
          await manualBindPromotionRelation({
            promoter_user_id: Number(values.promoter_user_id),
            invited_user_id: Number(values.invited_user_id)
          })
          this.$message.success('推广关系绑定成功')
          this.manualBindVisible = false
          this.manualBindForm.resetFields()
          this.refreshAll()
        } finally {
          this.manualBindLoading = false
        }
      })
    },
    async fetchSummary() {
      this.loadingSummary = true
      try {
        const res = await getAdminPromotionSummary()
        this.summary = res.data || { relation_count: 0, reward_count: 0, reward_amount_total: 0 }
      } finally { this.loadingSummary = false }
    },
    agentIdValue(value) { return value === '' || value === undefined || value === null ? undefined : Number(value) },
    async fetchRelations() {
      this.loadingRelations = true
      try {
        const res = await listAdminPromotionRelations({ page: this.relationPagination.current, page_size: this.relationPagination.pageSize, keyword: this.relationFilters.keyword || undefined, site_scope: this.relationFilters.site_scope || undefined, has_recharged: this.relationFilters.has_recharged || undefined, agent_id: this.agentIdValue(this.relationFilters.agent_id) })
        const data = res.data || {}
        this.relations = data.list || []
        this.relationPagination.total = data.total || 0
      } finally { this.loadingRelations = false }
    },
    async fetchRewards() {
      this.loadingRewards = true
      try {
        const res = await listAdminPromotionRewards({ page: this.rewardPagination.current, page_size: this.rewardPagination.pageSize, keyword: this.rewardFilters.keyword || undefined, reward_asset_type: this.rewardFilters.reward_asset_type || undefined, recharge_type: this.rewardFilters.recharge_type || undefined, agent_id: this.agentIdValue(this.rewardFilters.agent_id) })
        const data = res.data || {}
        this.rewards = data.list || []
        this.rewardPagination.total = data.total || 0
      } finally { this.loadingRewards = false }
    },
    handleRelationSearch() { this.relationPagination.current = 1; this.fetchRelations() },
    handleRewardSearch() { this.rewardPagination.current = 1; this.fetchRewards() },
    handleRelationTableChange(p) { this.relationPagination.current = p.current; this.relationPagination.pageSize = p.pageSize; this.fetchRelations() },
    handleRewardTableChange(p) { this.rewardPagination.current = p.current; this.rewardPagination.pageSize = p.pageSize; this.fetchRewards() },
    formatTime(value) { return value ? formatBeijingTime(value, 'YYYY-MM-DD HH:mm:ss') : '-' },
    formatMoney(value) { return Number(value || 0).toFixed(2) },
    formatUsd(value) { return Number(value || 0).toFixed(4) },
    formatCredits(value) { const num = Number(value || 0); return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/\.0+$/, '').replace(/(\.\d*?)0+$/, '$1') },
    assetText(value) { return value === 'image_credit' ? '图片积分' : '余额' },
    rewardText(record) { return record.reward_asset_type === 'image_credit' ? this.formatCredits(record.reward_amount) : `$ ${this.formatUsd(record.reward_amount)}` }
  }
}
</script>

<style lang="less" scoped>
.promotion-manage-page {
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

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.summary-item {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6px;
  min-height: 98px;
  padding: 16px 18px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: var(--ios-radius-card, 18px);
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.summary-item span {
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12.5px;
  font-weight: 500;
}

.summary-item strong {
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.summary-item:last-child strong {
  color: var(--ios-blue, #007aff);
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

.filter-keyword {
  width: 280px;
  max-width: 100%;
}

.filter-select {
  width: 136px;
  max-width: 100%;
}

.filter-agent {
  width: 150px;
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

.promotion-manage-page /deep/ .ant-table-tbody > tr > td {
  font-variant-numeric: tabular-nums;
}

@media (max-width: 768px) {
  .page-header {
    align-items: flex-start;
  }

  .page-header h2 {
    font-size: 20px;
  }

  .header-refresh-btn {
    align-self: flex-start;
  }

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  .summary-item {
    min-height: 88px;
    padding: 13px 14px;
    border-radius: 16px;
  }

  .summary-item:last-child {
    grid-column: 1 / -1;
  }

  .summary-item strong {
    font-size: 20px;
  }

  .table-card {
    border-radius: 16px;
  }

  .filter-keyword,
  .filter-select,
  .filter-agent,
  .filter-action {
    width: 100%;
    flex: 1 1 100%;
  }
}
</style>
