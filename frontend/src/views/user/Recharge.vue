<template>
  <div class="recharge-page">
    <!-- 站点配置加载中 -->
    <div v-if="!siteConfigLoaded" class="recharge-disabled">
      <div class="glass-surface disabled-card">
        <a-spin size="large" />
      </div>
    </div>

    <template v-else>
      <!-- 站点未开启在线充值：保持原逻辑，展示提示 + 完整资产来源 -->
      <div v-if="!onlineRechargeEnabled" class="asset-only-wrap">
        <a-alert
          type="info"
          show-icon
          class="recharge-closed-alert"
          message="当前站点未开启在线充值，下方为您展示当前账户资产与全部入账来源明细。"
        />
        <AssetSource />
      </div>

      <template v-else>
        <!-- 顶部紧凑「充值与资产」融合头卡：标题说明 + 实时资产胶囊 + iOS 分段切换 -->
        <section class="glass-surface page-header-card" aria-label="充值与资产顶栏">
          <div class="page-heading">
            <div class="page-title-row">
              <h1 class="page-title">充值与资产</h1>
              <span class="site-badge">{{ siteName }}</span>
            </div>
            <p class="page-desc">
              {{ activePageTab === 'assets' ? '查看余额与图片积分的全部入账及变动明细' : headerSubtitle }}
            </p>
          </div>

          <div class="header-right">
            <div v-show="activePageTab === 'recharge'" class="header-assets">
              <div class="asset-pill">
                <div class="asset-pill-icon blue" aria-hidden="true">
                  <a-icon type="wallet" />
                </div>
                <div class="asset-pill-meta">
                  <span class="asset-pill-label">当前余额</span>
                  <span class="asset-pill-value tnum">${{ formatUsd(userBalance) }}</span>
                </div>
              </div>
              <div class="asset-pill">
                <div class="asset-pill-icon indigo" aria-hidden="true">
                  <a-icon type="picture" />
                </div>
                <div class="asset-pill-meta">
                  <span class="asset-pill-label">图片积分</span>
                  <span class="asset-pill-value tnum">
                    {{ formatCredits(imageCreditBalance) }}<small>积分</small>
                  </span>
                </div>
              </div>
            </div>

            <div class="ios-segmented" role="tablist" aria-label="充值与资产视图切换">
              <button
                type="button"
                role="tab"
                class="seg-item"
                :class="{ active: activePageTab === 'recharge' }"
                :aria-selected="String(activePageTab === 'recharge')"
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
                :aria-selected="String(activePageTab === 'assets')"
                @click="switchPageTab('assets')"
              >
                <a-icon type="profile" />
                <span>资产来源</span>
              </button>
            </div>
          </div>
        </section>

        <!-- Tab 2：资产来源面板（按需挂载，保持原有行为） -->
        <div v-if="assetsMounted" v-show="activePageTab === 'assets'" class="asset-tab-panel">
          <AssetSource ref="assetSource" />
        </div>

        <!-- Tab 1：在线充值主区 -->
        <div v-show="activePageTab === 'recharge'" class="recharge-tab-panel">
          <!-- Step 1：默认进入「选择充值方式」双大卡引导页（仅站点开启套餐在线充值时出现） -->
          <section
            v-if="activePayMode === null && subscriptionOnlineRechargeEnabled"
            class="glass-surface mode-gateway-card view-enter"
            aria-label="选择充值方式"
          >
            <div class="gateway-header">
              <div class="gateway-eyebrow">
                <span class="eyebrow-dot" />
                <span>即时到账 · 安全支付 · 无需激活码</span>
              </div>
              <h2 class="gateway-title">请选择充值方式</h2>
              <p class="gateway-subtitle">
                支持灵活按量充值与高性价比周期套餐，支付后实时到账
              </p>
            </div>

            <div class="choice-grid">
              <!-- 卡片 A：按量付费（系统蓝 #007aff） -->
              <div
                class="choice-card volume"
                role="button"
                tabindex="0"
                aria-label="进入按量付费"
                @click="enterPayMode('volume')"
                @keydown.enter.prevent="enterPayMode('volume')"
                @keydown.space.prevent="enterPayMode('volume')"
              >
                <div class="choice-top">
                  <div class="choice-icon-badge" aria-hidden="true">
                    <a-icon type="database" />
                  </div>
                  <span class="choice-pill">灵活随用</span>
                </div>

                <h3 class="choice-title">按量付费</h3>
                <p class="choice-desc">
                  支持账户余额与图片积分自由充值，按实际调用扣费，长期有效不过期
                </p>

                <div class="choice-well">
                  <div class="choice-well-title">
                    <span>透明兑换汇率</span>
                    <span class="tnum">实时换算</span>
                  </div>
                  <div class="rate-rows">
                    <div class="rate-row">
                      <span class="rate-name">
                        <span class="rate-dot blue" />
                        余额充值
                      </span>
                      <span class="rate-value tnum">
                        ¥1 <em>=</em> ${{ formatRate(balanceRechargeRate) }} 美刀
                      </span>
                    </div>
                    <div class="rate-row">
                      <span class="rate-name">
                        <span class="rate-dot indigo" />
                        图片积分
                      </span>
                      <span class="rate-value tnum">
                        ¥1 <em>=</em> {{ formatRate(imageCreditRechargeRate) }} 积分
                      </span>
                    </div>
                  </div>
                </div>

                <div class="choice-features">
                  <div class="choice-feature">
                    <a-icon type="check" class="feat-icon" />
                    <span>支持 ¥10 ~ ¥500 快捷档位与任意自定义金额</span>
                  </div>
                  <div class="choice-feature">
                    <a-icon type="check" class="feat-icon" />
                    <span>账户余额长期有效，适合低频与弹性调用</span>
                  </div>
                </div>

                <div class="choice-cta">
                  <span>进入按量付费</span>
                  <span class="cta-arrow" aria-hidden="true">
                    <a-icon type="arrow-right" />
                  </span>
                </div>
              </div>

              <!-- 卡片 B：套餐付费（尊享靛紫 #5856d6 + 超值推荐角标） -->
              <div
                class="choice-card package"
                role="button"
                tabindex="0"
                aria-label="查看套餐列表"
                @click="enterPayMode('package')"
                @keydown.enter.prevent="enterPayMode('package')"
                @keydown.space.prevent="enterPayMode('package')"
              >
                <div class="choice-ribbon">
                  <a-icon type="star" theme="filled" class="ribbon-icon" />
                  <span>超值推荐</span>
                </div>

                <div class="choice-top">
                  <div class="choice-icon-badge" aria-hidden="true">
                    <a-icon type="crown" />
                  </div>
                  <span class="choice-pill">高频更省</span>
                </div>

                <h3 class="choice-title">套餐付费</h3>
                <p class="choice-desc">
                  订阅每日额度或周期尊享包，适合高频开发与日常深度使用
                </p>

                <div class="choice-well">
                  <div class="choice-well-title">
                    <span>热门套餐速览</span>
                    <span v-if="minSubscriptionPrice" class="well-highlight tnum">
                      低至 ¥{{ minSubscriptionPrice }} 起
                    </span>
                    <span v-else-if="subscriptionPlansLoading">加载中</span>
                  </div>

                  <div v-if="subscriptionPlansLoading" class="plan-preview-state">
                    <a-spin size="small" />
                    <span>正在加载在线套餐...</span>
                  </div>
                  <div v-else-if="!subscriptionPlans.length" class="plan-preview-state muted">
                    暂无可在线购买的套餐
                  </div>
                  <template v-else>
                    <div class="plan-preview-list">
                      <div
                        v-for="plan in previewSubscriptionPlans"
                        :key="plan.id"
                        class="plan-mini-row"
                      >
                        <div class="plan-mini-left">
                          <span class="rate-dot indigo" />
                          <span class="plan-mini-name">{{ plan.plan_name }}</span>
                        </div>
                        <span class="plan-mini-price tnum">
                          <strong>¥{{ formatMoney(plan.sale_price_cny) }}</strong>
                          <em> / {{ plan.duration_days }}天</em>
                        </span>
                      </div>
                    </div>
                    <div class="plan-preview-foot tnum">
                      共 {{ subscriptionPlans.length }} 款可选 · 低至 ¥{{ minSubscriptionPrice }} 起
                    </div>
                  </template>
                </div>

                <div class="choice-status-note" :class="{ active: hasActiveSubscription }">
                  <span class="status-mini-dot" />
                  <span v-if="hasActiveSubscription">
                    当前生效：{{ activeSubscriptionLabel }} · 继续购买将覆盖当前套餐
                  </span>
                  <span v-else>
                    当前暂无生效套餐 · 支持随时升级覆盖，购买后立即生效
                  </span>
                </div>

                <div class="choice-cta">
                  <span>查看套餐列表</span>
                  <span class="cta-arrow" aria-hidden="true">
                    <a-icon type="arrow-right" />
                  </span>
                </div>
              </div>
            </div>

            <!-- 底部支付说明与可点击复制客服胶囊 -->
            <div class="gateway-footnote">
              <div class="footnote-steps">
                <span class="footnote-item">
                  <a-icon type="safety-certificate" class="fn-icon" />
                  支持支付宝 / 微信官方安全支付
                </span>
                <span class="footnote-item">
                  <a-icon type="clock-circle" class="fn-icon" />
                  自动轮询到账，异常可一键同步
                </span>
              </div>
              <div class="footnote-support">
                <button
                  type="button"
                  class="support-chip"
                  :disabled="!hasSupportWechat"
                  @click="copyText(supportWechat, '客服微信号')"
                >
                  <a-icon type="wechat" class="wx-color" />
                  <span>微信：{{ supportWechat }}</span>
                </button>
                <button
                  type="button"
                  class="support-chip"
                  :disabled="!hasSupportQq"
                  @click="copyText(supportQq, '客服 QQ 号')"
                >
                  <a-icon type="qq" class="qq-color" />
                  <span>QQ：{{ supportQq }}</span>
                </button>
              </div>
            </div>
          </section>

          <!-- Step 2A / 2B：详情视图（左侧主卡 + 右侧支付说明与客服卡） -->
          <section v-else class="detail-layout view-enter" aria-label="充值详情">
            <div class="glass-surface detail-main-card">
              <div class="detail-topbar">
                <div class="detail-topbar-left">
                  <button
                    v-if="subscriptionOnlineRechargeEnabled"
                    type="button"
                    class="ios-back-btn"
                    @click="backToModeSelect"
                  >
                    <a-icon type="left" />
                    <span>返回选择</span>
                  </button>
                  <span v-if="subscriptionOnlineRechargeEnabled" class="topbar-divider" aria-hidden="true" />
                  <h2 class="detail-title">{{ activePayMode === 'package' ? '套餐付费' : '按量付费' }}</h2>
                  <span class="detail-tag" :class="isIndigoTheme ? 'indigo' : 'blue'">
                    {{ detailTagText }}
                  </span>
                </div>
                <div class="rate-pill tnum">{{ detailRatePillText }}</div>
              </div>

              <!-- 2A：按量付费内容区 -->
              <div v-if="activePayMode === 'volume'" class="volume-content-panel">
                <div class="section-label"><span>选择充值账户</span></div>
                <div class="sub-type-grid">
                  <button
                    type="button"
                    class="sub-type-card"
                    :class="{ active: form.recharge_type === 'balance', 'is-selected': form.recharge_type === 'balance' }"
                    @click="selectRechargeType('balance')"
                  >
                    <div class="sub-icon-box" aria-hidden="true">
                      <a-icon type="wallet" />
                    </div>
                    <div class="sub-info">
                      <strong>余额充值</strong>
                      <span class="tnum">1人民币 = {{ formatRate(balanceRechargeRate) }}美刀</span>
                    </div>
                    <span class="radio-check" aria-hidden="true">
                      <a-icon type="check" />
                    </span>
                  </button>

                  <button
                    type="button"
                    class="sub-type-card theme-indigo"
                    :class="{ active: form.recharge_type === 'image_credit', 'is-selected': form.recharge_type === 'image_credit' }"
                    @click="selectRechargeType('image_credit')"
                  >
                    <div class="sub-icon-box" aria-hidden="true">
                      <a-icon type="picture" />
                    </div>
                    <div class="sub-info">
                      <strong>图片积分充值</strong>
                      <span class="tnum">1人民币 = {{ formatRate(imageCreditRechargeRate) }}积分</span>
                    </div>
                    <span class="radio-check" aria-hidden="true">
                      <a-icon type="check" />
                    </span>
                  </button>
                </div>

                <div class="section-label">
                  <span>选择快捷金额</span>
                  <span class="section-hint">点击立即填入</span>
                </div>
                <div class="pricing-grid">
                  <button
                    v-for="(item, index) in pricingPackages"
                    :key="index"
                    type="button"
                    class="pricing-card"
                    :class="{
                      active: Number(form.amount_cny) === item.amount,
                      popular: item.popular,
                      'theme-indigo': form.recharge_type === 'image_credit'
                    }"
                    @click="selectAmount(item.amount)"
                  >
                    <span v-if="item.popular" class="popular-pill">最受欢迎</span>
                    <span class="pkg-price tnum">
                      <span class="currency">¥</span>
                      <span class="amount">{{ item.amount }}</span>
                    </span>
                    <span class="pkg-credit tnum">到账 {{ estimateAmountText(item.amount) }}</span>
                  </button>
                </div>

                <div class="custom-section">
                  <div class="section-label compact"><span>或输入自定义金额</span></div>
                  <div class="custom-input-row">
                    <div
                      class="custom-input-box"
                      :class="{ 'theme-indigo': form.recharge_type === 'image_credit' }"
                    >
                      <span class="custom-prefix">¥</span>
                      <a-input-number
                        v-model="form.amount_cny"
                        :min="1"
                        :step="0.01"
                        :precision="2"
                        placeholder="0.00"
                        class="custom-input"
                      />
                    </div>
                    <div class="conversion-arrow" aria-hidden="true">
                      <a-icon type="arrow-right" />
                    </div>
                    <div class="custom-result-box">
                      <span class="custom-result-label">预计到账</span>
                      <span
                        class="custom-result-value tnum"
                        :class="{ indigo: form.recharge_type === 'image_credit' }"
                      >
                        {{ estimatedAmountText }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 2B：套餐付费内容区 -->
              <div v-else class="package-content-panel">
                <div class="plan-notice" :class="{ active: hasActiveSubscription }">
                  <a-icon
                    :type="hasActiveSubscription ? 'check-circle' : 'info-circle'"
                    class="notice-icon"
                  />
                  <span v-if="hasActiveSubscription">
                    当前生效套餐：<strong>{{ activeSubscriptionLabel }}</strong>。继续购买将覆盖原有套餐并重新计算周期，请慎重选择。
                  </span>
                  <span v-else>
                    当前暂无生效套餐，购买后<strong>立即生效</strong>。若已有生效套餐，继续购买将覆盖原有套餐并重新计算周期。
                  </span>
                </div>

                <div class="section-label">
                  <span>选择订阅套餐</span>
                  <span class="section-hint tnum">共 {{ subscriptionPlans.length }} 款可选</span>
                </div>

                <div v-if="subscriptionPlansLoading" class="plans-loading-box">
                  <a-spin />
                  <span>正在加载套餐列表...</span>
                </div>
                <div v-else-if="!subscriptionPlans.length" class="plans-empty-box">
                  <a-empty description="暂无可在线购买的套餐" />
                </div>
                <div v-else class="subscription-grid">
                  <button
                    v-for="plan in subscriptionPlans"
                    :key="plan.id"
                    type="button"
                    class="plan-card theme-indigo"
                    :class="{
                      active: Number(form.subscription_plan_id) === Number(plan.id),
                      'is-selected': Number(form.subscription_plan_id) === Number(plan.id)
                    }"
                    @click="selectSubscriptionPlan(plan)"
                  >
                    <span class="radio-check" aria-hidden="true">
                      <a-icon type="check" />
                    </span>
                    <div class="plan-card-head">
                      <span class="tag-pill" :class="plan.plan_kind === 'daily_quota' ? 'blue' : 'indigo'">
                        {{ plan.plan_kind === 'daily_quota' ? '每日限额' : '无限额度' }}
                      </span>
                    </div>
                    <div class="plan-name">{{ plan.plan_name }}</div>
                    <div class="plan-price-row">
                      <span class="plan-price tnum">
                        <span class="sym">¥</span>
                        <span class="num">{{ formatMoney(plan.sale_price_cny) }}</span>
                      </span>
                      <span class="plan-cycle tnum">/ {{ plan.duration_days }} 天</span>
                    </div>
                    <div class="plan-specs tnum">
                      <span>{{ formatPlanQuota(plan) }}</span>
                      <span class="plan-select-text">
                        {{ Number(form.subscription_plan_id) === Number(plan.id) ? '已选择' : '点击选择' }}
                      </span>
                    </div>
                  </button>
                </div>
              </div>

              <!-- 公共：支付方式与确认提交区 -->
              <div class="checkout-panel">
                <div class="section-label compact"><span>选择支付方式</span></div>
                <div class="pay-methods">
                  <button
                    type="button"
                    class="method-item"
                    :class="{ active: form.payment_channel === 'alipay', 'is-selected': form.payment_channel === 'alipay' }"
                    @click="selectPaymentChannel('alipay')"
                  >
                    <a-icon type="alipay-circle" class="brand-icon alipay-color" />
                    <span>支付宝支付</span>
                    <span class="radio-check" aria-hidden="true">
                      <a-icon type="check" />
                    </span>
                  </button>

                  <button
                    type="button"
                    class="method-item"
                    :class="{ active: form.payment_channel === 'wechat', 'is-selected': form.payment_channel === 'wechat' }"
                    @click="selectPaymentChannel('wechat')"
                  >
                    <a-icon type="wechat" class="brand-icon wechat-color" />
                    <span>微信支付</span>
                    <span class="radio-check" aria-hidden="true">
                      <a-icon type="check" />
                    </span>
                  </button>
                </div>

                <div class="checkout-bar">
                  <div class="checkout-summary">
                    <div class="checkout-summary-top">
                      <span class="checkout-summary-label">应付金额</span>
                      <span class="checkout-summary-amount tnum">¥{{ payableAmountText }}</span>
                    </div>
                    <div class="checkout-summary-detail tnum">{{ checkoutSummaryDetail }}</div>
                  </div>
                  <div class="checkout-actions">
                    <a-button
                      v-if="currentOrder.order_no && currentOrder.status !== 'paid'"
                      size="large"
                      class="sync-btn"
                      :loading="syncing"
                      @click="syncCurrentOrder"
                    >
                      <a-icon type="reload" /> 刷新状态
                    </a-button>
                    <a-button
                      type="primary"
                      size="large"
                      class="submit-btn"
                      :class="{ 'theme-indigo': isIndigoTheme }"
                      :loading="creating"
                      @click="submitRecharge"
                    >
                      <a-icon :type="form.payment_channel === 'wechat' ? 'qrcode' : 'rocket'" />
                      立即支付 ¥{{ payableAmountText }}
                    </a-button>
                  </div>
                </div>
              </div>
            </div>

            <!-- 右侧：支付说明与客服支持辅助栏 -->
            <aside class="glass-surface side-info-card" aria-label="支付说明与客服支持">
              <div class="side-head">
                <a-icon type="safety-certificate" class="side-head-icon" />
                <h3>支付说明</h3>
              </div>

              <div class="guide-steps">
                <div v-for="(step, idx) in guideSteps" :key="idx" class="step-item">
                  <span class="step-num">{{ idx + 1 }}</span>
                  <span class="step-text">{{ step }}</span>
                </div>
              </div>

              <div class="arrival-reminder">
                <div class="reminder-head">
                  <a-icon type="exclamation-circle" />
                  <span>支付后未到账？</span>
                </div>
                <p>请先点击同步结果；仍未到账时，请保留订单号并联系当前站点客服处理。</p>
              </div>

              <div class="support-list">
                <button
                  type="button"
                  class="support-row"
                  :disabled="!hasSupportWechat"
                  @click="copyText(supportWechat, '客服微信号')"
                >
                  <div class="support-icon wechat" aria-hidden="true">
                    <a-icon type="wechat" />
                  </div>
                  <div class="support-meta">
                    <span class="support-label">微信客服</span>
                    <span class="support-val mono">{{ supportWechat }}</span>
                  </div>
                  <span v-if="hasSupportWechat" class="copy-hint">复制</span>
                </button>
                <button
                  type="button"
                  class="support-row"
                  :disabled="!hasSupportQq"
                  @click="copyText(supportQq, '客服 QQ 号')"
                >
                  <div class="support-icon qq" aria-hidden="true">
                    <a-icon type="qq" />
                  </div>
                  <div class="support-meta">
                    <span class="support-label">QQ 咨询</span>
                    <span class="support-val mono">{{ supportQq }}</span>
                  </div>
                  <span v-if="hasSupportQq" class="copy-hint">复制</span>
                </button>
              </div>
            </aside>
          </section>

          <!-- 公共当前订单状态条：无论处于 Step 1 / 2A / 2B 均立即可见 -->
          <transition name="fade">
            <div v-if="currentOrder.order_no" class="order-alert-wrapper">
              <div class="order-alert" :class="currentOrder.status">
                <div class="alert-icon" aria-hidden="true">
                  <a-icon :type="currentOrder.status === 'paid' ? 'check-circle' : 'clock-circle'" />
                </div>
                <div class="alert-content">
                  <div class="alert-title mono">当前订单：{{ currentOrder.order_no }}</div>
                  <div class="alert-desc tnum">
                    渠道：<span class="status-text">{{ paymentChannelText(currentOrder.payment_channel) }}</span> ·
                    状态：<span class="status-text">{{ statusText(currentOrder.status) }}</span> ·
                    类型：<span class="status-text">{{ rechargeTypeText(currentOrder.recharge_type) }}</span> ·
                    金额：<span class="amount-text">¥{{ formatMoney(currentOrder.amount_cny) }}</span>
                  </div>
                </div>
                <a-button
                  v-if="currentOrder.status !== 'paid'"
                  type="link"
                  class="alert-sync-btn"
                  :loading="syncing"
                  @click="syncCurrentOrder"
                >
                  同步结果
                </a-button>
              </div>
            </div>
          </transition>

          <!-- 常驻下半区：充值记录卡片（桌面表格 + 手机端订单卡片 + 真实后端分页） -->
          <section class="glass-surface records-card" aria-label="充值记录">
            <div class="records-head">
              <div class="records-title-group">
                <h3>充值记录</h3>
                <p>查看您的历史支付订单及状态</p>
              </div>
              <a-button
                shape="circle"
                icon="reload"
                class="refresh-circle-btn"
                :loading="loading"
                @click="fetchOrders"
              />
            </div>

            <!-- 桌面端表格 -->
            <a-table
              v-if="!isMobile"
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
                  <span class="cny">¥{{ formatMoney(record.amount_cny) }}</span>
                  <span class="usd">→ {{ orderCreditText(record) }}</span>
                </div>
              </template>
              <template slot="rechargeType" slot-scope="text">
                <span class="tag-pill" :class="rechargeTypeBadgeClass(text)">
                  {{ rechargeTypeText(text) }}
                </span>
              </template>
              <template slot="status" slot-scope="text">
                <div class="status-badge" :class="text">
                  <span class="dot" />
                  {{ statusText(text) }}
                </div>
              </template>
              <template slot="channel" slot-scope="text">
                <span class="channel-cell">
                  <a-icon
                    v-if="text === 'alipay' || text === 'wechat'"
                    :type="text === 'wechat' ? 'wechat' : 'alipay-circle'"
                    :class="text === 'wechat' ? 'wechat-color' : 'alipay-color'"
                  />
                  <span>{{ paymentChannelText(text) }}</span>
                </span>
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
                    :disabled="record.status === 'paid'"
                    @click="syncOrder(record)"
                  >
                    同步
                  </a-button>
                </a-space>
              </template>
            </a-table>

            <!-- 手机端整洁订单卡片视图（复用同一数据源与真实后端分页） -->
            <div v-else class="mobile-orders-wrap">
              <div v-if="loading && !orders.length" class="mobile-orders-state">
                <a-spin />
                <span>正在加载充值记录...</span>
              </div>
              <div v-else-if="!orders.length" class="mobile-orders-state">
                <a-empty description="暂无充值记录" />
              </div>
              <template v-else>
                <div class="mobile-order-list">
                  <div v-for="record in orders" :key="record.order_no" class="m-order-card">
                    <div class="m-order-top">
                      <span class="tag-pill" :class="rechargeTypeBadgeClass(record.recharge_type)">
                        {{ rechargeTypeText(record.recharge_type) }}
                      </span>
                      <div class="status-badge" :class="record.status">
                        <span class="dot" />
                        {{ statusText(record.status) }}
                      </div>
                    </div>
                    <div class="m-order-mid tnum">
                      <span class="m-order-cny">¥{{ formatMoney(record.amount_cny) }}</span>
                      <span class="m-order-credit">→ {{ orderCreditText(record) }}</span>
                    </div>
                    <div class="m-order-meta">
                      <div class="m-order-meta-row">
                        <span>订单号</span>
                        <button
                          type="button"
                          class="order-no-btn mono"
                          @click="copyText(record.order_no, '订单号')"
                        >
                          {{ record.order_no }}
                        </button>
                      </div>
                      <div class="m-order-meta-row">
                        <span>支付平台</span>
                        <span class="channel-cell">
                          <a-icon
                            v-if="record.payment_channel === 'alipay' || record.payment_channel === 'wechat'"
                            :type="record.payment_channel === 'wechat' ? 'wechat' : 'alipay-circle'"
                            :class="record.payment_channel === 'wechat' ? 'wechat-color' : 'alipay-color'"
                          />
                          <span>{{ paymentChannelText(record.payment_channel) }}</span>
                        </span>
                      </div>
                      <div class="m-order-meta-row">
                        <span>站点归属</span>
                        <span class="mono">{{ record.site_scope || '-' }}</span>
                      </div>
                      <div class="m-order-meta-row">
                        <span>支付时间</span>
                        <span class="mono">{{ formatTime(record.paid_at) }}</span>
                      </div>
                    </div>
                    <div class="m-order-actions">
                      <a-button
                        type="link"
                        size="small"
                        icon="pushpin"
                        @click="setCurrentOrder(record)"
                      >
                        设为当前
                      </a-button>
                      <a-button
                        type="link"
                        size="small"
                        icon="sync"
                        :disabled="record.status === 'paid'"
                        @click="syncOrder(record)"
                      >
                        同步
                      </a-button>
                    </div>
                  </div>
                </div>

                <div v-if="pagination.total > 0" class="mobile-pagination">
                  <a-pagination
                    size="small"
                    :current="pagination.current"
                    :page-size="pagination.pageSize"
                    :total="pagination.total"
                    @change="handleMobilePageChange"
                  />
                </div>
              </template>
            </div>
          </section>

          <!-- 微信扫码支付弹窗（保持原有业务属性与轮询状态） -->
          <a-modal
            :visible="wechatModalVisible"
            :footer="null"
            :mask-closable="false"
            wrap-class-name="premium-wechat-modal"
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
                <span class="currency">¥</span>
                <span class="amount">{{ formatMoney(currentOrder.amount_cny) }}</span>
              </div>

              <div class="wechat-order-meta">
                <div class="meta-item">
                  <span class="label">订单号</span>
                  <span class="value mono">{{ currentOrder.order_no || '-' }}</span>
                </div>
                <div class="meta-divider" />
                <div class="meta-item">
                  <span class="label">预计到账</span>
                  <span class="value success-text">{{ orderCreditText(currentOrder) }}</span>
                </div>
              </div>

              <div v-if="wechatQrImageUrl" class="wechat-qr-box-wrapper">
                <div class="wechat-qr-box">
                  <img :src="wechatQrImageUrl" alt="微信支付二维码" class="wechat-qr-image">
                  <div class="qr-corner top-left" />
                  <div class="qr-corner top-right" />
                  <div class="qr-corner bottom-left" />
                  <div class="qr-corner bottom-right" />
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
                  <span class="status-pulse" />
                  <span class="status-text">系统正在自动确认支付结果 ({{ autoSyncRemaining }}s)</span>
                </div>
              </div>

              <div class="wechat-pay-actions">
                <a-button class="btn-cancel" @click="closeWechatModal">稍后支付</a-button>
                <a-button
                  type="primary"
                  class="btn-check-status"
                  :loading="syncing"
                  @click="syncCurrentOrder"
                >
                  <a-icon type="sync" :spin="syncing" /> 检查支付状态
                </a-button>
              </div>
            </div>
          </a-modal>
        </div>
      </template>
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
      isMobile: false,
      activePageTab: 'recharge',
      assetsMounted: false,
      creating: false,
      confirmingOverride: false,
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
      // 默认进入 Step 1 引导大卡页；站点未开启套餐在线充值时在 mounted 自动进入 'volume'
      activePayMode: null,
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
    headerSubtitle() {
      return `${this.siteName} 当前支持余额、图片积分${this.subscriptionOnlineRechargeEnabled ? '和套餐在线购买' : ''}，支付成功后自动到账`
    },
    isIndigoTheme() {
      return this.activePayMode === 'package' || this.form.recharge_type === 'image_credit'
    },
    detailTagText() {
      if (this.activePayMode === 'package') {
        return `${this.subscriptionPlans.length} 款在线套餐`
      }
      return this.form.recharge_type === 'image_credit' ? '图片积分充值' : '余额充值'
    },
    detailRatePillText() {
      if (this.activePayMode === 'package') {
        return this.minSubscriptionPrice ? `低至 ¥${this.minSubscriptionPrice} 起` : '购买后立即生效'
      }
      return this.currentRateText
    },
    previewSubscriptionPlans() {
      return this.subscriptionPlans.slice(0, 3)
    },
    minSubscriptionPrice() {
      const prices = this.subscriptionPlans
        .map(item => Number(item.sale_price_cny))
        .filter(num => Number.isFinite(num) && num >= 0)
      if (!prices.length) return null
      return this.formatMoney(Math.min.apply(null, prices))
    },
    payableAmountText() {
      if (this.form.recharge_type === 'subscription') {
        return this.selectedSubscriptionPlan
          ? this.formatMoney(this.selectedSubscriptionPlan.sale_price_cny)
          : '0.00'
      }
      return this.formatMoney(Number(this.form.amount_cny || 0))
    },
    checkoutSummaryDetail() {
      if (this.form.recharge_type === 'subscription') {
        const plan = this.selectedSubscriptionPlan
        return plan
          ? `已选：${plan.plan_name} · ${plan.duration_days} 天（${this.formatPlanQuota(plan)}）`
          : '请选择要购买的套餐'
      }
      return this.form.recharge_type === 'image_credit'
        ? `预计到账：${this.estimatedCredits} 积分（图片积分充值）`
        : `预计到账：$${this.estimatedUsd} 美刀（余额充值）`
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
    hasSupportWechat() {
      return Boolean(this.supportWechat && this.supportWechat !== '-')
    },
    hasSupportQq() {
      return Boolean(this.supportQq && this.supportQq !== '-')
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
    this.handleResize()
    window.addEventListener('resize', this.handleResize)
    this.syncPageTabFromRoute()
    await this.fetchSiteConfig()
    if (!this.onlineRechargeEnabled) {
      this.activePageTab = 'assets'
      this.assetsMounted = true
      return
    }
    if (!this.subscriptionOnlineRechargeEnabled) {
      this.form.recharge_type = 'balance'
      this.activePayMode = 'volume'
    } else {
      // 开启套餐在线充值时默认展示两步式「选择充值方式」引导页
      this.activePayMode = null
    }
    await Promise.all([this.fetchOrders(), this.fetchBalance(), this.fetchSubscriptionPlans()])
    if (this.$route.query.order_no) {
      this.currentOrder = { order_no: this.$route.query.order_no, status: this.$route.query.trade_status || 'pending' }
      await this.fetchCurrentOrder()
      if (this.currentOrder.recharge_type === 'subscription' && this.subscriptionOnlineRechargeEnabled) {
        this.form.recharge_type = 'subscription'
        this.activePayMode = 'package'
      } else {
        this.activePayMode = 'volume'
      }
      this.startAutoSyncPolling()
    }
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.handleResize)
    this.stopAutoSyncPolling()
  },
  methods: {
    handleResize() {
      this.isMobile = typeof window !== 'undefined' && window.innerWidth <= 768
    },
    syncPageTabFromRoute() {
      const query = (this.$route && this.$route.query) || {}
      // 显式指定 tab=assets 时优先展示资产来源（支付回调返回时 URL 无 tab 参数，仍默认停留在在线充值）
      const next = query.tab === 'assets' ? 'assets' : 'recharge'
      this.activePageTab = next
      if (next === 'assets') {
        this.assetsMounted = true
      }
    },
    switchPageTab(tab) {
      const next = tab === 'assets' ? 'assets' : 'recharge'
      if (this.activePageTab === next) return
      const alreadyMounted = this.assetsMounted
      this.activePageTab = next
      if (next === 'assets') {
        this.assetsMounted = true
        // 若此前已挂载过资产来源面板，再次切入时主动刷新，确保刚支付到账的记录即时可见
        if (alreadyMounted && this.$refs.assetSource) {
          this.$refs.assetSource.fetchBalance()
          this.$refs.assetSource.fetchRecords()
        }
      }
      const currentTab = this.$route && this.$route.query ? this.$route.query.tab : undefined
      if (currentTab !== next) {
        this.$router.replace({
          path: '/user/recharge',
          query: { ...(this.$route.query || {}), tab: next }
        }).catch(() => {})
      }
    },
    enterPayMode(mode) {
      this.changePayMode(mode)
    },
    backToModeSelect() {
      if (!this.subscriptionOnlineRechargeEnabled) return
      this.activePayMode = null
    },
    copyText(text, label) {
      if (!text || text === '-') return
      if (navigator && navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(
          () => this.$message.success(`已复制${label}：${text}`),
          () => this.$message.info(`${label}：${text}`)
        )
        return
      }
      this.$message.info(`${label}：${text}`)
    },
    rechargeTypeBadgeClass(type) {
      if (type === 'subscription') return 'indigo'
      if (type === 'image_credit') return 'green'
      return 'blue'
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
    handleMobilePageChange(page, pageSize) {
      this.handleTableChange({
        current: page,
        pageSize: pageSize || this.pagination.pageSize
      })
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
    confirmSubscriptionOverride() {
      // Ant Design Vue 1.7.8 的 $confirm 返回 Modal 实例而非 Promise，必须显式包装等待用户确认或取消
      return new Promise(resolve => {
        let settled = false
        const finish = (confirmed) => {
          if (settled) return
          settled = true
          resolve(confirmed)
        }
        this.$confirm({
          title: '当前周期内已有套餐',
          content: `当前周期内已有套餐「${this.activeSubscriptionLabel}」。如果继续购买会覆盖该套餐，请慎重选择！`,
          okText: '确认覆盖并支付',
          cancelText: '取消',
          okType: 'danger',
          onOk: () => finish(true),
          onCancel: () => finish(false)
        })
      })
    },
    async submitRecharge() {
      if (this.creating || this.confirmingOverride) {
        return
      }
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
        this.confirmingOverride = true
        let confirmed = false
        try {
          confirmed = await this.confirmSubscriptionOverride()
        } finally {
          this.confirmingOverride = false
        }
        if (!confirmed) {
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
/* =========================================================================
   小乐AI · 在线充值（充值与资产）iOS 轻量毛玻璃两步式界面
   严格遵守性能铁律：
   - 0 backdrop-filter（内容卡片采用光学白瓷玻璃 + 顶部内高光）
   - 0 transition: all
   - 0 无限装饰动画
   - 使用 /deep/ 深度选择器，避免混合单位 calc()
   ========================================================================= */

@ease-ios: cubic-bezier(0.25, 0.46, 0.45, 0.94);

.recharge-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 0;
  color: var(--ios-label-primary, #1c1c1e);
}

.tnum {
  font-variant-numeric: tabular-nums;
}

.mono {
  font-family: var(--ios-font-mono, "SF Mono", "JetBrains Mono", ui-monospace, Menlo, Consolas, monospace);
  font-variant-numeric: tabular-nums;
}

.glass-surface {
  background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  border-radius: 18px;
  box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
}

.recharge-disabled {
  min-height: 280px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.disabled-card {
  width: 100%;
  max-width: 480px;
  padding: 48px 24px;
  text-align: center;
}

.asset-only-wrap {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.recharge-closed-alert {
  border-radius: 14px;
}

.recharge-tab-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}

@keyframes viewEnter {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.view-enter {
  animation: viewEnter 0.24s @ease-ios;
}

/* =========================================================================
   顶部紧凑「充值与资产」头卡
   ========================================================================= */
.page-header-card {
  padding: 16px 20px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px 20px;
}

.page-heading {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}

.page-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ios-label-primary, #1c1c1e);
  line-height: 1.25;
}

.site-badge {
  display: inline-flex;
  align-items: center;
  height: 20px;
  padding: 0 8px;
  border-radius: 999px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 11px;
  font-weight: 500;
  white-space: nowrap;
}

.page-desc {
  margin: 0;
  font-size: 12.5px;
  color: var(--ios-label-tertiary, #6e6e73);
  line-height: 1.45;
}

.header-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 14px;
}

.header-assets {
  display: flex;
  align-items: center;
  gap: 8px;
}

.asset-pill {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 6px 12px 6px 7px;
  border-radius: 13px;
  background: rgba(118, 118, 128, 0.055);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.asset-pill-icon {
  width: 28px;
  height: 28px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  flex-shrink: 0;

  &.blue {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }

  &.indigo {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    color: var(--ios-indigo, #5856d6);
  }
}

.asset-pill-meta {
  display: flex;
  flex-direction: column;
  line-height: 1.18;
  min-width: 0;
}

.asset-pill-label {
  font-size: 10.5px;
  font-weight: 500;
  color: var(--ios-label-tertiary, #6e6e73);
  white-space: nowrap;
}

.asset-pill-value {
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ios-label-primary, #1c1c1e);
  letter-spacing: -0.01em;
  white-space: nowrap;

  small {
    font-size: 11px;
    font-weight: 500;
    color: var(--ios-label-tertiary, #6e6e73);
    margin-left: 2px;
  }
}

.ios-segmented {
  display: inline-flex;
  align-items: center;
  padding: 3px;
  border-radius: 11px;
  background: rgba(118, 118, 128, 0.11);
  border: 0.5px solid rgba(60, 60, 67, 0.06);
  gap: 2px;

  .seg-item {
    appearance: none;
    border: 0;
    background: transparent;
    color: var(--ios-label-secondary, #48484a);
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
    white-space: nowrap;
    transition: background-color 0.18s @ease-ios, color 0.18s @ease-ios, box-shadow 0.18s @ease-ios;

    &:hover:not(.active) {
      color: var(--ios-label-primary, #1c1c1e);
    }

    &.active {
      background: #ffffff;
      color: var(--ios-label-primary, #1c1c1e);
      font-weight: 600;
      box-shadow: var(--ios-shadow-thumb);
    }
  }
}

/* =========================================================================
   Step 1：默认「选择充值方式」双大卡引导页
   ========================================================================= */
.mode-gateway-card {
  padding: 28px 28px 22px;
}

.gateway-header {
  text-align: center;
  max-width: 560px;
  margin: 0 auto 24px;
}

.gateway-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 26px;
  padding: 0 12px;
  border-radius: 999px;
  background: rgba(118, 118, 128, 0.065);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  color: var(--ios-label-secondary, #48484a);
  font-size: 12px;
  font-weight: 500;
  margin-bottom: 12px;
}

.eyebrow-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--ios-green-dot, #34c759);
  flex-shrink: 0;
}

.gateway-title {
  margin: 0 0 8px;
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--ios-label-primary, #1c1c1e);
  line-height: 1.22;
}

.gateway-subtitle {
  margin: 0;
  font-size: 14px;
  color: var(--ios-label-tertiary, #6e6e73);
  line-height: 1.55;
}

.choice-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  align-items: stretch;
}

.choice-card {
  position: relative;
  display: flex;
  flex-direction: column;
  text-align: left;
  padding: 24px;
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.90);
  border: 1px solid rgba(255, 255, 255, 0.96);
  box-shadow: 0 10px 28px -16px rgba(15, 23, 42, 0.14), 0 1px 3px rgba(15, 23, 42, 0.04), inset 0 1px 0 #ffffff;
  cursor: pointer;
  min-width: 0;
  transition: transform 0.2s @ease-ios, box-shadow 0.2s @ease-ios, border-color 0.2s @ease-ios;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 34px -16px rgba(15, 23, 42, 0.18), 0 2px 6px rgba(15, 23, 42, 0.04), inset 0 1px 0 #ffffff;
  }

  &:active {
    transform: translateY(0) scale(0.994);
  }

  &:focus-visible {
    outline: 2px solid var(--ios-blue, #007aff);
    outline-offset: 2px;
  }

  &.volume {
    background: linear-gradient(180deg, rgba(240, 247, 255, 0.72) 0%, rgba(255, 255, 255, 0.94) 44%);

    &:hover {
      border-color: rgba(0, 122, 255, 0.34);

      .choice-cta {
        background: var(--ios-blue, #007aff);
        color: #ffffff;
        box-shadow: 0 8px 18px -8px rgba(0, 122, 255, 0.55);
      }

      .cta-arrow {
        transform: translateX(2px);
        background: rgba(255, 255, 255, 0.22);
      }
    }

    .choice-icon-badge {
      background: linear-gradient(180deg, rgba(0, 122, 255, 0.16) 0%, rgba(0, 122, 255, 0.08) 100%);
      color: var(--ios-blue, #007aff);
      border: 0.5px solid rgba(0, 122, 255, 0.18);
    }

    .choice-pill {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
    }

    .feat-icon {
      color: var(--ios-blue, #007aff);
    }

    .choice-cta {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.10));
      color: var(--ios-blue, #007aff);
    }
  }

  &.package {
    background: linear-gradient(180deg, rgba(244, 243, 255, 0.76) 0%, rgba(255, 255, 255, 0.94) 44%);

    &:hover {
      border-color: rgba(88, 86, 214, 0.34);

      .choice-cta {
        background: var(--ios-indigo, #5856d6);
        color: #ffffff;
        box-shadow: 0 8px 18px -8px rgba(88, 86, 214, 0.55);
      }

      .cta-arrow {
        transform: translateX(2px);
        background: rgba(255, 255, 255, 0.22);
      }
    }

    .choice-icon-badge {
      background: linear-gradient(180deg, rgba(88, 86, 214, 0.16) 0%, rgba(88, 86, 214, 0.08) 100%);
      color: var(--ios-indigo, #5856d6);
      border: 0.5px solid rgba(88, 86, 214, 0.18);
    }

    .choice-pill {
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
      color: var(--ios-indigo, #5856d6);
    }

    .choice-cta {
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.10));
      color: var(--ios-indigo, #5856d6);
    }
  }
}

.choice-ribbon {
  position: absolute;
  top: 18px;
  right: 18px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 24px;
  padding: 0 10px;
  border-radius: 999px;
  background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
  color: var(--ios-indigo, #5856d6);
  font-size: 11.5px;
  font-weight: 600;
  border: 0.5px solid rgba(88, 86, 214, 0.18);

  .ribbon-icon {
    font-size: 11px;
  }
}

.choice-top {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-right: 92px;
}

.choice-icon-badge {
  width: 52px;
  height: 52px;
  border-radius: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.85), 0 6px 14px -8px rgba(15, 23, 42, 0.16);
}

.choice-pill {
  display: inline-flex;
  align-items: center;
  height: 24px;
  padding: 0 10px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 600;
  white-space: nowrap;
}

.choice-title {
  margin: 0 0 6px;
  font-size: 21px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ios-label-primary, #1c1c1e);
}

.choice-desc {
  margin: 0 0 18px;
  font-size: 13.5px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.55;
  min-height: 42px;
}

.choice-well {
  background: rgba(118, 118, 128, 0.055);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  border-radius: 15px;
  padding: 14px 16px;
  margin-bottom: 16px;
}

.choice-well-title {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ios-label-tertiary, #6e6e73);
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.well-highlight {
  color: var(--ios-indigo, #5856d6);
  font-weight: 600;
}

.rate-rows {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.rate-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.88);
  border: 0.5px solid rgba(60, 60, 67, 0.07);
}

.rate-name {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
}

.rate-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;

  &.blue {
    background: var(--ios-blue, #007aff);
  }

  &.indigo {
    background: var(--ios-indigo, #5856d6);
  }
}

.rate-value {
  font-size: 13px;
  font-weight: 650;
  color: var(--ios-label-primary, #1c1c1e);
  white-space: nowrap;

  em {
    font-style: normal;
    font-weight: 500;
    color: var(--ios-label-tertiary, #6e6e73);
  }
}

.plan-preview-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.plan-mini-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.88);
  border: 0.5px solid rgba(60, 60, 67, 0.07);
  min-width: 0;
}

.plan-mini-left {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.plan-mini-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.plan-mini-price {
  font-size: 12.5px;
  color: var(--ios-label-tertiary, #6e6e73);
  white-space: nowrap;
  flex-shrink: 0;

  strong {
    color: var(--ios-indigo, #5856d6);
    font-weight: 700;
  }

  em {
    font-style: normal;
  }
}

.plan-preview-foot {
  margin-top: 9px;
  font-size: 11.5px;
  color: var(--ios-label-tertiary, #6e6e73);
  text-align: right;
}

.plan-preview-state {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 84px;
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);

  &.muted {
    color: var(--ios-label-tertiary, #6e6e73);
  }
}

.choice-features {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 20px;
}

.choice-feature {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 13px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.45;

  .feat-icon {
    margin-top: 3px;
    font-size: 13px;
    flex-shrink: 0;
  }
}

.choice-status-note {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
  padding: 9px 12px;
  border-radius: 10px;
  background: rgba(88, 86, 214, 0.06);
  border: 0.5px solid rgba(88, 86, 214, 0.14);
  margin-bottom: 20px;
  line-height: 1.45;

  .status-mini-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--ios-indigo, #5856d6);
    flex-shrink: 0;
  }

  &.active {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    border-color: rgba(52, 199, 89, 0.22);

    .status-mini-dot {
      background: var(--ios-green-dot, #34c759);
    }
  }
}

.choice-cta {
  margin-top: auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 46px;
  padding: 0 8px 0 18px;
  border-radius: 14px;
  font-size: 14.5px;
  font-weight: 600;
  transition: background-color 0.2s @ease-ios, color 0.2s @ease-ios, box-shadow 0.2s @ease-ios;
}

.cta-arrow {
  width: 30px;
  height: 30px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.78);
  font-size: 14px;
  transition: transform 0.2s @ease-ios, background-color 0.2s @ease-ios;
}

.gateway-footnote {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 20px;
}

.footnote-steps {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 18px;
  font-size: 12.5px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.footnote-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;

  .fn-icon {
    color: var(--ios-blue, #007aff);
    font-size: 14px;
  }
}

.footnote-support {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.support-chip {
  appearance: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 30px;
  padding: 0 11px;
  border-radius: 999px;
  background: rgba(118, 118, 128, 0.06);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  font-size: 12px;
  color: var(--ios-label-secondary, #48484a);
  cursor: pointer;
  transition: background-color 0.16s @ease-ios, color 0.16s @ease-ios;

  &:hover:not(:disabled) {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.12));
    color: var(--ios-label-primary, #1c1c1e);
  }

  &:disabled {
    cursor: default;
    opacity: 0.72;
  }
}

.wx-color,
.wechat-color {
  color: #07c160;
}

.qq-color {
  color: var(--ios-blue, #007aff);
}

.alipay-color {
  color: #1677ff;
}

/* =========================================================================
   Step 2A / 2B：详情视图双栏布局
   ========================================================================= */
.detail-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 308px;
  gap: 16px;
  align-items: start;
}

.detail-main-card {
  padding: 20px 22px 22px;
  min-width: 0;
}

.detail-topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
  padding-bottom: 16px;
  margin-bottom: 18px;
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.detail-topbar-left {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 12px;
  min-width: 0;
}

.ios-back-btn {
  appearance: none;
  border: 0;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 34px;
  padding: 0 12px 0 9px;
  border-radius: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-blue, #007aff);
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: background-color 0.16s @ease-ios, transform 0.14s @ease-ios;

  &:hover {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  }

  &:active {
    transform: scale(0.97);
  }
}

.topbar-divider {
  width: 1px;
  height: 18px;
  background: var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
}

.detail-title {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ios-label-primary, #1c1c1e);
}

.detail-tag {
  display: inline-flex;
  align-items: center;
  height: 24px;
  padding: 0 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;

  &.blue {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }

  &.indigo {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    color: var(--ios-indigo, #5856d6);
  }
}

.rate-pill {
  display: inline-flex;
  align-items: center;
  height: 28px;
  padding: 0 12px;
  border-radius: 999px;
  background: rgba(118, 118, 128, 0.06);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ios-label-secondary, #48484a);
  white-space: nowrap;
}

.section-label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ios-label-tertiary, #6e6e73);
  margin-bottom: 10px;

  &.compact {
    margin-bottom: 8px;
  }

  .section-hint {
    font-weight: 500;
    color: var(--ios-label-quaternary, #8e8e93);
  }
}

/* 通用圆形勾选框 */
.radio-check {
  position: absolute;
  top: 50%;
  right: 14px;
  transform: translateY(-50%);
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 1.5px solid rgba(60, 60, 67, 0.22);
  background: rgba(255, 255, 255, 0.85);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
  font-size: 11px;
  transition: background-color 0.16s @ease-ios, border-color 0.16s @ease-ios;

  .anticon {
    opacity: 0;
    transition: opacity 0.16s @ease-ios;
  }
}

.is-selected {
  .radio-check {
    background: var(--ios-blue, #007aff);
    border-color: var(--ios-blue, #007aff);

    .anticon {
      opacity: 1;
    }
  }

  &.theme-indigo .radio-check {
    background: var(--ios-indigo, #5856d6);
    border-color: var(--ios-indigo, #5856d6);
  }
}

/* 2A：按量付费二级卡片 */
.sub-type-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

.sub-type-card {
  appearance: none;
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 40px 14px 14px;
  border-radius: 14px;
  background: rgba(118, 118, 128, 0.055);
  border: 1.5px solid transparent;
  text-align: left;
  cursor: pointer;
  min-width: 0;
  transition: background-color 0.18s @ease-ios, border-color 0.18s @ease-ios, box-shadow 0.18s @ease-ios;

  &:hover {
    background: rgba(255, 255, 255, 0.88);
    border-color: var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  &.active {
    background: #ffffff;
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 6px 16px -10px rgba(0, 122, 255, 0.35);

    .sub-icon-box {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
    }
  }

  &.theme-indigo.active {
    border-color: var(--ios-indigo, #5856d6);
    box-shadow: 0 6px 16px -10px rgba(88, 86, 214, 0.35);

    .sub-icon-box {
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
      color: var(--ios-indigo, #5856d6);
    }
  }
}

.sub-icon-box {
  width: 40px;
  height: 40px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 19px;
  background: rgba(118, 118, 128, 0.10);
  color: var(--ios-label-secondary, #48484a);
  flex-shrink: 0;
  transition: background-color 0.18s @ease-ios, color 0.18s @ease-ios;
}

.sub-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;

  strong {
    font-size: 14.5px;
    font-weight: 650;
    color: var(--ios-label-primary, #1c1c1e);
  }

  span {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
  }
}

/* 快捷金额网格 */
.pricing-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  column-gap: 10px;
  row-gap: 16px;
  padding-top: 8px;
  margin-bottom: 18px;
}

.pricing-card {
  appearance: none;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 16px 12px 14px;
  min-height: 96px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.86);
  border: 1.5px solid rgba(60, 60, 67, 0.08);
  text-align: center;
  cursor: pointer;
  min-width: 0;
  transition: border-color 0.18s @ease-ios, background-color 0.18s @ease-ios, box-shadow 0.18s @ease-ios, transform 0.16s @ease-ios;

  &:hover {
    background: #ffffff;
    border-color: rgba(0, 122, 255, 0.28);
    transform: translateY(-1px);
  }

  &.active {
    background: rgba(0, 122, 255, 0.06);
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 6px 16px -10px rgba(0, 122, 255, 0.34);

    .pkg-price,
    .pkg-price .currency {
      color: var(--ios-blue, #007aff);
    }

    .pkg-credit {
      color: var(--ios-label-secondary, #48484a);
      font-weight: 600;
    }
  }

  &.theme-indigo {
    &:hover {
      border-color: rgba(88, 86, 214, 0.28);
    }

    .popular-pill {
      background: var(--ios-indigo, #5856d6);
      box-shadow: 0 3px 8px -2px rgba(88, 86, 214, 0.45);
    }

    &.active {
      background: rgba(88, 86, 214, 0.055);
      border-color: var(--ios-indigo, #5856d6);
      box-shadow: 0 6px 16px -10px rgba(88, 86, 214, 0.34);

      .pkg-price,
      .pkg-price .currency {
        color: var(--ios-indigo, #5856d6);
      }
    }
  }
}

.popular-pill {
  position: absolute;
  top: -9px;
  left: 50%;
  transform: translateX(-50%);
  height: 20px;
  padding: 0 9px;
  border-radius: 999px;
  background: var(--ios-blue, #007aff);
  color: #ffffff;
  font-size: 10.5px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  box-shadow: 0 3px 8px -2px rgba(0, 122, 255, 0.45);
}

.pkg-price {
  display: inline-flex;
  align-items: baseline;
  gap: 2px;
  color: var(--ios-label-primary, #1c1c1e);
  margin-bottom: 4px;

  .currency {
    font-size: 14px;
    font-weight: 600;
    color: var(--ios-label-secondary, #48484a);
  }

  .amount {
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.025em;
  }
}

.pkg-credit {
  font-size: 12px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-weight: 500;
  word-break: break-word;
}

/* 自定义金额区 */
.custom-section {
  padding: 14px 16px;
  border-radius: 14px;
  background: rgba(118, 118, 128, 0.055);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  margin-bottom: 20px;
}

.custom-input-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
  align-items: center;
  gap: 12px;
}

.custom-input-box {
  display: flex;
  align-items: center;
  height: 44px;
  padding: 0 12px;
  border-radius: 11px;
  background: #ffffff;
  border: 1px solid var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
  transition: border-color 0.18s @ease-ios, box-shadow 0.18s @ease-ios;

  &:focus-within {
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.12);
  }

  &.theme-indigo:focus-within {
    border-color: var(--ios-indigo, #5856d6);
    box-shadow: 0 0 0 3px rgba(88, 86, 214, 0.12);
  }
}

.custom-prefix {
  font-size: 15px;
  font-weight: 600;
  color: var(--ios-label-tertiary, #6e6e73);
  margin-right: 6px;
  flex-shrink: 0;
}

.custom-input {
  width: 100%;
  border: none;
  box-shadow: none;
  background: transparent;

  &:hover,
  &:focus,
  &.ant-input-number-focused {
    border: none;
    box-shadow: none;
    background: transparent;
  }

  /deep/ .ant-input-number-input {
    height: 40px;
    padding: 0;
    font-size: 16px;
    font-weight: 650;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
  }

  /deep/ .ant-input-number-handler-wrap {
    border-radius: 0 10px 10px 0;
  }
}

.conversion-arrow {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.88);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 13px;
}

.custom-result-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  height: 44px;
  padding: 0 14px;
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.78);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  min-width: 0;
}

.custom-result-label {
  font-size: 12px;
  color: var(--ios-label-tertiary, #6e6e73);
  white-space: nowrap;
}

.custom-result-value {
  font-size: 15.5px;
  font-weight: 700;
  color: var(--ios-blue, #007aff);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;

  &.indigo {
    color: var(--ios-indigo, #5856d6);
  }
}

/* 2B：套餐卡片列表 */
.plan-notice {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  padding: 11px 14px;
  border-radius: 12px;
  background: rgba(88, 86, 214, 0.06);
  border: 0.5px solid rgba(88, 86, 214, 0.16);
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.5;
  margin-bottom: 16px;

  .notice-icon {
    font-size: 15px;
    color: var(--ios-indigo, #5856d6);
    margin-top: 2px;
    flex-shrink: 0;
  }

  strong {
    color: var(--ios-label-primary, #1c1c1e);
  }

  &.active {
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    border-color: rgba(255, 149, 0, 0.24);

    .notice-icon {
      color: var(--ios-orange, #c96a00);
    }
  }
}

.plans-loading-box,
.plans-empty-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 160px;
  margin-bottom: 20px;
  border-radius: 14px;
  background: rgba(118, 118, 128, 0.04);
  font-size: 13px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.subscription-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

.plan-card {
  appearance: none;
  position: relative;
  display: flex;
  flex-direction: column;
  text-align: left;
  padding: 16px 16px 14px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.90);
  border: 1.5px solid rgba(60, 60, 67, 0.08);
  cursor: pointer;
  min-width: 0;
  transition: border-color 0.18s @ease-ios, background-color 0.18s @ease-ios, box-shadow 0.18s @ease-ios, transform 0.16s @ease-ios;

  .radio-check {
    top: 16px;
    right: 14px;
    transform: none;
  }

  &:hover {
    background: #ffffff;
    border-color: rgba(88, 86, 214, 0.30);
    transform: translateY(-1px);
  }

  &.active {
    background: linear-gradient(180deg, rgba(244, 243, 255, 0.88) 0%, #ffffff 68%);
    border-color: var(--ios-indigo, #5856d6);
    box-shadow: 0 8px 20px -12px rgba(88, 86, 214, 0.38);

    .plan-price {
      color: var(--ios-indigo, #5856d6);
    }

    .plan-select-text {
      color: var(--ios-indigo, #5856d6);
      font-weight: 600;
    }
  }
}

.plan-card-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
  padding-right: 28px;
}

.tag-pill {
  display: inline-flex;
  align-items: center;
  height: 22px;
  padding: 0 8px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;

  &.blue {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }

  &.indigo {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    color: var(--ios-indigo, #5856d6);
  }

  &.green {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    color: var(--ios-green, #248a3d);
  }
}

.plan-name {
  font-size: 16px;
  font-weight: 700;
  letter-spacing: -0.015em;
  color: var(--ios-label-primary, #1c1c1e);
  margin-bottom: 8px;
  word-break: break-word;
}

.plan-price-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 12px;
}

.plan-price {
  display: inline-flex;
  align-items: baseline;
  gap: 2px;
  color: var(--ios-label-primary, #1c1c1e);

  .sym {
    font-size: 14px;
    font-weight: 600;
  }

  .num {
    font-size: 24px;
    font-weight: 750;
    letter-spacing: -0.03em;
  }
}

.plan-cycle {
  font-size: 12px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-weight: 500;
  white-space: nowrap;
}

.plan-specs {
  margin-top: auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 6px 10px;
  padding-top: 10px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  font-size: 12px;
  color: var(--ios-label-secondary, #48484a);
  font-weight: 500;
}

.plan-select-text {
  font-size: 11.5px;
  color: var(--ios-label-quaternary, #8e8e93);
}

/* 支付方式与确认汇总 */
.checkout-panel {
  padding-top: 18px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.pay-methods {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.method-item {
  appearance: none;
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 48px;
  padding: 0 38px 0 14px;
  border-radius: 12px;
  background: rgba(118, 118, 128, 0.055);
  border: 1.5px solid transparent;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  cursor: pointer;
  transition: background-color 0.18s @ease-ios, border-color 0.18s @ease-ios, box-shadow 0.18s @ease-ios;

  .brand-icon {
    font-size: 20px;
    flex-shrink: 0;
  }

  &:hover {
    background: rgba(255, 255, 255, 0.88);
    border-color: var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  &.active {
    background: #ffffff;
    border-color: var(--ios-blue, #007aff);
    box-shadow: 0 6px 14px -10px rgba(0, 122, 255, 0.30);
  }
}

.checkout-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px 16px;
  padding: 14px 16px;
  border-radius: 14px;
  background: rgba(118, 118, 128, 0.055);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.checkout-summary {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.checkout-summary-top {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}

.checkout-summary-label {
  font-size: 12.5px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.checkout-summary-amount {
  font-size: 22px;
  font-weight: 750;
  letter-spacing: -0.025em;
  color: var(--ios-label-primary, #1c1c1e);
}

.checkout-summary-detail {
  font-size: 12px;
  color: var(--ios-label-secondary, #48484a);
  word-break: break-word;
}

.checkout-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.submit-btn {
  height: 44px;
  padding: 0 22px;
  border-radius: 12px;
  border: none;
  font-size: 14.5px;
  font-weight: 600;
  background: linear-gradient(180deg, #1b88ff 0%, #007aff 100%);
  box-shadow: 0 8px 18px -8px rgba(0, 122, 255, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.28);

  &:hover,
  &:focus {
    background: linear-gradient(180deg, #0a7cff 0%, #0066d6 100%);
  }

  &.theme-indigo {
    background: linear-gradient(180deg, #6b69e2 0%, #5856d6 100%);
    box-shadow: 0 8px 18px -8px rgba(88, 86, 214, 0.54), inset 0 1px 0 rgba(255, 255, 255, 0.28);

    &:hover,
    &:focus {
      background: linear-gradient(180deg, #5f5dd8 0%, #4745c2 100%);
    }
  }
}

.sync-btn {
  height: 44px;
  padding: 0 16px;
  border-radius: 12px;
  font-weight: 600;
}

/* =========================================================================
   右侧辅助栏：支付说明与客服支持
   ========================================================================= */
.side-info-card {
  padding: 18px 18px 20px;
  min-width: 0;
}

.side-head {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-bottom: 12px;
  margin-bottom: 14px;
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

  .side-head-icon {
    font-size: 16px;
    color: var(--ios-blue, #007aff);
  }

  h3 {
    margin: 0;
    font-size: 15px;
    font-weight: 650;
    color: var(--ios-label-primary, #1c1c1e);
  }
}

.guide-steps {
  display: flex;
  flex-direction: column;
  gap: 11px;
  margin-bottom: 16px;
}

.step-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.step-num {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  color: var(--ios-blue, #007aff);
  font-size: 11.5px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 1px;
}

.step-text {
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.5;
}

.arrival-reminder {
  padding: 12px 13px;
  border-radius: 12px;
  background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
  border: 0.5px solid rgba(255, 149, 0, 0.22);
  margin-bottom: 14px;

  p {
    margin: 0;
    font-size: 12px;
    color: var(--ios-label-secondary, #48484a);
    line-height: 1.48;
  }
}

.reminder-head {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
  font-weight: 650;
  color: var(--ios-orange, #c96a00);
  margin-bottom: 4px;
}

.support-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.support-row {
  appearance: none;
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 9px 11px;
  border-radius: 12px;
  background: rgba(118, 118, 128, 0.055);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  text-align: left;
  cursor: pointer;
  transition: background-color 0.16s @ease-ios;

  &:hover:not(:disabled) {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.10));
  }

  &:disabled {
    cursor: default;
  }
}

.support-icon {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;

  &.wechat {
    background: rgba(7, 193, 96, 0.12);
    color: #07c160;
  }

  &.qq {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }
}

.support-meta {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.support-label {
  font-size: 11px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.support-val {
  font-size: 13px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.copy-hint {
  font-size: 11px;
  font-weight: 600;
  color: var(--ios-blue, #007aff);
  flex-shrink: 0;
}

/* =========================================================================
   公共当前订单状态条
   ========================================================================= */
.order-alert-wrapper {
  min-width: 0;
}

.order-alert {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 12px;
  padding: 13px 16px;
  border-radius: 14px;
  background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
  border: 0.5px solid rgba(255, 149, 0, 0.24);
  box-shadow: var(--ios-shadow-card);

  &.paid {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    border-color: rgba(52, 199, 89, 0.24);

    .alert-icon {
      color: var(--ios-green, #248a3d);
    }
  }

  &.failed,
  &.closed {
    background: var(--ios-red-tint, rgba(255, 59, 48, 0.10));
    border-color: rgba(255, 59, 48, 0.22);

    .alert-icon {
      color: var(--ios-red, #d70015);
    }
  }
}

.alert-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.78);
  color: var(--ios-orange, #c96a00);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}

.alert-content {
  flex: 1 1 220px;
  min-width: 0;
}

.alert-title {
  font-size: 13px;
  font-weight: 650;
  color: var(--ios-label-primary, #1c1c1e);
  word-break: break-all;
}

.alert-desc {
  margin-top: 2px;
  font-size: 12px;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.45;
}

.status-text,
.amount-text {
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
}

.alert-sync-btn {
  font-weight: 600;
  padding: 0 8px;
}

/* =========================================================================
   常驻下半区：充值记录（桌面表格 + 手机端整洁订单卡片）
   ========================================================================= */
.records-card {
  padding: 18px 20px 16px;
  min-width: 0;
}

.records-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
  padding-bottom: 14px;
  margin-bottom: 6px;
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.records-title-group {
  h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: var(--ios-label-primary, #1c1c1e);
  }

  p {
    margin: 2px 0 0;
    font-size: 12.5px;
    color: var(--ios-label-tertiary, #6e6e73);
  }
}

.refresh-circle-btn {
  background: rgba(118, 118, 128, 0.06);
  border-color: var(--ios-hairline, rgba(60, 60, 67, 0.10));
  color: var(--ios-label-secondary, #48484a);
}

.money-cell {
  display: flex;
  flex-direction: column;
  font-variant-numeric: tabular-nums;
  line-height: 1.35;

  .cny {
    font-weight: 650;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .usd {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
  }
}

.channel-cell {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-secondary, #48484a);
  white-space: nowrap;

  &.paid {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    color: var(--ios-green, #248a3d);

    .dot {
      background: var(--ios-green-dot, #34c759);
    }
  }

  &.pending {
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    color: var(--ios-orange, #c96a00);

    .dot {
      background: var(--ios-orange-dot, #ff9500);
    }
  }

  &.failed {
    background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
    color: var(--ios-red, #d70015);

    .dot {
      background: var(--ios-red-dot, #ff3b30);
    }
  }

  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
  }
}

.time-text {
  font-size: 12px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.premium-table {
  /deep/ .ant-table {
    background: transparent;
  }

  /deep/ .ant-table-thead > tr > th {
    background: transparent;
    border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
    font-weight: 600;
  }

  /deep/ .ant-table-tbody > tr > td {
    border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  /deep/ .ant-table-tbody > tr:hover > td {
    background: rgba(118, 118, 128, 0.035);
  }
}

/* 手机端订单卡片列表 */
.mobile-orders-wrap {
  padding-top: 8px;
}

.mobile-orders-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 28px 12px;
  font-size: 13px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.mobile-order-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.m-order-card {
  padding: 13px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.88);
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.m-order-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.m-order-mid {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
}

.m-order-cny {
  font-size: 17px;
  font-weight: 700;
  color: var(--ios-label-primary, #1c1c1e);
}

.m-order-credit {
  font-size: 12.5px;
  color: var(--ios-label-secondary, #48484a);
  text-align: right;
  word-break: break-word;
}

.m-order-meta {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding-top: 8px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  font-size: 11.5px;
  color: var(--ios-label-tertiary, #6e6e73);
}

.m-order-meta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.order-no-btn {
  appearance: none;
  border: 0;
  background: transparent;
  padding: 0;
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 11.5px;
  font-weight: 500;
  cursor: pointer;
  text-align: right;
  word-break: break-all;

  &:hover {
    color: var(--ios-blue, #007aff);
  }
}

.m-order-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  padding-top: 2px;

  /deep/ .ant-btn-link {
    padding: 0 6px;
    height: 26px;
    font-size: 12.5px;
  }
}

.mobile-pagination {
  margin-top: 14px;
  display: flex;
  justify-content: center;
}

/* =========================================================================
   微信安全支付弹窗 (简洁白瓷 iOS 质感)
   ========================================================================= */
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
  padding: 4px 0;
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

/* 轻微淡入淡出 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter,
.fade-leave-to {
  opacity: 0;
}

/* =========================================================================
   响应式适配（平板 & 手机端 <= 768px）
   ========================================================================= */
@media (max-width: 1080px) {
  .detail-layout {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 768px) {
  .recharge-page {
    gap: 14px;
  }

  .page-header-card {
    padding: 14px;
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
    border-radius: 16px;
  }

  .page-title {
    font-size: 18px;
  }

  .header-right {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }

  .header-assets {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    width: 100%;
  }

  .asset-pill {
    padding: 7px 9px 7px 7px;
    gap: 7px;
  }

  .asset-pill-value {
    font-size: 12.5px;
  }

  .ios-segmented {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    width: 100%;
  }

  .mode-gateway-card {
    padding: 20px 14px 16px;
    border-radius: 16px;
  }

  .gateway-header {
    margin-bottom: 18px;
  }

  .gateway-title {
    font-size: 21px;
  }

  .gateway-subtitle {
    font-size: 13px;
  }

  .choice-grid {
    grid-template-columns: minmax(0, 1fr);
    gap: 14px;
  }

  .choice-card {
    padding: 18px 16px;
    border-radius: 18px;
  }

  .choice-ribbon {
    top: 14px;
    right: 14px;
  }

  .choice-desc {
    min-height: 0;
  }

  .gateway-footnote {
    flex-direction: column;
    align-items: flex-start;
  }

  .detail-main-card {
    padding: 14px 14px 16px;
    border-radius: 16px;
  }

  .topbar-divider {
    display: none;
  }

  .detail-topbar {
    padding-bottom: 12px;
    margin-bottom: 14px;
  }

  .sub-type-grid,
  .subscription-grid,
  .pay-methods {
    grid-template-columns: minmax(0, 1fr);
  }

  .pricing-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    column-gap: 10px;
    row-gap: 18px;
  }

  .custom-input-row {
    grid-template-columns: minmax(0, 1fr);
    gap: 8px;
  }

  .conversion-arrow {
    margin: 0 auto;
    transform: rotate(90deg);
  }

  .checkout-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .checkout-actions {
    flex-direction: column;
    width: 100%;
  }

  .submit-btn,
  .sync-btn {
    width: 100%;
  }

  .order-alert {
    padding: 12px 13px;
    align-items: flex-start;
  }

  .records-card {
    padding: 14px 14px 12px;
    border-radius: 16px;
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
  .header-assets {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
