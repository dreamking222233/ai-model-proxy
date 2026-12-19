<template>
  <div class="recharge-page">
    <div v-if="!siteConfigLoaded" class="recharge-disabled">
      <a-card class="premium-card disabled-card" :bordered="false">
        <a-spin size="large" />
      </a-card>
    </div>
    <template v-else>
      <!-- 顶部视图切换条（站点开启在线充值时支持在「在线充值」与「资产来源」间一键切换） -->
      <div v-if="onlineRechargeEnabled" class="page-mode-bar">
        <div class="page-mode-heading">
          <span class="page-mode-title">充值与资产</span>
          <span class="page-mode-desc">
            {{ activePageTab === 'assets' ? '查看余额与图片积分的全部入账及变动明细' : '在线购买余额、图片积分或订阅套餐' }}
          </span>
        </div>
        <div class="ios-page-segmented" role="tablist" aria-label="充值与资产视图切换">
          <button
            type="button"
            role="tab"
            class="seg-item"
            :class="{ active: activePageTab === 'recharge' }"
            :aria-selected="activePageTab === 'recharge'"
            @click="switchPageTab('recharge')"
          >
            <a-icon type="wallet" />
            <span>在线充值</span>
          </button>
          <button
            type="button"
            role="tab"
            class="seg-item"
            :class="{ active: activePageTab === 'assets' }"
            :aria-selected="activePageTab === 'assets'"
            @click="switchPageTab('assets')"
          >
            <a-icon type="profile" />
            <span>资产来源</span>
          </button>
        </div>
      </div>

      <!-- 站点未开启在线充值时，直接展示完整资产来源记录 -->
      <div v-if="!onlineRechargeEnabled" class="asset-only-wrap">
        <a-alert
          type="info"
          show-icon
          class="recharge-closed-alert"
          message="当前站点未开启在线充值，下方为您展示当前账户资产与全部入账来源明细。"
        />
        <AssetSource />
      </div>

      <!-- 资产来源面板（开启在线充值时的第二 Tab，按需挂载） -->
      <div v-if="onlineRechargeEnabled && assetsMounted" v-show="activePageTab === 'assets'" class="asset-tab-panel">
        <AssetSource />
      </div>

      <div v-if="onlineRechargeEnabled" v-show="activePageTab === 'recharge'">
    <div class="recharge-hero">
      <div class="hero-content">
        <div class="hero-text">
          <h1>在线充值</h1>
          <p>
            {{ siteName }} 当前支持余额、图片积分{{ subscriptionOnlineRechargeEnabled ? '和套餐在线购买' : '' }}，支付成功后会自动到账。
          </p>
          <div class="ratio-simple">
            <span class="ratio-text">{{ currentRateText }}</span>
          </div>
        </div>
        <div class="hero-cards">
          <div class="glass-card balance-card">
            <div class="card-icon"><a-icon type="wallet" /></div>
            <div class="card-info">
              <span class="card-label">当前余额</span>
              <div class="card-value">
                <small>$</small>
                <span>{{ formatUsd(userBalance) }}</span>
              </div>
            </div>
          </div>
          <div class="glass-card image-card">
            <div class="card-icon image"><a-icon type="picture" /></div>
            <div class="card-info">
              <span class="card-label">图片积分</span>
              <div class="card-value">
                <span>{{ formatCredits(imageCreditBalance) }}</span>
                <small>积分</small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="recharge-grid">
      <div class="main-panel">
        <a-card class="premium-card" :bordered="false">
          <div class="panel-head">
            <div class="title-group">
              <h3>选择充值方式</h3>
              <p>即时到账 • 安全支付 • 无需激活码</p>
            </div>
          </div>

          <!-- 支付大类模式切换 -->
          <div class="pay-mode-switch">
            <div class="mode-tab" :class="{ active: activePayMode === 'volume' }" @click="changePayMode('volume')">
              <a-icon type="database" class="mode-icon" />
              <div class="mode-info">
                <span class="mode-title">按量付费</span>
                <span class="mode-desc">充值余额或图片积分，随充随用</span>
              </div>
            </div>
            <div
              v-if="subscriptionOnlineRechargeEnabled"
              class="mode-tab"
              :class="{ active: activePayMode === 'package' }"
              @click="changePayMode('package')"
            >
              <a-icon type="crown" class="mode-icon" />
              <div class="mode-info">
                <span class="mode-title">套餐付费</span>
                <span class="mode-desc">购买订阅套餐，立享超值优惠</span>
              </div>
            </div>
          </div>

          <!-- 统一的内容承载区，设置统一的最小高度 -->
          <div class="recharge-content-wrapper">
            <div v-if="activePayMode === 'volume'" class="volume-content-panel">
              <!-- 按量付费二级细类切换 -->
              <transition name="fade">
                <div class="volume-sub-switch">
                  <div class="sub-type-card" :class="{ active: form.recharge_type === 'balance' }" @click="selectRechargeType('balance')">
                    <div class="sub-icon-box">
                      <a-icon type="wallet" />
                    </div>
                    <div class="sub-info">
                      <strong>余额充值</strong>
                      <span>1人民币 = {{ formatRate(balanceRechargeRate) }}美刀</span>
                    </div>
                  </div>
                  <div class="sub-type-card" :class="{ active: form.recharge_type === 'image_credit' }" @click="selectRechargeType('image_credit')">
                    <div class="sub-icon-box">
                      <a-icon type="picture" />
                    </div>
                    <div class="sub-info">
                      <strong>图片积分充值</strong>
                      <span>1人民币 = {{ formatRate(imageCreditRechargeRate) }}积分</span>
                    </div>
                  </div>
                </div>
              </transition>

              <!-- 快捷包网格 -->
              <div class="pricing-grid">
                <div
                  v-for="(item, index) in pricingPackages"
                  :key="index"
                  class="pricing-card"
                  :class="{ active: Number(form.amount_cny) === item.amount, popular: item.popular }"
                  @click="selectAmount(item.amount)"
                >
                  <div v-if="item.popular" class="popular-badge">最受欢迎</div>
                  <div class="pkg-price">
                    <span class="currency">￥</span>
                    <span class="amount">{{ item.amount }}</span>
                  </div>
                  <div class="pkg-value">到账 {{ estimateAmountText(item.amount) }}</div>
                  <div class="pkg-action">
                    <div class="select-btn">{{ Number(form.amount_cny) === item.amount ? '已选择' : '点击选择' }}</div>
                  </div>
                </div>
              </div>

              <!-- 自定义金额 -->
              <div class="custom-section">
                <div class="section-title">或输入自定义金额</div>
                <div class="custom-input-wrapper">
                  <div class="input-container">
                    <span class="prefix">￥</span>
                    <a-input-number
                      v-model="form.amount_cny"
                      :min="1"
                      :step="0.01"
                      :precision="2"
                      placeholder="0.00"
                      class="custom-input"
                    />
                  </div>
                  <div class="conversion-arrow">
                    <a-icon type="arrow-right" />
                  </div>
                  <div class="result-display">
                    <span class="label">到账</span>
                    <span class="value">{{ estimatedAmountText }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 套餐付费面板 -->
            <div v-else class="package-content-panel">
              <div class="subscription-grid">
                <div
                  v-for="plan in subscriptionPlans"
                  :key="plan.id"
                  class="subscription-card"
                  :class="{ active: Number(form.subscription_plan_id) === Number(plan.id) }"
                  @click="selectSubscriptionPlan(plan)"
                >
                  <div class="subscription-card-head">
                    <a-tag :color="plan.plan_kind === 'daily_quota' ? 'blue' : 'purple'">
                      {{ plan.plan_kind === 'daily_quota' ? '每日限额' : '无限额度' }}
                    </a-tag>
                    <strong>￥{{ formatMoney(plan.sale_price_cny) }}</strong>
                  </div>
                  <div class="subscription-name">{{ plan.plan_name }}</div>
                  <div class="subscription-meta">
                    <span>{{ plan.duration_days }} 天</span>
                    <span>{{ formatPlanQuota(plan) }}</span>
                  </div>
                  <div class="subscription-select">{{ Number(form.subscription_plan_id) === Number(plan.id) ? '已选择' : '点击选择' }}</div>
                </div>
                <a-empty v-if="!subscriptionPlansLoading && !subscriptionPlans.length" description="暂无可在线购买的套餐" />
                <a-spin v-if="subscriptionPlansLoading" />
              </div>
            </div>
          </div>

          <div class="pay-actions">
            <div class="pay-methods">
              <div class="method-item" :class="{ active: form.payment_channel === 'alipay' }" @click="selectPaymentChannel('alipay')">
                <a-icon type="alipay-circle" class="alipay-icon" />
                <span>支付宝支付</span>
                <div class="check-mark"><a-icon type="check" /></div>
              </div>
              <div class="method-item" :class="{ active: form.payment_channel === 'wechat' }" @click="selectPaymentChannel('wechat')">
                <a-icon type="wechat" class="wechat-icon" />
                <span>微信支付</span>
                <div class="check-mark"><a-icon type="check" /></div>
              </div>
            </div>

            <div class="button-group">
              <a-button type="primary" size="large" class="submit-btn" :loading="creating" @click="submitRecharge">
                <a-icon :type="form.payment_channel === 'wechat' ? 'qrcode' : 'rocket'" />
                立即支付
              </a-button>
              <a-button
                v-if="currentOrder.order_no && currentOrder.status !== 'paid'"
                size="large"
                class="sync-btn"
                :loading="syncing"
                @click="syncCurrentOrder"
              >
                <a-icon type="reload" /> 刷新状态
              </a-button>
            </div>
          </div>

          <transition name="fade">
            <div v-if="currentOrder.order_no" class="order-alert-wrapper">
              <div class="order-alert" :class="currentOrder.status">
                <div class="alert-icon">
                  <a-icon :type="currentOrder.status === 'paid' ? 'check-circle' : 'clock-circle'" />
                </div>
                <div class="alert-content">
                  <div class="alert-title">当前订单：{{ currentOrder.order_no }}</div>
                  <div class="alert-desc">
                    渠道：<span class="status-text">{{ paymentChannelText(currentOrder.payment_channel) }}</span> |
                    状态：<span class="status-text">{{ statusText(currentOrder.status) }}</span> |
                    类型：<span class="status-text">{{ rechargeTypeText(currentOrder.recharge_type) }}</span> |
                    金额：<span class="amount-text">￥{{ formatMoney(currentOrder.amount_cny) }}</span>
                  </div>
                </div>
                <a-button v-if="currentOrder.status !== 'paid'" type="link" @click="syncCurrentOrder" :loading="syncing">
                  同步结果
                </a-button>
              </div>
            </div>
          </transition>
        </a-card>
      </div>

      <div class="side-panel">
        <a-card class="premium-card info-card" :bordered="false">
          <div class="panel-head">
            <h3>支付说明</h3>
          </div>
          <div class="guide-steps">
            <div v-for="(step, idx) in guideSteps" :key="idx" class="step-item">
              <div class="step-num">{{ idx + 1 }}</div>
              <div class="step-text">{{ step }}</div>
            </div>
          </div>
          <div class="arrival-reminder">
            <div class="reminder-head">
              <a-icon type="exclamation-circle" />
              <span>支付后未到账</span>
            </div>
            <p>请先点击同步结果；仍未到账时，请联系当前站点客服处理。</p>
            <div class="reminder-contact">
              <span><a-icon type="wechat" /> {{ supportWechat }}</span>
              <span><a-icon type="qq" /> {{ supportQq }}</span>
            </div>
          </div>
          <div class="support-section">
            <div class="support-item">
              <div class="s-icon wechat"><a-icon type="wechat" /></div>
              <div class="s-info">
                <div class="s-label">微信充值</div>
                <div class="s-val">{{ supportWechat }}</div>
              </div>
            </div>
            <div class="support-item">
              <div class="s-icon qq"><a-icon type="qq" /></div>
              <div class="s-info">
                <div class="s-label">QQ 咨询</div>
                <div class="s-val">{{ supportQq }}</div>
              </div>
            </div>
          </div>

        </a-card>
      </div>
    </div>

    <a-card class="premium-card table-card" :bordered="false">
      <div class="panel-head">
        <div class="title-group">
          <h3>充值记录</h3>
          <p>查看您的历史支付订单及状态</p>
        </div>
        <a-button shape="circle" icon="reload" @click="fetchOrders" :loading="loading" />
      </div>
      <a-table
        :columns="columns"
        :data-source="orders"
        :loading="loading"
        :pagination="pagination"
        :scroll="{ x: 1200 }"
        row-key="order_no"
        class="premium-table"
        @change="handleTableChange"
      >
        <template slot="amount" slot-scope="text, record">
          <div class="money-cell">
            <span class="cny">￥{{ formatMoney(record.amount_cny) }}</span>
            <span class="usd">→ {{ orderCreditText(record) }}</span>
          </div>
        </template>
        <template slot="rechargeType" slot-scope="text">
          <a-tag :color="text === 'subscription' ? 'purple' : (text === 'image_credit' ? 'cyan' : 'blue')">{{ rechargeTypeText(text) }}</a-tag>
        </template>
        <template slot="status" slot-scope="text">
          <div class="status-badge" :class="text">
            <span class="dot"></span>
            {{ statusText(text) }}
          </div>
        </template>
        <template slot="channel" slot-scope="text">
          <span>{{ paymentChannelText(text) }}</span>
        </template>
        <template slot="time" slot-scope="text">
          <span class="time-text">{{ formatTime(text) }}</span>
        </template>
        <template slot="action" slot-scope="text, record">
          <a-space>
            <a-tooltip title="设为当前处理订单">
              <a-button type="link" icon="pushpin" size="small" @click="setCurrentOrder(record)" />
            </a-tooltip>
            <a-button
              type="link"
              size="small"
              icon="sync"
              @click="syncOrder(record)"
              :disabled="record.status === 'paid'"
            >同步</a-button>
          </a-space>
        </template>
      </a-table>
    </a-card>

    <a-modal
      :visible="wechatModalVisible"
      :footer="null"
      :maskClosable="false"
      wrapClassName="premium-wechat-modal"
      @cancel="closeWechatModal"
    >
      <template slot="title">
        <div class="wechat-modal-title">
          <a-icon type="wechat" class="wechat-title-icon" />
          <span>微信安全支付</span>
        </div>
      </template>
      <div class="wechat-pay-modal">
        <div class="wechat-amount-display">
          <span class="currency">￥</span>
          <span class="amount">{{ formatMoney(currentOrder.amount_cny) }}</span>
        </div>

        <div class="wechat-order-meta">
          <div class="meta-item">
            <span class="label">订单号</span>
            <span class="value">{{ currentOrder.order_no || '-' }}</span>
          </div>
          <div class="meta-divider"></div>
          <div class="meta-item">
            <span class="label">预计到账</span>
            <span class="value success-text">{{ orderCreditText(currentOrder) }}</span>
          </div>
        </div>

        <div v-if="wechatQrImageUrl" class="wechat-qr-box-wrapper">
          <div class="wechat-qr-box">
            <img :src="wechatQrImageUrl" alt="微信支付二维码" class="wechat-qr-image" />
            <div class="qr-scan-line"></div>
            <!-- 四角定位装饰线，增加科技感与扫码氛围 -->
            <div class="qr-corner top-left"></div>
            <div class="qr-corner top-right"></div>
            <div class="qr-corner bottom-left"></div>
            <div class="qr-corner bottom-right"></div>
          </div>
        </div>
        <div v-else class="wechat-qr-placeholder">
          <a-spin size="large" />
        </div>

        <div class="wechat-pay-tip-container">
          <p class="wechat-pay-tip">
            <a-icon type="scan" class="tip-icon" />
            请使用微信“扫一扫”完成支付
          </p>
          <div v-if="currentOrder.status !== 'paid'" class="wechat-status-indicator">
            <span class="status-pulse"></span>
            <span class="status-text">系统正在自动确认支付结果 ({{ autoSyncRemaining }}s)</span>
          </div>
        </div>

        <div class="wechat-pay-actions">
          <a-button class="btn-cancel" @click="closeWechatModal">稍后支付</a-button>
          <a-button type="primary" class="btn-check-status" :loading="syncing" @click="syncCurrentOrder">
            <a-icon type="sync" :spin="syncing" /> 检查支付状态
          </a-button>
        </div>
      </div>
    </a-modal>
      </div>
    </template>
  </div>
</template>

<script>
import {
  createUserRechargeOrder,
  getUserRechargeOrder,
  listUserRechargeOrders,
  listUserSubscriptionPlans,
  syncUserRechargeOrder
} from '@/api/payment'
import { getSiteConfig, getBalance } from '@/api/user'
import { formatBeijingTime } from '@/utils'
import AssetSource from '@/views/user/AssetSource.vue'

export default {
  name: 'Recharge',
  components: {
    AssetSource
  },
  data() {
    return {
      activePageTab: 'recharge',
      assetsMounted: false,
      creating: false,
      syncing: false,
      loading: false,
      siteConfigLoaded: false,
      autoSyncTimer: null,
      autoSyncRemaining: 0,
      userBalance: 0,
      imageCreditBalance: 0,
      subscriptionSummary: {},
      subscriptionPlans: [],
      subscriptionPlansLoading: false,
      pricingPackages: [
        { amount: 10, popular: false },
        { amount: 20, popular: false },
        { amount: 50, popular: true },
        { amount: 100, popular: false },
        { amount: 200, popular: false },
        { amount: 500, popular: false }
      ],
      quickAmounts: [10, 20, 50, 100, 200, 500],
      activePayMode: 'volume',
      form: {
        amount_cny: 10,
        payment_channel: 'alipay',
        recharge_type: 'balance',
        subscription_plan_id: null
      },

      currentOrder: {},
      wechatModalVisible: false,
      orders: [],
      siteConfig: {},
      guideSteps: [
        '支付宝会跳转到新窗口完成支付，微信会展示扫码二维码。',
        '支付结果以后端通知为准，页面会自动轮询同步。',
        '订单成功后，余额或图片积分会自动增加。',
        '若页面未及时更新，可手动刷新当前订单状态。'
      ],
      pagination: {
        current: 1,
        pageSize: 10,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      columns: [
        { title: '订单号', dataIndex: 'order_no', key: 'order_no', width: 220 },
        { title: '支付平台', dataIndex: 'payment_channel', key: 'payment_channel', width: 120, scopedSlots: { customRender: 'channel' } },
        { title: '充值类型', dataIndex: 'recharge_type', key: 'recharge_type', width: 120, scopedSlots: { customRender: 'rechargeType' } },
        { title: '充值金额', key: 'amount', width: 180, scopedSlots: { customRender: 'amount' } },
        { title: '站点归属', dataIndex: 'site_scope', key: 'site_scope', width: 120 },
        { title: '订单状态', dataIndex: 'status', key: 'status', width: 120, scopedSlots: { customRender: 'status' } },
        { title: '支付成功时间', dataIndex: 'paid_at', key: 'paid_at', width: 170, scopedSlots: { customRender: 'time' } },
        { title: '操作', key: 'action', width: 150, scopedSlots: { customRender: 'action' } }
      ]
    }
  },
  computed: {
    estimatedUsd() {
      return this.formatUsd((Number(this.form.amount_cny || 0) || 0) * this.balanceRechargeRate)
    },
    estimatedCredits() {
      return this.formatCredits((Number(this.form.amount_cny || 0) || 0) * this.imageCreditRechargeRate)
    },
    estimatedAmountText() {
      if (this.form.recharge_type === 'subscription') {
        const plan = this.selectedSubscriptionPlan
        return plan ? `${plan.plan_name} / ${plan.duration_days} 天` : '请选择套餐'
      }
      if (this.form.recharge_type === 'image_credit') {
        return `${this.estimatedCredits} 积分`
      }
      return `$${this.estimatedUsd}`
    },
    currentRateText() {
      if (this.form.recharge_type === 'subscription') {
        return this.hasActiveSubscription
          ? '已有套餐时继续购买会覆盖当前套餐'
          : '当前没有套餐，购买后立即生效'
      }
      return this.form.recharge_type === 'image_credit'
        ? `1人民币 = ${this.formatRate(this.imageCreditRechargeRate)}图片积分`
        : `1人民币 = ${this.formatRate(this.balanceRechargeRate)}美刀`
    },
    selectedSubscriptionPlan() {
      return this.subscriptionPlans.find(item => Number(item.id) === Number(this.form.subscription_plan_id)) || null
    },
    wechatQrImageUrl() {
      const codeUrl = this.currentOrder.wechat_code_url || this.currentOrder.code_url
      if (!codeUrl) {
        return ''
      }
      return `https://api.qrserver.com/v1/create-qr-code/?size=240x240&data=${encodeURIComponent(codeUrl)}`
    },
    siteName() {
      return this.siteConfig.site_name || '当前站点'
    },
    siteScope() {
      return this.siteConfig.site_scope || 'platform'
    },
    onlineRechargeEnabled() {
      return Boolean(this.siteConfig.online_recharge_enabled)
    },
    subscriptionOnlineRechargeEnabled() {
      return Boolean(this.siteConfig.subscription_online_recharge_enabled)
    },
    balanceRechargeRate() {
      const rate = Number(this.siteConfig.balance_recharge_rate)
      return Number.isFinite(rate) && rate > 0 ? rate : 0
    },
    imageCreditRechargeRate() {
      const rate = Number(this.siteConfig.image_credit_recharge_rate)
      return Number.isFinite(rate) && rate > 0 ? rate : 0
    },
    supportWechat() {
      return this.siteConfig.support_wechat || '-'
    },
    supportQq() {
      return this.siteConfig.support_qq || '-'
    },
    hasActiveSubscription() {
      const summary = this.subscriptionSummary || {}
      return Boolean(summary.subscription_type && summary.subscription_type !== 'balance' && summary.end_time)
    },
    activeSubscriptionLabel() {
      const summary = this.subscriptionSummary || {}
      const planName = summary.plan_name || '当前套餐'
      const endTime = summary.end_time ? this.formatTime(summary.end_time) : ''
      return endTime ? `${planName}（有效期至 ${endTime}）` : planName
    }
  },
  watch: {
    '$route.query.tab'() {
      this.syncPageTabFromRoute()
    }
  },
  async mounted() {
    this.syncPageTabFromRoute()
    await this.fetchSiteConfig()
    if (!this.onlineRechargeEnabled) {
      this.activePageTab = 'assets'
      this.assetsMounted = true
      return
    }
    if (!this.subscriptionOnlineRechargeEnabled && this.form.recharge_type === 'subscription') {
      this.form.recharge_type = 'balance'
      this.activePayMode = 'volume'
    }
    await Promise.all([this.fetchOrders(), this.fetchBalance(), this.fetchSubscriptionPlans()])
    if (this.form.recharge_type === 'subscription') {
      this.activePayMode = 'package'
    } else {
      this.activePayMode = 'volume'
    }
    if (this.$route.query.order_no) {
      this.currentOrder = { order_no: this.$route.query.order_no, status: this.$route.query.trade_status || 'pending' }
      await this.fetchCurrentOrder()
      this.startAutoSyncPolling()
    }
  },
  beforeDestroy() {
    this.stopAutoSyncPolling()
  },
  methods: {
    syncPageTabFromRoute() {
      const query = (this.$route && this.$route.query) || {}
      // 存在支付回调单号时优先停留在线充值页，否则按 tab 参数切换
      const next = query.order_no ? 'recharge' : (query.tab === 'assets' ? 'assets' : 'recharge')
      this.activePageTab = next
      if (next === 'assets') {
        this.assetsMounted = true
      }
    },
    switchPageTab(tab) {
      const next = tab === 'assets' ? 'assets' : 'recharge'
      if (this.activePageTab === next) return
      this.activePageTab = next
      if (next === 'assets') {
        this.assetsMounted = true
      }
      const currentTab = this.$route && this.$route.query ? this.$route.query.tab : undefined
      if (currentTab !== next) {
        this.$router.replace({
          path: '/user/recharge',
          query: { ...(this.$route.query || {}), tab: next }
        }).catch(() => {})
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
    },
    formatRate(value) {
      const number = Number(value || 0)
      return Number.isFinite(number) ? number.toFixed(6).replace(/\.?0+$/, '') : '-'
    },
    formatNumber(value) {
      return Number(value || 0).toLocaleString('zh-CN')
    },
    formatPlanQuota(plan) {
      const metric = plan.resolved_quota_metric || plan.quota_metric
      const value = plan.resolved_quota_value !== undefined && plan.resolved_quota_value !== null
        ? plan.resolved_quota_value
        : plan.quota_value
      if (metric === 'cost_usd') {
        return `$${Number(value || 0).toFixed(2)}/天`
      }
      return `${this.formatNumber(value)} Token/天`
    },
    estimateAmountText(amount) {
      if (this.form.recharge_type === 'image_credit') {
        return `${this.formatCredits(Number(amount || 0) * this.imageCreditRechargeRate)} 积分`
      }
      return `$${this.formatUsd(Number(amount || 0) * this.balanceRechargeRate)}`
    },
    orderCreditText(record) {
      if ((record && record.recharge_type) === 'subscription') {
        return `${record.plan_name_snapshot || '套餐'} / ${record.duration_days_snapshot || 0} 天`
      }
      if ((record && record.recharge_type) === 'image_credit') {
        return `${this.formatCredits(record.credited_image_credits)} 积分`
      }
      return `$${this.formatUsd(record && record.credited_usd)}`
    },
    rechargeTypeText(type) {
      const map = {
        balance: '余额',
        image_credit: '图片积分',
        subscription: '套餐'
      }
      return map[type || 'balance'] || type || '-'
    },
    paymentChannelText(channel) {
      const map = {
        alipay: '支付宝',
        wechat: '微信支付'
      }
      return map[channel] || channel || '-'
    },
    statusText(status) {
      const map = {
        pending: '待支付',
        paid: '已支付',
        closed: '已关闭',
        failed: '失败'
      }
      return map[status] || status || '-'
    },
    statusColor(status) {
      const map = {
        pending: 'orange',
        paid: 'green',
        closed: 'default',
        failed: 'red'
      }
      return map[status] || 'blue'
    },
    selectAmount(amount) {
      this.form.amount_cny = amount
    },
    selectPaymentChannel(channel) {
      this.form.payment_channel = channel
    },
    selectRechargeType(type) {
      if (type === 'subscription' && !this.subscriptionOnlineRechargeEnabled) {
        this.$message.warning('当前站点未开启套餐在线充值')
        return
      }
      this.form.recharge_type = type
      if (type === 'subscription') {
        this.activePayMode = 'package'
        if (!this.form.subscription_plan_id && this.subscriptionPlans.length) {
          this.form.subscription_plan_id = this.subscriptionPlans[0].id
        }
      } else {
        this.activePayMode = 'volume'
      }
    },
    changePayMode(mode) {
      if (mode === 'package' && !this.subscriptionOnlineRechargeEnabled) {
        this.$message.warning('当前站点未开启套餐在线充值')
        return
      }
      this.activePayMode = mode
      if (mode === 'package') {
        this.form.recharge_type = 'subscription'
        if (!this.form.subscription_plan_id && this.subscriptionPlans.length) {
          this.form.subscription_plan_id = this.subscriptionPlans[0].id
        }
      } else {
        this.form.recharge_type = 'balance'
      }
    },
    selectSubscriptionPlan(plan) {
      this.form.subscription_plan_id = plan.id
    },
    async fetchBalance() {
      try {
        const res = await getBalance()
        this.userBalance = res.data?.balance || 0
        this.imageCreditBalance = res.data?.image_credit_balance || 0
        this.subscriptionSummary = res.data?.subscription_summary || {}
      } catch (e) {
        console.error('Fetch balance failed', e)
      }
    },
    async fetchSiteConfig() {
      try {
        const res = await getSiteConfig()
        this.siteConfig = res.data || {}
      } finally {
        this.siteConfigLoaded = true
      }
    },
    async fetchOrders() {
      this.loading = true
      try {
        const res = await listUserRechargeOrders({
          page: this.pagination.current,
          page_size: this.pagination.pageSize
        })
        const data = res.data || {}
        this.orders = data.list || []
        this.pagination.total = data.total || 0
      } finally {
        this.loading = false
      }
    },
    async fetchSubscriptionPlans() {
      if (!this.subscriptionOnlineRechargeEnabled) {
        this.subscriptionPlans = []
        this.form.subscription_plan_id = null
        return
      }
      this.subscriptionPlansLoading = true
      try {
        const res = await listUserSubscriptionPlans()
        const data = res.data || {}
        this.subscriptionPlans = data.list || []
        if (!this.form.subscription_plan_id && this.subscriptionPlans.length) {
          this.form.subscription_plan_id = this.subscriptionPlans[0].id
        }
      } finally {
        this.subscriptionPlansLoading = false
      }
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchOrders()
    },
    async fetchCurrentOrder() {
      if (!this.currentOrder.order_no) {
        return null
      }
      const res = await getUserRechargeOrder(this.currentOrder.order_no)
      this.currentOrder = res.data || this.currentOrder
      if (['paid', 'closed', 'failed'].includes(this.currentOrder.status)) {
        this.stopAutoSyncPolling()
        this.wechatModalVisible = false
        if (this.currentOrder.status === 'paid') {
          this.fetchBalance()
          this.fetchOrders()
        }
      }
      return this.currentOrder
    },
    async submitRecharge() {
      if (!this.onlineRechargeEnabled) {
        this.$message.warning('当前站点未开启在线充值')
        return
      }
      if (this.form.recharge_type === 'subscription' && !this.subscriptionOnlineRechargeEnabled) {
        this.$message.warning('当前站点未开启套餐在线充值')
        return
      }
      const amount = Number(this.form.amount_cny || 0)
      if (this.form.recharge_type === 'subscription' && !this.form.subscription_plan_id) {
        this.$message.warning('请选择要购买的套餐')
        return
      }
      if (this.form.recharge_type !== 'subscription' && amount < 1) {
        this.$message.warning('充值金额最低为 1 元')
        return
      }
      if (this.form.recharge_type === 'subscription' && this.hasActiveSubscription) {
        try {
          await this.$confirm({
            title: '当前周期内已有套餐',
            content: `当前周期内已有套餐「${this.activeSubscriptionLabel}」。如果继续购买会覆盖该套餐，请慎重选择！`,
            okText: '确认覆盖并支付',
            cancelText: '取消',
            okType: 'danger'
          })
        } catch (e) {
          return
        }
      }
      this.creating = true
      try {
        const payloadData = {
          payment_channel: this.form.payment_channel,
          recharge_type: this.form.recharge_type
        }
        if (this.form.recharge_type === 'subscription') {
          payloadData.subscription_plan_id = this.form.subscription_plan_id
          payloadData.subscription_activation_mode = 'override'
        } else {
          payloadData.amount_cny = amount
        }
        const res = await createUserRechargeOrder(payloadData)
        const payload = res.data || {}
        this.currentOrder = payload.order || {}
        await this.fetchOrders()
        if (payload.pay_url) {
          window.open(payload.pay_url, '_blank')
          this.wechatModalVisible = false
          this.$message.success('支付订单已创建，请在新窗口完成支付')
          this.startAutoSyncPolling()
          return
        }
        if (payload.wechat_code_url || this.currentOrder.wechat_code_url) {
          this.currentOrder = { ...this.currentOrder, wechat_code_url: payload.wechat_code_url || this.currentOrder.wechat_code_url }
          this.wechatModalVisible = true
          this.$message.success('微信支付二维码已生成，请扫码完成支付')
          this.startAutoSyncPolling()
          return
        }
        this.$message.success('支付订单已创建')
      } finally {
        this.creating = false
      }
    },
    stopAutoSyncPolling() {
      if (this.autoSyncTimer) {
        clearTimeout(this.autoSyncTimer)
        this.autoSyncTimer = null
      }
      this.autoSyncRemaining = 0
    },
    startAutoSyncPolling() {
      this.stopAutoSyncPolling()
      if (!this.currentOrder.order_no || ['paid', 'closed', 'failed'].includes(this.currentOrder.status)) {
        return
      }
      this.autoSyncRemaining = 120
      this.scheduleNextAutoSync()
    },
    scheduleNextAutoSync() {
      if (this.autoSyncRemaining <= 0 || !this.currentOrder.order_no || ['paid', 'closed', 'failed'].includes(this.currentOrder.status)) {
        this.stopAutoSyncPolling()
        return
      }
      this.autoSyncTimer = setTimeout(async () => {
        this.autoSyncRemaining -= 1
        try {
          await this.syncCurrentOrder({ silent: true, preferLocalOnFailure: true })
          if (['paid', 'closed', 'failed'].includes(this.currentOrder.status)) {
            return
          }
        } catch (e) {
          console.error('Auto refresh current order failed', e)
        }
        if (!['paid', 'closed', 'failed'].includes(this.currentOrder.status)) {
          this.scheduleNextAutoSync()
        } else {
          this.stopAutoSyncPolling()
        }
      }, 3000)
    },
    async syncCurrentOrder(options = {}) {
      const { silent = false, preferLocalOnFailure = false } = options
      if (!this.currentOrder.order_no) {
        if (!silent) {
          this.$message.warning('当前没有待同步的订单')
        }
        return
      }
      this.syncing = true
      try {
        const res = await syncUserRechargeOrder(this.currentOrder.order_no)
        this.currentOrder = res.data || this.currentOrder
        if (this.currentOrder.status === 'paid') {
          if (!silent) {
            const actionText = this.currentOrder.recharge_type === 'subscription' ? '套餐已开通' : `${this.rechargeTypeText(this.currentOrder.recharge_type)}已到账`
            this.$message.success(`支付成功，${actionText}`)
          }
          this.stopAutoSyncPolling()
          this.wechatModalVisible = false
          this.fetchBalance()
        } else if (!silent) {
          this.$message.info(`当前订单状态：${this.statusText(this.currentOrder.status)}`)
        }
        await this.fetchOrders()
      } catch (e) {
        const normalizedMessage = String(e?.message || '')
        const normalizedCode = String(e?.code || '')
        if (preferLocalOnFailure) {
          try {
            await this.fetchCurrentOrder()
            if (this.currentOrder.status === 'paid') {
              this.stopAutoSyncPolling()
              this.wechatModalVisible = false
              this.fetchBalance()
              await this.fetchOrders()
              return
            }
          } catch (innerError) {
            console.error('Fetch current order failed after sync error', innerError)
          }
        }
        if (normalizedCode === 'INVALID_RECHARGE_AMOUNT' || normalizedMessage.includes('金额必须大于 0')) {
          this.stopAutoSyncPolling()

          return
        }
        if (!silent) {
          this.$message.warning('支付结果确认中，请稍后再试')
        }
      } finally {
        this.syncing = false
      }
    },
    async syncOrder(record) {
      this.currentOrder = record
      if (record.payment_channel === 'wechat' && record.status !== 'paid') {
        this.wechatModalVisible = true
      }
      await this.syncCurrentOrder({ preferLocalOnFailure: true })
    },
    setCurrentOrder(record) {
      this.currentOrder = record
      if (record.payment_channel === 'wechat' && record.status !== 'paid' && record.wechat_code_url) {
        this.wechatModalVisible = true
      }
      this.$message.info(`已切换到订单 ${record.order_no}`)
    },
    closeWechatModal() {
      this.wechatModalVisible = false
    }
  }
}

</script>

<style lang="less" scoped>
.recharge-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 0;
}

.recharge-disabled {
  min-height: 320px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.disabled-card {
  width: 100%;
  max-width: 560px;
  text-align: center;

  /deep/ .ant-card-body {
    padding: 32px 24px;
  }

  h2 {
    font-size: 18px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    margin: 0 0 8px;
  }

  p {
    font-size: 13.5px;
    color: var(--ios-label-tertiary, #6e6e73);
    margin: 0 0 20px;
  }
}

.disabled-icon {
  margin-bottom: 12px;
  font-size: 38px;
  color: var(--ios-orange-dot, #ff9500);
}

/* --- Hero Section (iOS 光学白瓷卡片) --- */
.recharge-hero {
  border-radius: 18px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  padding: 18px 22px;
}

.hero-content {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px 24px;
  flex-wrap: wrap;
}

.hero-text {
  flex: 1 1 260px;
  min-width: 0;

  h1 {
    font-size: 22px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    margin: 0 0 4px;
    letter-spacing: -0.025em;
    line-height: 1.25;
  }

  p {
    font-size: 13px;
    color: var(--ios-label-tertiary, #6e6e73);
    max-width: 520px;
    margin: 0 0 10px;
    line-height: 1.5;
  }
}

.ratio-simple {
  display: inline-flex;
  align-items: center;
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  padding: 4px 10px;
  border-radius: 999px;
}

.ratio-text {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ios-blue, #007aff);
  font-variant-numeric: tabular-nums;
}

.hero-cards {
  display: flex;
  flex-direction: row;
  gap: 12px;
  align-items: stretch;
  flex-wrap: wrap;
}

.glass-card {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 168px;
  padding: 12px 14px;
  background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 14px;
}

.card-icon {
  width: 36px;
  height: 36px;
  flex: 0 0 36px;
  border-radius: 10px;
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  color: var(--ios-blue, #007aff);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 17px;

  &.image {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    color: var(--ios-indigo, #5856d6);
  }
}

.card-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.card-label {
  font-size: 11.5px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-weight: 500;
}

.card-value {
  display: flex;
  align-items: baseline;
  gap: 3px;
  font-variant-numeric: tabular-nums;

  small {
    font-size: 12px;
    font-weight: 600;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  span {
    font-size: 19px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    letter-spacing: -0.02em;
  }
}

/* --- Layout Grid --- */
.recharge-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 296px;
  gap: 16px;
  align-items: start;
}

.main-panel,
.side-panel {
  min-width: 0;
}

.premium-card {
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  padding: 0;
}

.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 8px 12px;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

  .title-group {
    min-width: 0;
  }

  h3 {
    font-size: 16px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    margin: 0;
  }

  p {
    font-size: 12.5px;
    color: var(--ios-label-tertiary, #6e6e73);
    margin: 2px 0 0;
  }
}

/* --- Pay Mode Switcher --- */
.pay-mode-switch {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}

.mode-tab {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 14px;
  background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
  cursor: pointer;
  transition: border-color 0.16s ease, background-color 0.16s ease, box-shadow 0.16s ease;

  &:hover {
    border-color: rgba(0, 122, 255, 0.35);
    background: #ffffff;
  }

  &.active {
    border-color: var(--ios-blue, #007aff);
    background: rgba(0, 122, 255, 0.05);
    box-shadow: 0 0 0 3px var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

    .mode-icon {
      color: #ffffff;
      background: var(--ios-blue, #007aff);
    }

    .mode-title {
      color: var(--ios-blue, #007aff);
    }
  }
}

.mode-icon {
  font-size: 18px;
  color: var(--ios-label-secondary, #48484a);
  width: 38px;
  height: 38px;
  flex: 0 0 38px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  transition: color 0.16s ease, background-color 0.16s ease;
}

.mode-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.mode-title {
  display: block;
  font-size: 14.5px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
}

.mode-desc {
  display: block;
  font-size: 12px;
  color: var(--ios-label-tertiary, #6e6e73);
  line-height: 1.35;
}

/* --- 按量细分充值类型选择器（iOS 分段凹槽） --- */
.volume-sub-switch {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
  margin-bottom: 16px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  padding: 4px;
  border-radius: 12px;
}

.sub-type-card {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 12px;
  border-radius: 9px;
  background: transparent;
  cursor: pointer;
  transition: background-color 0.16s ease, box-shadow 0.16s ease;

  &.active {
    background: #ffffff;
    box-shadow: var(--ios-shadow-thumb);

    .sub-icon-box {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
    }

    &:last-child .sub-icon-box {
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
      color: var(--ios-indigo, #5856d6);
    }

    strong {
      color: var(--ios-blue, #007aff);
    }
  }
}

.sub-icon-box {
  width: 30px;
  height: 30px;
  flex: 0 0 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  background: rgba(118, 118, 128, 0.12);
  color: var(--ios-label-secondary, #48484a);
  font-size: 14px;
  transition: color 0.16s ease, background-color 0.16s ease;
}

.sub-info {
  display: flex;
  flex-direction: column;
  min-width: 0;

  strong {
    font-size: 13px;
    color: var(--ios-label-primary, #1c1c1e);
    font-weight: 600;
  }

  span {
    font-size: 11px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-variant-numeric: tabular-nums;
    word-break: break-word;
  }
}

/* --- Content Wrapper --- */
.recharge-content-wrapper {
  min-height: 300px;
}

/* --- Pricing Cards --- */
.pricing-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}

.pricing-card {
  position: relative;
  min-width: 0;
  padding: 26px 10px 14px;
  background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
  border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 14px;
  cursor: pointer;
  transition: border-color 0.16s ease, background-color 0.16s ease, box-shadow 0.16s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;

  &:hover {
    background: #ffffff;
    border-color: rgba(0, 122, 255, 0.4);
  }

  &.active {
    background: rgba(0, 122, 255, 0.045);
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 0 0 3px var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

    .select-btn {
      background: var(--ios-blue, #007aff);
      color: #ffffff;
    }
  }
}

/* 放在卡片内部顶部居中，彻底消除负 top 裁切隐患且保持各档价格基线对齐 */
.popular-badge {
  position: absolute;
  top: 6px;
  left: 50%;
  transform: translateX(-50%);
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.12));
  color: var(--ios-blue, #007aff);
  padding: 1px 8px;
  border-radius: 999px;
  font-size: 10.5px;
  font-weight: 600;
  line-height: 16px;
  white-space: nowrap;
}

.pkg-price {
  margin-bottom: 2px;
  font-variant-numeric: tabular-nums;

  .currency {
    font-size: 14px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .amount {
    font-size: 24px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    letter-spacing: -0.02em;
  }
}

.pkg-value {
  font-size: 12px;
  font-weight: 500;
  color: var(--ios-blue, #007aff);
  margin-bottom: 10px;
  font-variant-numeric: tabular-nums;
  word-break: break-word;
}

.pkg-action .select-btn {
  padding: 3px 14px;
  border-radius: 999px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-secondary, #48484a);
  font-weight: 600;
  font-size: 11.5px;
  transition: background-color 0.16s ease, color 0.16s ease;
}

/* --- Subscription Cards --- */
.subscription-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.subscription-card {
  min-width: 0;
  padding: 14px;
  border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 14px;
  background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
  cursor: pointer;
  transition: border-color 0.16s ease, background-color 0.16s ease, box-shadow 0.16s ease;

  &:hover {
    border-color: rgba(0, 122, 255, 0.4);
    background: #ffffff;
  }

  &.active {
    border-color: var(--ios-blue, #007aff);
    background: rgba(0, 122, 255, 0.045);
    box-shadow: 0 0 0 3px var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

    .subscription-select {
      background: var(--ios-blue, #007aff);
      color: #ffffff;
    }
  }
}

.subscription-card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 8px;

  strong {
    color: var(--ios-blue, #007aff);
    font-size: 18px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }
}

.subscription-name {
  font-size: 15px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  margin-bottom: 6px;
  word-break: break-word;
}

.subscription-meta {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-height: 38px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12.5px;
  font-variant-numeric: tabular-nums;
}

.subscription-select {
  margin-top: 10px;
  padding: 5px 10px;
  border-radius: 9px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-secondary, #48484a);
  text-align: center;
  font-size: 12px;
  font-weight: 600;
  transition: background-color 0.16s ease, color 0.16s ease;
}

/* --- Custom Amount Section --- */
.custom-section {
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  border-radius: 14px;
  padding: 12px 14px;
  margin-bottom: 16px;
}

.section-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--ios-label-tertiary, #6e6e73);
  margin-bottom: 8px;
}

.custom-input-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.input-container {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  background: #ffffff;
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 10px;
  padding: 0 12px;
  height: 40px;

  .prefix {
    font-size: 15px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    margin-right: 4px;
    flex-shrink: 0;
  }
}

.custom-input {
  flex: 1;
  width: 100%;
  border: none !important;
  box-shadow: none !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  font-variant-numeric: tabular-nums;
  background: transparent !important;
}

.conversion-arrow {
  color: var(--ios-label-quaternary, #8e8e93);
  font-size: 13px;
  flex-shrink: 0;
}

.result-display {
  display: flex;
  align-items: baseline;
  gap: 6px;
  flex-shrink: 0;

  .label {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .value {
    font-size: 17px;
    font-weight: 700;
    color: var(--ios-blue, #007aff);
    font-variant-numeric: tabular-nums;
  }
}

/* --- Pay Actions --- */
.pay-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  padding-top: 14px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.pay-methods {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.method-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 12px;
  background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
  border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 13px;
  color: var(--ios-label-primary, #1c1c1e);
  transition: border-color 0.16s ease, background-color 0.16s ease, color 0.16s ease;

  &:hover {
    border-color: rgba(0, 122, 255, 0.35);
  }

  .check-mark {
    margin-left: 4px;
    width: 17px;
    height: 17px;
    flex: 0 0 17px;
    border-radius: 50%;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.14));
    color: transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 9.5px;
    transition: background-color 0.16s ease, color 0.16s ease;
  }

  &.active {
    border-color: var(--ios-blue, #007aff);
    background: rgba(0, 122, 255, 0.05);
    color: var(--ios-blue, #007aff);

    .check-mark {
      background: var(--ios-blue, #007aff);
      color: #ffffff;
    }
  }
}

.alipay-icon {
  font-size: 18px;
  color: var(--ios-blue, #007aff);
}

.wechat-icon {
  font-size: 18px;
  color: var(--ios-green-dot, #34c759);
}

.button-group {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.submit-btn {
  height: 40px;
  padding: 0 22px;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
}

.sync-btn {
  height: 40px;
  border-radius: 10px;
  font-size: 13px;
}

/* --- Order Alert --- */
.order-alert-wrapper {
  margin-top: 16px;
}

.order-alert {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px 12px;
  padding: 12px 14px;
  border-radius: 14px;
  background: rgba(0, 122, 255, 0.07);
  border: 0.5px solid rgba(0, 122, 255, 0.18);

  &.paid {
    background: rgba(52, 199, 89, 0.08);
    border-color: rgba(52, 199, 89, 0.24);

    .alert-icon {
      color: var(--ios-green, #248a3d);
    }
  }
}

.alert-icon {
  font-size: 20px;
  color: var(--ios-blue, #007aff);
  flex-shrink: 0;
}

.alert-content {
  flex: 1;
  min-width: 180px;
}

.alert-title {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  margin-bottom: 2px;
  word-break: break-all;
  font-variant-numeric: tabular-nums;
}

.alert-desc {
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.5;
  font-variant-numeric: tabular-nums;
}

.status-text {
  font-weight: 600;
  color: var(--ios-blue, #007aff);
}

.amount-text {
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
}

/* --- Side Panel --- */
.info-card {
  height: 100%;
}

.guide-steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.step-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.step-num {
  width: 20px;
  height: 20px;
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 11px;
  color: var(--ios-blue, #007aff);
  flex-shrink: 0;
  margin-top: 1px;
}

.step-text {
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.55;
}

.arrival-reminder {
  margin-bottom: 14px;
  padding: 12px 14px;
  border: 0.5px solid rgba(255, 149, 0, 0.24);
  border-radius: 12px;
  background: var(--ios-orange-tint, rgba(255, 149, 0, 0.10));

  p {
    margin: 0 0 8px;
    color: var(--ios-orange, #c96a00);
    font-size: 12px;
    line-height: 1.55;
  }
}

.reminder-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
  color: var(--ios-orange, #c96a00);
  font-size: 13px;
  font-weight: 600;
}

.reminder-contact {
  display: flex;
  flex-direction: column;
  gap: 4px;

  span {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    min-width: 0;
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 12.5px;
    font-weight: 600;
    word-break: break-all;
    font-family: var(--ios-font-mono);
  }

  .anticon-wechat {
    color: var(--ios-green-dot, #34c759);
  }

  .anticon-qq {
    color: var(--ios-blue, #007aff);
  }
}

/* --- Support Section --- */
.support-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  padding: 12px;
  border-radius: 12px;
}

.support-item {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.s-icon {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #ffffff;
  flex-shrink: 0;

  &.wechat {
    background: var(--ios-green-dot, #34c759);
  }

  &.qq {
    background: var(--ios-blue, #007aff);
  }
}

.s-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.s-label {
  font-size: 11px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-weight: 500;
}

.s-val {
  font-size: 13px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  font-family: var(--ios-font-mono);
  word-break: break-all;
}

/* --- Table Styles --- */
.money-cell {
  display: flex;
  flex-direction: column;
  font-variant-numeric: tabular-nums;

  .cny {
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .usd {
    font-size: 12px;
    color: var(--ios-blue, #007aff);
  }
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-secondary, #48484a);

  &.paid {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    color: var(--ios-green, #248a3d);
  }

  &.pending {
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    color: var(--ios-orange, #c96a00);
  }

  &.failed {
    background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
    color: var(--ios-red, #d70015);
  }

  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
  }
}

.time-text {
  font-size: 12.5px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

/* --- WeChat Pay Modal (iOS 简洁卡片) --- */
.wechat-modal-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);

  .wechat-title-icon {
    font-size: 20px;
    color: var(--ios-green-dot, #34c759);
  }
}

.wechat-pay-modal {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 6px 0;
  text-align: center;
}

.wechat-amount-display {
  display: flex;
  align-items: baseline;
  justify-content: center;
  font-variant-numeric: tabular-nums;

  .currency {
    font-size: 18px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    margin-right: 2px;
  }

  .amount {
    font-size: 34px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    letter-spacing: -0.02em;
  }
}

.wechat-order-meta {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-around;
  gap: 8px;
  padding: 10px 14px;
  border-radius: 12px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));

  .meta-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    flex: 1;
    min-width: 0;

    .label {
      font-size: 11px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin-bottom: 2px;
    }

    .value {
      font-size: 12.5px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      max-width: 100%;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-variant-numeric: tabular-nums;

      &.success-text {
        color: var(--ios-green, #248a3d);
      }
    }
  }

  .meta-divider {
    width: 0.5px;
    height: 24px;
    background: var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
    flex-shrink: 0;
  }
}

.wechat-qr-box-wrapper {
  position: relative;
  padding: 4px;
}

.wechat-qr-box {
  position: relative;
  padding: 12px;
  border-radius: 14px;
  background: #ffffff;
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.wechat-qr-image {
  width: 192px;
  height: 192px;
  display: block;
}

.wechat-qr-placeholder {
  width: 216px;
  height: 216px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
}

.qr-scan-line {
  display: none;
}

.qr-corner {
  position: absolute;
  width: 12px;
  height: 12px;
  border: 2.5px solid var(--ios-green-dot, #34c759);
  pointer-events: none;

  &.top-left { top: 0; left: 0; border-right: none; border-bottom: none; border-top-left-radius: 8px; }
  &.top-right { top: 0; right: 0; border-left: none; border-bottom: none; border-top-right-radius: 8px; }
  &.bottom-left { bottom: 0; left: 0; border-right: none; border-top: none; border-bottom-left-radius: 8px; }
  &.bottom-right { bottom: 0; right: 0; border-left: none; border-top: none; border-bottom-right-radius: 8px; }
}

.wechat-pay-tip-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.wechat-pay-tip {
  margin: 0;
  color: var(--ios-label-secondary, #48484a);
  font-size: 13.5px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 6px;

  .tip-icon {
    color: var(--ios-green-dot, #34c759);
  }
}

.wechat-status-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 4px 12px;
  background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
  border-radius: 999px;

  .status-text {
    font-size: 12px;
    color: var(--ios-green, #248a3d);
    font-weight: 500;
    font-variant-numeric: tabular-nums;
  }
}

.status-pulse {
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background-color: var(--ios-green-dot, #34c759);
}

.wechat-pay-actions {
  display: flex;
  gap: 10px;
  width: 100%;

  button {
    flex: 1;
    height: 40px;
    border-radius: 10px;
    font-weight: 600;
    font-size: 14px;
  }

  .btn-check-status {
    background: var(--ios-green-dot, #34c759);
    border-color: var(--ios-green-dot, #34c759);
    color: #ffffff;
    box-shadow: none;

    &:hover,
    &:focus {
      background: #2db34f;
      border-color: #2db34f;
      color: #ffffff;
    }
  }
}

/* --- Responsive --- */
@media (max-width: 1120px) {
  .recharge-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 768px) {
  .recharge-hero {
    padding: 16px;
    border-radius: 16px;
  }

  .hero-content {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .hero-cards {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  .glass-card {
    min-width: 0;
    padding: 10px 12px;
  }

  .card-icon {
    width: 32px;
    height: 32px;
    flex-basis: 32px;
    font-size: 15px;
  }

  .card-value span {
    font-size: 16px;
  }

  .premium-card {
    border-radius: 16px;
  }

  .recharge-content-wrapper {
    min-height: auto;
  }

  .pay-mode-switch {
    grid-template-columns: minmax(0, 1fr);
    gap: 8px;
  }

  .volume-sub-switch {
    grid-template-columns: minmax(0, 1fr);
  }

  .pricing-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  .subscription-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .custom-input-wrapper {
    flex-direction: column;
    align-items: stretch;
    gap: 8px;
  }

  .conversion-arrow {
    display: none;
  }

  .result-display {
    justify-content: space-between;
    padding: 2px 4px 0;
  }

  .pay-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .pay-methods {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  .method-item {
    justify-content: center;
    padding: 0 8px;
    font-size: 12.5px;

    .check-mark {
      margin-left: 2px;
    }
  }

  .button-group {
    flex-direction: column;
    align-items: stretch;
  }

  .submit-btn,
  .sync-btn {
    width: 100%;
    height: 42px;
  }

  .order-alert {
    align-items: flex-start;
  }

  .wechat-order-meta {
    flex-direction: column;
    gap: 8px;

    .meta-divider {
      width: 100%;
      height: 0.5px;
    }
  }
}

@media (max-width: 360px) {
  .hero-cards {
    grid-template-columns: minmax(0, 1fr);
  }
}

.page-mode-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px 14px;
  padding: 14px 18px;
  margin-bottom: 16px;
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.page-mode-heading {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.page-mode-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--ios-label-primary, #1c1c1e);
  letter-spacing: -0.02em;
}

.page-mode-desc {
  font-size: 12.5px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.ios-page-segmented {
  display: inline-flex;
  align-items: center;
  padding: 3px;
  border-radius: 11px;
  background: rgba(118, 118, 128, 0.12);
  gap: 2px;

  .seg-item {
    appearance: none;
    border: 0;
    background: transparent;
    color: var(--ios-label-tertiary, #6e6e73);
    height: 32px;
    padding: 0 14px;
    border-radius: 8.5px;
    font-size: 13px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    cursor: pointer;
    transition: background-color 0.18s ease, color 0.18s ease, box-shadow 0.18s ease;

    &:hover:not(.active) {
      color: var(--ios-label-primary, #1c1c1e);
    }

    &.active {
      background: #ffffff;
      color: var(--ios-blue, #007aff);
      font-weight: 600;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.10), 0 0 0 0.5px rgba(15, 23, 42, 0.05);
    }
  }
}

.asset-only-wrap {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.recharge-closed-alert {
  border-radius: 14px;
}

@media (max-width: 768px) {
  .page-mode-bar {
    flex-direction: column;
    align-items: stretch;
    padding: 12px 14px;
    border-radius: 16px;
  }

  .ios-page-segmented {
    width: 100%;
    display: flex;

    .seg-item {
      flex: 1;
      padding: 0 10px;
    }
  }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter,
.fade-leave-to {
  opacity: 0;
}
</style>
