<template>
  <div class="billing-usage-page">
    
    <!-- Wallet Dashboard Header (3-Zone Zero-Squeeze Layout) -->
    <div class="wallet-header">
      <!-- Zone 1: Signature Carbon-Sapphire Balance Card -->
      <div class="tech-carbon-card wallet-main-card">
        <div class="wallet-content">
          <div class="wallet-top-bar">
            <span class="wallet-label">活跃账户余额</span>
            <span class="wallet-live-pill">实时毫秒级扣费</span>
          </div>
          <div class="wallet-balance">
            <span class="currency">$</span>
            <span class="amount">{{ formatBalance(userInfo.balance) }}</span>
          </div>
          <div class="wallet-bottom-bar">
            <span class="wallet-sub-note">美元余额按实际 Token 结算</span>
            <div class="wallet-actions" v-if="onlineRechargeEnabled">
              <a-button type="primary" class="topup-btn" @click="$router.push('/user/recharge')">
                <a-icon type="plus-circle" /> 立即充值
              </a-button>
            </div>
          </div>
        </div>
      </div>

      <!-- Zone 2: Clean 2x2 Typographic Stats Matrix -->
      <div class="stats-matrix-card">
        <div class="stats-matrix-head">
          <span class="matrix-title">统计摘要</span>
          <span class="matrix-scope-pill">近 30 日口径</span>
        </div>
        <div class="stats-grid">
          <div class="stat-mini-card">
            <div class="stat-l">周期请求数</div>
            <div class="stat-v">{{ formatNumber(summary.total_requests) }}</div>
          </div>
          <div class="stat-mini-card">
            <div class="stat-l">周期消费额</div>
            <div class="stat-v">${{ summary.total_cost.toFixed(4) }}</div>
          </div>
          <div class="stat-mini-card">
            <div class="stat-l">调用成功率</div>
            <div class="stat-v is-green">{{ successRate }}%</div>
          </div>
          <div class="stat-mini-card">
            <div class="stat-l">累计 Token</div>
            <div class="stat-v">{{ formatNumber(userInfo.total_tokens || summary.total_tokens) }}</div>
          </div>
        </div>
      </div>

      <!-- Zone 3: Image Credit Card (Zero-Squeeze Single-Line Pills) -->
      <div class="image-credit-card">
        <div class="card-content">
          <div class="card-header">
            <span class="card-title">图片积分账户</span>
            <span class="credit-badge">独立计费</span>
          </div>
          <div class="image-credit-balance-row">
            <span class="label">当前可用积分</span>
            <span class="value">{{ formatNumber(userInfo.image_credit_balance || 0) }}</span>
          </div>
          <div class="credit-tiers-row">
            <div class="credit-tier">
              <span class="tier-res">1K 标准</span>
              <span class="tier-val">0.5 积分</span>
            </div>
            <div class="credit-tier">
              <span class="tier-res">2K 高清</span>
              <span class="tier-val">1.0 积分</span>
            </div>
            <div class="credit-tier">
              <span class="tier-res">4K 超清</span>
              <span class="tier-val">2.0 积分</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Subscription Package Card -->
      <div v-if="subscriptionSummary.subscription_type && subscriptionSummary.subscription_type !== 'balance'"
           class="package-card">
        <div class="card-content">
          <div class="card-header">
            <a-icon :type="subscriptionSummary.plan_kind === 'daily_quota' ? 'dashboard' : 'crown'" class="package-icon" />
            <span class="card-title">{{ subscriptionSummary.plan_name || '当前套餐' }}</span>
          </div>
          <div class="package-info">
            <div class="info-item">
              <span class="label">模式</span>
              <span class="val">{{ subscriptionModeText }}</span>
            </div>
            <div class="info-item" v-if="subscriptionSummary.end_time">
              <span class="label">到期</span>
              <span class="val">{{ formatTime(subscriptionSummary.end_time).split(' ')[0] }}</span>
            </div>
            <div class="info-item refresh-time" v-if="subscriptionNextRefreshAt">
              <span class="label">下次刷新</span>
              <span class="val">{{ formatBeijingDateTime(subscriptionNextRefreshAt) }}</span>
            </div>
            <div class="info-item highlight" v-if="subscriptionSummary.current_cycle">
              <span class="label">剩余</span>
              <span class="val">{{ formatQuotaAmount(subscriptionSummary.current_cycle.remaining_amount, subscriptionSummary.quota_metric).split(' ')[0] }}</span>
            </div>
          </div>
          <div v-if="subscriptionCanChooseRefreshPeriod" class="refresh-period-setting">
            <div class="refresh-period-heading">
              <div class="refresh-period-title">
                <a-icon type="setting" />
                <span>选择刷新周期</span>
              </div>
              <span class="refresh-period-once">仅可设置一次</span>
            </div>
            <p class="refresh-period-description">
              将每日额度合并到所选周期内使用，适合需要集中调用模型的场景。
            </p>
            <a-radio-group
              class="refresh-period-options"
              size="small"
              :disabled="periodSaving"
              :value="pendingRefreshPeriodDays"
              @change="handleRefreshPeriodChange"
            >
              <a-radio-button v-for="days in subscriptionRefreshPeriodOptions" :key="days" :value="days">
                <span class="refresh-period-days">{{ days }}</span>
                <span class="refresh-period-unit">天</span>
              </a-radio-button>
            </a-radio-group>
            <div class="refresh-period-note">
              <a-icon type="info-circle" />
              <span>设置后立即生效，下一次只能在新套餐开通后重新选择。</span>
            </div>
          </div>
          <div v-else-if="subscriptionRefreshPeriodDays" class="refresh-period-selected">
            <div class="refresh-period-selected-heading">
              <div class="refresh-period-title">
                <a-icon type="check-circle" />
                <span>刷新周期已设置</span>
              </div>
              <span class="refresh-period-locked">已锁定</span>
            </div>
            <div class="refresh-period-selected-value">每 {{ subscriptionRefreshPeriodDays }} 天刷新一次</div>
            <p class="refresh-period-description">当前套餐的额度会按这个周期重新刷新，设置后不可修改。</p>
          </div>
        </div>
      </div>
      <div v-if="subscriptionSummary.bonus_grants && subscriptionSummary.bonus_grants.length" class="package-card bonus-package-card">
        <div class="card-content">
          <div class="card-header">
            <a-icon type="gift" class="package-icon" />
            <span class="card-title">额外赠送套餐</span>
          </div>
          <div v-for="grant in subscriptionSummary.bonus_grants" :key="grant.grant_id" class="bonus-grant-row">
            <div class="bonus-grant-title">
              <span>赠送批次 #{{ grant.grant_id }}</span>
              <span class="bonus-models">模型：{{ formatBonusModels(grant) }}</span>
            </div>
            <div class="bonus-grant-meta">
              <span>每日 {{ formatBonusUsd(grant.daily_quota_usd) }}</span>
              <span>已用 {{ formatBonusUsd(grant.used_amount_usd) }}</span>
              <span class="highlight-text">剩余 {{ formatBonusUsd(grant.remaining_amount_usd) }}</span>
              <span>到期 {{ formatTime(grant.end_time).split(' ')[0] }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Content Section -->
    <div class="content-section">
      <div class="section-header">
        <div class="section-title-group">
          <h2 class="section-title">账单与用量</h2>
          <p class="section-subtitle">
            {{ activeTab === 'stats' ? '按周期查看模型请求分布、Token 消耗与费用趋势' : '查看所有 AI 模型的调用明细与实时扣费过程' }}
          </p>
        </div>
        <div class="section-actions">
          <div class="ios-view-segmented" role="tablist" aria-label="账单与用量视图切换">
            <button
              type="button"
              role="tab"
              class="seg-item"
              :class="{ active: activeTab === 'logs' }"
              :aria-selected="activeTab === 'logs'"
              @click="switchTab('logs')"
            >
              <a-icon type="unordered-list" />
              <span>请求明细</span>
            </button>
            <button
              type="button"
              role="tab"
              class="seg-item"
              :class="{ active: activeTab === 'stats' }"
              :aria-selected="activeTab === 'stats'"
              @click="switchTab('stats')"
            >
              <a-icon type="pie-chart" />
              <span>消耗统计</span>
            </button>
          </div>
          <a-button shape="circle" icon="reload" @click="refreshAll" :loading="refreshing" class="refresh-btn" />
        </div>
      </div>

      <a-card v-show="activeTab === 'logs'" class="premium-table-card" :bordered="false">
        <!-- Filter Bar -->
        <div class="filter-toolbar">
          <div class="filter-group">
            <a-select
              v-model="statusFilter"
              placeholder="请求状态"
              allowClear
              class="custom-select"
              @change="onFilterChange"
            >
              <a-select-option value="success"><span class="dot-status success"></span> 成功</a-select-option>
              <a-select-option value="error"><span class="dot-status error"></span> 失败</a-select-option>
              <a-select-option value="timeout"><span class="dot-status warning"></span> 超时</a-select-option>
            </a-select>

            <a-range-picker
              v-model="dateRange"
              :placeholder="['开始', '结束']"
              format="YYYY-MM-DD"
              class="custom-range-picker"
              @change="onFilterChange"
              allowClear
            />
          </div>
          <div class="total-count-tag">
            共查询到 <strong>{{ pagination.total }}</strong> 条对账记录
          </div>
        </div>

        <!-- Desktop Table -->
      <a-table
        v-if="!isMobile"
        :columns="columns"
        :data-source="logs"
        :loading="loading"
        :pagination="pagination"
        @change="handleTableChange"
        :expanded-row-keys="expandedRowKeys"
        :custom-row="customRow"
        :expand-icon-column-index="-1"
        :expand-icon-as-cell="false"
        row-key="id"
        size="middle"
        :scroll="{ x: 1460 }"
        class="custom-table"
      >
          <template slot="expandedRowRender" slot-scope="record">
            <div class="compact-expand-panel">
              <template v-if="isImageRequest(record)">
                <div class="compact-expand-line">
                  <span class="compact-expand-label">用量</span>
                  <span class="compact-expand-metric compact-expand-metric--image">{{ getImageCountDisplay(record) }} 张</span>
                  <span class="compact-expand-metric compact-expand-metric--image">{{ getImageSizeLabel(record) }}</span>
                  <span class="compact-expand-metric compact-expand-metric--total">{{ formatNumber(getImageCreditsDisplay(record)) }} 图片积分</span>
                </div>
                <div class="compact-expand-line">
                  <span class="compact-expand-label">计费过程</span>
                  <span class="compact-expand-metric">{{ getImageSizeLabel(record) }} × {{ getImageCountDisplay(record) }} 张 × {{ formatNumber(getImageUnitCredits(record)) }} 积分/张</span>
                  <strong class="compact-expand-metric compact-expand-metric--total">总计 {{ formatNumber(getImageCreditsDisplay(record)) }} 积分</strong>
                </div>
              </template>
              <template v-else>
              <div class="compact-expand-line">
                <span class="compact-expand-label">用量</span>
                <span class="compact-expand-metric">入 {{ formatNumber(getBillableInputTokens(record)) }}</span>
                <span class="compact-expand-metric">出 {{ formatNumber(record.output_tokens || 0) }}</span>
                <span v-if="getBillableCacheReadTokens(record) > 0" class="compact-expand-metric compact-expand-metric--cache">缓存读 {{ formatNumber(getBillableCacheReadTokens(record)) }}</span>
                <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-metric compact-expand-metric--cache-create">缓存建 {{ formatNumber(record.upstream_cache_creation_input_tokens || 0) }}</span>
                <span class="compact-expand-metric compact-expand-metric--total">合计 {{ formatNumber(record.total_tokens || 0) }}</span>
              </div>
              <div class="compact-expand-line">
                <span class="compact-expand-label">日志详情</span>
                <span class="compact-expand-meta">输入价格 ${{ formatPrice(record.input_price_per_million_snapshot) }} / 1M tokens</span>
                <span class="compact-expand-meta">补全价格 ${{ formatPrice(record.output_price_per_million_snapshot) }} / 1M tokens</span>
                <span v-if="getBillableCacheReadTokens(record) > 0 || record.upstream_cache_creation_input_tokens > 0" class="compact-expand-meta">缓存读取价格 ${{ formatPrice(getCacheReadPricePerMillion(record)) }} / 1M tokens</span>
                <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-meta">缓存创建价格 ${{ formatPrice(getCacheCreationPricePerMillion(record)) }} / 1M tokens</span>
                <span class="compact-expand-meta">基础价格倍率 {{ formatMultiplier(record.price_multiplier_snapshot) }}</span>
                <span class="compact-expand-meta">综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(record)) }}</span>
                <a-tag v-if="isFastMode(record)" color="orange" class="fast-detail-tag">Fast 模式 x{{ formatMultiplier(getFastPriceMultiplier(record)) }}</a-tag>
                <a-tag v-if="isLongContext(record)" color="red" class="fast-detail-tag">计费上下文 x{{ formatMultiplier(getContextPriceMultiplier(record)) }}</a-tag>
              </div>
              <div class="compact-expand-line">
                <span class="compact-expand-label">计费过程</span>
                <span class="compact-expand-metric">输入 {{ formatNumber(getBillableInputTokens(record)) }} × ${{ formatPrice(record.input_price_per_million_snapshot) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.input_cost || 0) }}</span>
                <span class="compact-expand-metric">输出 {{ formatNumber(record.output_tokens || 0) }} × ${{ formatPrice(record.output_price_per_million_snapshot) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.output_cost || 0) }}</span>
                <span v-if="getBillableCacheReadTokens(record) > 0" class="compact-expand-metric compact-expand-metric--cache">缓存 {{ formatNumber(getBillableCacheReadTokens(record)) }} × ${{ formatPrice(getCacheReadPricePerMillion(record)) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.cache_read_cost || 0) }}</span>
                <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-metric compact-expand-metric--cache-create">缓存创建 {{ formatNumber(getBillableCacheCreationTokens(record)) }} × ${{ formatPrice(getCacheCreationPricePerMillion(record)) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.cache_creation_cost || 0) }}</span>
                <strong class="compact-expand-metric compact-expand-metric--total">总计 ${{ formatCurrency(record.total_cost || 0) }}</strong>
              </div>
              </template>
            </div>
          </template>

          <!-- 模型列 -->
          <template slot="col_model" slot-scope="text, record">
            <div class="model-cell">
              <div
                v-if="getModelLogo(getDisplayModel(record))"
                class="model-avatar-mini is-brand"
                :class="getModelLogo(getDisplayModel(record)).cls"
              >
                <img
                  :src="getModelLogo(getDisplayModel(record)).src"
                  :alt="getModelLogo(getDisplayModel(record)).label"
                  class="model-brand-logo"
                />
              </div>
              <div v-else class="model-avatar-mini" :style="{ background: getAvatarBg(getDisplayModel(record)) }">{{ getDisplayModel(record).charAt(0).toUpperCase() }}</div>
              <span class="model-name-text">{{ getDisplayModel(record) }}</span>
            </div>
          </template>

          <!-- 用量列 -->
          <template slot="col_tokens" slot-scope="text, record">
            <div v-if="isImageRequest(record)" class="token-viz image-viz">
              <div class="viz-row">
                <span class="viz-main">{{ formatNumber(getImageCreditsDisplay(record)) }} 积分</span>
                <span class="viz-sub">{{ getImageUsageSummary(record) }}</span>
              </div>
              <div class="viz-tags">
                <span class="v-tag purple">{{ getImageSizeLabel(record) }}</span>
                <span class="v-tag gray">{{ getImageUnitCreditText(record) }}</span>
                <span class="v-tag gray">{{ getRequestTypeText(record) }}</span>
              </div>
            </div>
            <div v-else class="token-viz">
              <div class="viz-bar">
                <div class="v-part input" :style="{ width: getTokenPercent(getBillableInputTokens(record), record.total_tokens) }"></div>
                <div v-if="getBillableCacheReadTokens(record) > 0" class="v-part cache" :style="{ width: getTokenPercent(getBillableCacheReadTokens(record), record.total_tokens) }"></div>
                <div class="v-part output" :style="{ width: getTokenPercent(record.output_tokens, record.total_tokens) }"></div>
              </div>
              <div class="viz-row">
                <span class="viz-item"><i class="dot i"></i> 输入 {{ formatNumber(getBillableInputTokens(record)) }}</span>
                <span class="viz-item"><i class="dot o"></i> 输出 {{ formatNumber(record.output_tokens || 0) }}</span>
                <span class="viz-total">{{ formatNumber(record.total_tokens || 0) }} <small>Token</small></span>
              </div>
              <div v-if="record.quota_metric" class="quota-usage-row">
                套餐累计 {{ formatQuotaAmount(record.quota_consumed_amount, record.quota_metric) }}
                <span v-if="record.quota_cycle_date"> / 周期 {{ record.quota_cycle_date }}</span>
              </div>
              <!-- Technology Badges (Cache/Compression) -->
              <div class="tech-badges" v-if="hasPromptCacheUsage(record)">
                <a-tooltip title="上游 Prompt 缓存读取">
                  <span v-if="getBillableCacheReadTokens(record) > 0" class="t-badge blue">缓存读取 {{ formatNumberShort(getBillableCacheReadTokens(record)) }}</span>
                </a-tooltip>
                <a-tooltip title="上游 Prompt 缓存创建">
                  <span v-if="record.upstream_cache_creation_input_tokens > 0" class="t-badge gray">缓存创建 {{ formatNumberShort(record.upstream_cache_creation_input_tokens) }}</span>
                </a-tooltip>
                <a-tooltip v-if="isFastMode(record)" :title="`Fast 模式（service_tier=${record.service_tier || 'priority'}），价格 x${formatMultiplier(getFastPriceMultiplier(record))}`">
                  <span class="t-badge purple">Fast x{{ formatMultiplier(getFastPriceMultiplier(record)) }}</span>
                </a-tooltip>
                <a-tooltip v-if="isLongContext(record)" :title="`计费上下文（输入+输出+缓存读取）${formatNumber(getContextTokens(record))} tok 超过 ${formatNumber(getContextThreshold(record))} tok，价格 x${formatMultiplier(getContextPriceMultiplier(record))}`">
                  <span class="t-badge purple">计费上下文 x{{ formatMultiplier(getContextPriceMultiplier(record)) }}</span>
                </a-tooltip>
              </div>
            </div>
          </template>

          <!-- 计费列 -->
        <template slot="col_cost" slot-scope="text, record">
          <div class="cost-cell">
            <div v-if="isImageRequest(record)" class="price-container image-price-container">
              <span class="price image">{{ formatNumber(getImageCreditsDisplay(record)) }} 积分</span>
              <span class="billing-mode image">{{ getImageSizeLabel(record) }}</span>
            </div>
            <template v-else-if="text">
              <a-tooltip placement="left">
                <template slot="title">
                  <div class="cost-tooltip-content">
                    <div class="tooltip-line">输入: {{ formatNumber(getBillableInputTokens(record)) }} × ${{ formatPrice(getEffectiveInputPricePerMillion(record)) }} / 1M = ${{ formatCurrency(record.input_cost || 0) }}</div>
                    <div class="tooltip-line">输出: {{ formatNumber(record.output_tokens || 0) }} × ${{ formatPrice(getEffectiveOutputPricePerMillion(record)) }} / 1M = ${{ formatCurrency(record.output_cost || 0) }}</div>
                    <div v-if="getBillableCacheReadTokens(record) > 0" class="tooltip-line cache">缓存: {{ formatNumber(getBillableCacheReadTokens(record)) }} × ${{ formatPrice(getCacheReadPricePerMillion(record)) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} / 1M = ${{ formatCurrency(record.cache_read_cost || 0) }}</div>
                    <div v-if="record.upstream_cache_creation_input_tokens > 0" class="tooltip-line cache">缓存创建: {{ formatNumber(getBillableCacheCreationTokens(record)) }} × ${{ formatPrice(getCacheCreationPricePerMillion(record)) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} / 1M = ${{ formatCurrency(record.cache_creation_cost || 0) }}</div>
                    <div v-if="isFastMode(record)" class="tooltip-line fast">Fast 模式: x{{ formatMultiplier(getFastPriceMultiplier(record)) }}</div>
                    <div v-if="isLongContext(record)" class="tooltip-line fast">计费上下文: 输入 + 输出 + 缓存读取 = {{ formatNumber(getContextTokens(record)) }} tok &gt; {{ formatNumber(getContextThreshold(record)) }} tok，x{{ formatMultiplier(getContextPriceMultiplier(record)) }}</div>
                    <div class="tooltip-line">综合倍率: x{{ formatMultiplier(getEffectivePriceMultiplier(record)) }}</div>
                  </div>
                </template>
                <div class="price-container">
                  <span class="price token">-${{ Math.abs(text || 0).toFixed(6) }}</span>
                  <span class="billing-mode" :class="{ 'fast': isFastMode(record) }">
                    {{ isFastMode(record) ? 'Fast' : '普通' }}
                  </span>
                </div>
              </a-tooltip>
            </template>
            <span v-else-if="isAccountingFailureAfterSuccess(record)" class="price free">记账异常</span>
            <span v-else class="price free">FREE</span>
          </div>
        </template>

        <!-- 状态列 -->
        <template slot="col_status" slot-scope="text, record">
          <div class="status-indicator" :class="text" @click.stop="handleStatusClick(record)">
            <span class="status-dot"></span>
            <span class="status-text">{{ getStatusLabel(text) }}</span>
          </div>
        </template>

          <!-- 响应时间列 -->
          <template slot="col_rt" slot-scope="text">
            <div class="rt-cell" :class="getRtClass(text)">
              <span class="rt-val">{{ formatResponseTime(text) }}</span>
              <span class="rt-unit">s</span>
              <div class="rt-bar" :style="{ width: Math.min((text/10000)*100, 100) + '%' }"></div>
            </div>
          </template>

          <!-- 时间列 -->
          <template slot="col_time" slot-scope="text">
            <div class="time-cell">
              <div class="t-date">{{ formatDate(text) }}</div>
              <div class="t-time">{{ formatTimeOnly(text) }}</div>
            </div>
          </template>
        </a-table>

        <!-- Mobile Log Cards (<= 768px) -->
        <a-spin v-else :spinning="loading" class="mobile-logs-spin">
          <div v-if="logs.length" class="mobile-log-list">
            <div
              v-for="record in logs"
              :key="record.id"
              class="mobile-log-card"
              :class="{ 'is-expanded': expandedRowKeys[0] === record.id }"
              @click="toggleExpandedRow(record)"
            >
              <div class="ml-head">
                <div class="model-cell">
                  <div
                    v-if="getModelLogo(getDisplayModel(record))"
                    class="model-avatar-mini is-brand"
                    :class="getModelLogo(getDisplayModel(record)).cls"
                  >
                    <img
                      :src="getModelLogo(getDisplayModel(record)).src"
                      :alt="getModelLogo(getDisplayModel(record)).label"
                      class="model-brand-logo"
                    />
                  </div>
                  <div v-else class="model-avatar-mini" :style="{ background: getAvatarBg(getDisplayModel(record)) }">
                    {{ getDisplayModel(record).charAt(0).toUpperCase() }}
                  </div>
                  <div class="ml-model-meta">
                    <span class="model-name-text">{{ getDisplayModel(record) }}</span>
                    <span class="ml-sub-meta">
                      {{ record.group_name_snapshot || '-' }} · {{ formatRequestReasoning(record) }}
                    </span>
                  </div>
                </div>
                <div class="status-indicator" :class="record.status" @click.stop="handleStatusClick(record)">
                  <span class="status-dot"></span>
                  <span class="status-text">{{ getStatusLabel(record.status) }}</span>
                </div>
              </div>

              <div class="ml-body">
                <div class="ml-usage">
                  <template v-if="isImageRequest(record)">
                    <span class="ml-usage-strong is-image">{{ formatNumber(getImageCreditsDisplay(record)) }} 积分</span>
                    <span class="ml-usage-sub">{{ getImageUsageSummary(record) }}</span>
                  </template>
                  <template v-else>
                    <span class="ml-usage-item">入 {{ formatNumber(getBillableInputTokens(record)) }}</span>
                    <span class="ml-usage-item">出 {{ formatNumber(record.output_tokens || 0) }}</span>
                    <span class="ml-usage-strong">{{ formatNumber(record.total_tokens || 0) }} tok</span>
                  </template>
                </div>
                <div class="ml-cost">
                  <template v-if="isImageRequest(record)">
                    <span class="price image">{{ formatNumber(getImageCreditsDisplay(record)) }} 积分</span>
                  </template>
                  <span v-else-if="record.total_cost" class="price token">-${{ Math.abs(record.total_cost || 0).toFixed(6) }}</span>
                  <span v-else-if="isAccountingFailureAfterSuccess(record)" class="price free">记账异常</span>
                  <span v-else class="price free">FREE</span>
                </div>
              </div>

              <div v-if="hasPromptCacheUsage(record) || isFastMode(record) || isLongContext(record)" class="ml-tags">
                <span v-if="getBillableCacheReadTokens(record) > 0" class="t-badge blue">缓存读 {{ formatNumberShort(getBillableCacheReadTokens(record)) }}</span>
                <span v-if="record.upstream_cache_creation_input_tokens > 0" class="t-badge gray">缓存建 {{ formatNumberShort(record.upstream_cache_creation_input_tokens) }}</span>
                <span v-if="isFastMode(record)" class="t-badge orange">Fast x{{ formatMultiplier(getFastPriceMultiplier(record)) }}</span>
                <span v-if="isLongContext(record)" class="t-badge orange">上下文 x{{ formatMultiplier(getContextPriceMultiplier(record)) }}</span>
              </div>

              <div v-if="record.quota_metric" class="quota-usage-row">
                套餐累计 {{ formatQuotaAmount(record.quota_consumed_amount, record.quota_metric) }}
                <span v-if="record.quota_cycle_date"> / 周期 {{ record.quota_cycle_date }}</span>
              </div>

              <div class="ml-foot">
                <div class="ml-time-rt">
                  <span class="ml-time">{{ formatDate(record.created_at) }} {{ formatTimeOnly(record.created_at) }}</span>
                  <span class="ml-rt" :class="getRtClass(record.response_time_ms)">{{ formatResponseTime(record.response_time_ms) }}s</span>
                </div>
                <div class="ml-actions">
                  <span class="ml-expand-hint">{{ expandedRowKeys[0] === record.id ? '收起' : '算费' }}</span>
                  <a-button type="link" size="small" class="ml-detail-btn" @click.stop="handleStatusClick(record)">
                    详情 <a-icon type="right" />
                  </a-button>
                </div>
              </div>

              <!-- 展开的计费过程 -->
              <div v-if="expandedRowKeys[0] === record.id" class="compact-expand-panel mobile-expand" @click.stop>
                <template v-if="isImageRequest(record)">
                  <div class="compact-expand-line">
                    <span class="compact-expand-label">计费过程</span>
                    <span class="compact-expand-metric compact-expand-metric--image">{{ getImageSizeLabel(record) }} × {{ getImageCountDisplay(record) }} 张 × {{ formatNumber(getImageUnitCredits(record)) }} 积分/张</span>
                    <strong class="compact-expand-metric compact-expand-metric--total">总计 {{ formatNumber(getImageCreditsDisplay(record)) }} 积分</strong>
                  </div>
                </template>
                <template v-else>
                  <div class="compact-expand-line">
                    <span class="compact-expand-label">单价</span>
                    <span class="compact-expand-meta">入 ${{ formatPrice(record.input_price_per_million_snapshot) }}/1M</span>
                    <span class="compact-expand-meta">出 ${{ formatPrice(record.output_price_per_million_snapshot) }}/1M</span>
                    <span class="compact-expand-meta">倍率 x{{ formatMultiplier(getEffectivePriceMultiplier(record)) }}</span>
                  </div>
                  <div class="compact-expand-line">
                    <span class="compact-expand-label">计费过程</span>
                    <span class="compact-expand-metric">入 ${{ formatCurrency(record.input_cost || 0) }}</span>
                    <span class="compact-expand-metric">出 ${{ formatCurrency(record.output_cost || 0) }}</span>
                    <span v-if="getBillableCacheReadTokens(record) > 0" class="compact-expand-metric compact-expand-metric--cache">缓读 ${{ formatCurrency(record.cache_read_cost || 0) }}</span>
                    <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-metric compact-expand-metric--cache-create">缓建 ${{ formatCurrency(record.cache_creation_cost || 0) }}</span>
                    <strong class="compact-expand-metric compact-expand-metric--total">总计 ${{ formatCurrency(record.total_cost || 0) }}</strong>
                  </div>
                </template>
              </div>
            </div>

            <div class="mobile-pagination-wrap">
              <a-pagination
                size="small"
                :current="pagination.current"
                :pageSize="pagination.pageSize"
                :total="pagination.total"
                :showTotal="pagination.showTotal"
                @change="handleMobilePageChange"
              />
            </div>
          </div>
          <div v-else-if="!loading" class="mobile-empty-wrap">
            <a-empty description="暂无账单记录" />
          </div>
        </a-spin>
      </a-card>

      <!-- 消耗统计面板（首次切入时按需挂载，完整保留图表与模型明细表） -->
      <div v-if="statsMounted" v-show="activeTab === 'stats'" class="embedded-stats-panel">
        <UsageStats ref="usageStats" embedded />
      </div>
    </div>

    <a-modal
      v-model="detailModalVisible"
      :title="detailModalTitle"
      :width="920"
      :footer="null"
      :getContainer="getModalContainer"
      :bodyStyle="{ padding: '0' }"
      wrapClassName="request-detail-modal"
    >
      <div class="detail-modal-shell">
        <div class="detail-hero">
          <div class="detail-hero-main">
            <div class="detail-title-row">
              <span class="detail-title">{{ detailModalTitle }}</span>
              <a-badge v-if="selectedRecord.status === 'success'" status="success" text="成功" />
              <a-badge v-else-if="selectedRecord.status === 'error' || selectedRecord.status === 'failed'" status="error" text="失败" />
              <a-badge v-else-if="selectedRecord.status === 'timeout'" status="warning" text="超时" />
              <a-badge v-else-if="selectedRecord.status === 'pending'" status="processing" text="处理中" />
              <a-badge v-else status="default" :text="String(selectedRecord.status || '-')" />
              <a-tag v-if="selectedRecord.request_type" class="detail-chip">{{ getRequestTypeText(selectedRecord) }}</a-tag>
            </div>
            <div class="detail-subtitle">
              <div class="detail-subtitle-line">
                <span class="detail-label">请求 ID</span>
                <code class="request-id-code">{{ selectedRecord.request_id || '-' }}</code>
                <a-icon v-if="selectedRecord.request_id" type="copy" class="copy-icon-inline" @click="copyText(selectedRecord.request_id, '请求 ID')" />
              </div>
            </div>
          </div>
          <div class="detail-hero-metrics">
            <div class="hero-metric">
              <span class="hero-metric-label">响应时间</span>
              <span v-if="selectedRecord.response_time_ms != null" class="hero-metric-value" :class="getRtClass(selectedRecord.response_time_ms)">
                {{ formatResponseTime(selectedRecord.response_time_ms) }}<span class="response-time-unit">s</span>
              </span>
              <span v-else class="hero-metric-value text-muted">-</span>
            </div>
            <div class="hero-metric">
              <span class="hero-metric-label">请求时间</span>
              <span class="hero-metric-value">{{ selectedRecord.created_at ? formatTime(selectedRecord.created_at) : '-' }}</span>
            </div>
            <div class="hero-metric">
              <span class="hero-metric-label">计费</span>
              <span class="hero-metric-value">
                <template v-if="isImageRequest(selectedRecord)">{{ formatNumber(getImageCreditsDisplay(selectedRecord)) }} 积分</template>
                <template v-else>${{ formatCurrency(selectedRecord.total_cost || 0) }}</template>
              </span>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <div class="detail-section-title">基础信息</div>
          <div class="detail-grid detail-grid--meta">
            <div class="detail-item">
              <span class="detail-item-label">请求模型 ID</span>
              <a-tag class="model-tag">{{ getDisplayModel(selectedRecord) }}</a-tag>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">请求分组</span>
              <span class="detail-item-value">{{ selectedRecord.group_name_snapshot || '-' }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">思考等级</span>
              <span class="detail-item-value">{{ formatRequestReasoning(selectedRecord) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">请求类型</span>
              <span class="detail-item-value">{{ getRequestTypeText(selectedRecord) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">计费方式</span>
              <span class="detail-item-value">{{ getBillingTypeText(selectedRecord) }}</span>
            </div>
            <div class="detail-item" v-if="selectedRecord.quota_metric">
              <span class="detail-item-label">套餐额度结算</span>
              <span class="detail-item-value">
                {{ formatQuotaAmount(selectedRecord.quota_consumed_amount, selectedRecord.quota_metric) }}
                <span v-if="selectedRecord.quota_cycle_date" class="detail-item-subtext">/ 周期 {{ selectedRecord.quota_cycle_date }}</span>
              </span>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <div class="detail-section-title">用量概览</div>
          <div v-if="isImageRequest(selectedRecord)" class="detail-empty-state">
            <span class="detail-empty-text">{{ getImageUsageSummary(selectedRecord) }}</span>
            <span class="detail-empty-hint">{{ getImageUnitCreditText(selectedRecord) }}</span>
          </div>
          <div v-else class="detail-kpi-grid detail-kpi-grid--user">
            <div class="detail-kpi-card detail-kpi-card--input">
              <span class="detail-kpi-label">输入</span>
              <span class="detail-kpi-value">{{ formatNumber(getBillableInputTokens(selectedRecord)) }}</span>
              <span class="detail-kpi-hint">计费输入 Token</span>
            </div>
            <div class="detail-kpi-card detail-kpi-card--output">
              <span class="detail-kpi-label">输出</span>
              <span class="detail-kpi-value">{{ formatNumber(selectedRecord.output_tokens || 0) }}</span>
              <span class="detail-kpi-hint">输出 Token</span>
            </div>
            <div class="detail-kpi-card detail-kpi-card--total">
              <span class="detail-kpi-label">合计</span>
              <span class="detail-kpi-value">{{ formatNumber(selectedRecord.total_tokens || 0) }}</span>
              <span class="detail-kpi-hint">本次总 Token</span>
            </div>
            <div v-if="getBillableCacheReadTokens(selectedRecord) > 0" class="detail-kpi-card detail-kpi-card--cache">
              <span class="detail-kpi-label">缓存读取</span>
              <span class="detail-kpi-value">{{ formatNumber(getBillableCacheReadTokens(selectedRecord)) }}</span>
              <span class="detail-kpi-hint">按输入 Token 计费</span>
            </div>
          </div>
        </div>

        <div v-if="hasPromptCacheUsage(selectedRecord)" class="detail-section">
          <div class="detail-section-title">缓存信息</div>
          <div class="detail-chip-row">
            <a-tag color="blue">{{ getPromptCacheStatusText(selectedRecord) }}</a-tag>
            <a-tag v-if="getBillableCacheReadTokens(selectedRecord) > 0" color="geekblue">缓存读取 {{ formatNumber(getBillableCacheReadTokens(selectedRecord)) }} tok</a-tag>
            <a-tag v-if="selectedRecord.upstream_cache_creation_input_tokens > 0" color="cyan">缓存创建 {{ formatNumber(selectedRecord.upstream_cache_creation_input_tokens || 0) }} tok</a-tag>
          </div>
        </div>

        <div class="detail-section">
          <div class="detail-section-title">计费详情</div>
          <div v-if="isImageRequest(selectedRecord)" class="billing-panel">
            <div class="billing-price-grid">
              <div class="billing-price-card">
                <span class="billing-price-label">图片积分</span>
                <span class="billing-price-value">{{ formatNumber(getImageCreditsDisplay(selectedRecord)) }}</span>
                <span class="billing-price-hint">本次图片请求扣费</span>
              </div>
              <div class="billing-price-card">
                <span class="billing-price-label">生成数量</span>
                <span class="billing-price-value">{{ getImageCountDisplay(selectedRecord) }}</span>
                <span class="billing-price-hint">张</span>
              </div>
              <div v-if="getImageSizeText(selectedRecord)" class="billing-price-card">
                <span class="billing-price-label">图片尺寸</span>
                <span class="billing-price-value">{{ getImageSizeText(selectedRecord) }}</span>
                <span class="billing-price-hint">请求分辨率</span>
              </div>
              <div class="billing-price-card">
                <span class="billing-price-label">单张计费</span>
                <span class="billing-price-value">{{ formatNumber(getImageUnitCredits(selectedRecord)) }}</span>
                <span class="billing-price-hint">{{ getImageSizeLabel(selectedRecord) }} / 张</span>
              </div>
            </div>
            <div class="billing-formula-list">
              <div class="billing-formula-row">
                <span class="billing-formula-tag">积分</span>
                <span class="billing-formula-text">{{ getImageSizeLabel(selectedRecord) }} × {{ getImageCountDisplay(selectedRecord) }} 张 × {{ formatNumber(getImageUnitCredits(selectedRecord)) }} 积分/张</span>
                <strong class="billing-formula-cost">{{ formatNumber(getImageCreditsDisplay(selectedRecord)) }} 积分</strong>
              </div>
              <div class="billing-total-row">
                <span class="billing-total-label">总计</span>
                <strong class="billing-total-value">{{ formatNumber(getImageCreditsDisplay(selectedRecord)) }} 积分</strong>
              </div>
            </div>
          </div>
          <div v-else class="billing-panel">
            <div v-if="isRequestBilling(selectedRecord)" class="billing-price-grid">
              <div class="billing-price-card">
                <span class="billing-price-label">单次价格</span>
                <span class="billing-price-value">${{ formatPrice(selectedRecord.request_price_snapshot) }}</span>
                <span class="billing-price-hint">/ 次 × 综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(selectedRecord)) }}</span>
              </div>
            </div>
            <div v-else class="billing-price-grid">
              <div class="billing-price-card">
                <span class="billing-price-label">输入单价</span>
                <span class="billing-price-value">${{ formatPrice(selectedRecord.input_price_per_million_snapshot) }}</span>
                <span class="billing-price-hint">/ 1M tokens × 综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(selectedRecord)) }}</span>
              </div>
              <div class="billing-price-card">
                <span class="billing-price-label">输出单价</span>
                <span class="billing-price-value">${{ formatPrice(selectedRecord.output_price_per_million_snapshot) }}</span>
                <span class="billing-price-hint">/ 1M tokens × 综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(selectedRecord)) }}</span>
              </div>
              <div v-if="getBillableCacheReadTokens(selectedRecord) > 0" class="billing-price-card">
                <span class="billing-price-label">缓存读取单价</span>
                <span class="billing-price-value">${{ formatPrice(getCacheReadPricePerMillion(selectedRecord)) }}</span>
                <span class="billing-price-hint">/ 1M tokens × 综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(selectedRecord)) }}</span>
              </div>
              <div v-if="selectedRecord.upstream_cache_creation_input_tokens > 0" class="billing-price-card">
                <span class="billing-price-label">缓存创建单价</span>
                <span class="billing-price-value">${{ formatPrice(getCacheCreationPricePerMillion(selectedRecord)) }}</span>
                <span class="billing-price-hint">/ 1M tokens × 综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(selectedRecord)) }}</span>
              </div>
            </div>
            <div class="billing-formula-list">
              <div v-if="isFastMode(selectedRecord)" class="billing-formula-row billing-formula-row--muted">
                <span class="billing-formula-tag billing-formula-tag--muted">Fast</span>
                <span class="billing-formula-text">service_tier={{ selectedRecord.service_tier || 'priority' }}，价格 x{{ formatMultiplier(getFastPriceMultiplier(selectedRecord)) }}</span>
              </div>
              <div v-if="isLongContext(selectedRecord)" class="billing-formula-row billing-formula-row--muted">
                <span class="billing-formula-tag billing-formula-tag--muted">长上下文</span>
                <span class="billing-formula-text">计费上下文（输入+输出+缓存读取）{{ formatNumber(getContextTokens(selectedRecord)) }} tok &gt; {{ formatNumber(getContextThreshold(selectedRecord)) }} tok，价格 x{{ formatMultiplier(getContextPriceMultiplier(selectedRecord)) }}</span>
              </div>
              <template v-if="isRequestBilling(selectedRecord)">
                <div class="billing-formula-row">
                  <span class="billing-formula-tag">按次</span>
                  <span class="billing-formula-text">1 次 / 请求 × ${{ formatPrice(selectedRecord.request_price_snapshot) }} × 综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(selectedRecord)) }}</span>
                  <strong class="billing-formula-cost">${{ formatCurrency(selectedRecord.total_cost || 0) }}</strong>
                </div>
              </template>
              <template v-else>
                <div class="billing-formula-row">
                  <span class="billing-formula-tag">输入</span>
                  <span class="billing-formula-text">原始 {{ formatNumber(getRawInputTokens(selectedRecord)) }} × Token倍率 {{ formatMultiplier(selectedRecord.token_multiplier_snapshot) }} = {{ formatNumber(getBillableInputTokens(selectedRecord)) }} / 1M × ${{ formatPrice(selectedRecord.input_price_per_million_snapshot) }}</span>
                  <strong class="billing-formula-cost">${{ formatCurrency(selectedRecord.input_cost || 0) }}</strong>
                </div>
                <div class="billing-formula-row">
                  <span class="billing-formula-tag billing-formula-tag--output">输出</span>
                  <span class="billing-formula-text">原始 {{ formatNumber(getRawOutputTokens(selectedRecord)) }} × Token倍率 {{ formatMultiplier(selectedRecord.token_multiplier_snapshot) }} = {{ formatNumber(selectedRecord.output_tokens || 0) }} / 1M × ${{ formatPrice(selectedRecord.output_price_per_million_snapshot) }}</span>
                  <strong class="billing-formula-cost">${{ formatCurrency(selectedRecord.output_cost || 0) }}</strong>
                </div>
                <div v-if="getBillableCacheReadTokens(selectedRecord) > 0" class="billing-formula-row billing-formula-row--cache">
                  <span class="billing-formula-tag billing-formula-tag--cache">缓存</span>
                  <span class="billing-formula-text">原始 {{ formatNumber(getRawCacheReadTokens(selectedRecord)) }} × Token倍率 {{ formatMultiplier(selectedRecord.token_multiplier_snapshot) }} = {{ formatNumber(getBillableCacheReadTokens(selectedRecord)) }} / 1M × ${{ formatPrice(getCacheReadPricePerMillion(selectedRecord)) }}</span>
                  <strong class="billing-formula-cost">${{ formatCurrency(selectedRecord.cache_read_cost || 0) }}</strong>
                </div>
                <div v-if="selectedRecord.upstream_cache_creation_input_tokens > 0" class="billing-formula-row billing-formula-row--cache">
                  <span class="billing-formula-tag billing-formula-tag--cache">创建</span>
                  <span class="billing-formula-text">原始 {{ formatNumber(selectedRecord.upstream_cache_creation_input_tokens || 0) }} × Token倍率 {{ formatMultiplier(selectedRecord.token_multiplier_snapshot) }} = {{ formatNumber(getBillableCacheCreationTokens(selectedRecord)) }} / 1M × ${{ formatPrice(getCacheCreationPricePerMillion(selectedRecord)) }}</span>
                  <strong class="billing-formula-cost">${{ formatCurrency(selectedRecord.cache_creation_cost || 0) }}</strong>
                </div>
              </template>
              <div class="billing-total-row">
                <span class="billing-total-label">总计</span>
                <strong class="billing-total-value">${{ formatCurrency(selectedRecord.total_cost || 0) }}</strong>
              </div>
            </div>
          </div>
        </div>

        <div v-if="selectedRecord.accounting_failed_after_success" class="detail-section detail-section--error">
          <div class="detail-section-title">记账异常</div>
          <div class="error-message-section">
            <div class="error-message-header">
              <a-icon type="warning" class="error-message-icon" />
              <span class="error-message-title">请求已成功返回，但本地记账失败</span>
            </div>
            <div class="error-message-content">
              <pre>{{ selectedRecord.error_message }}</pre>
            </div>
            <a-button size="small" @click="copyErrorMessage" class="error-copy-btn">
              <a-icon type="copy" />
              复制异常信息
            </a-button>
          </div>
        </div>

        <div v-else-if="selectedRecord.error_message" class="detail-section detail-section--error">
          <div class="detail-section-title">错误详情</div>
          <div class="error-message-section">
            <div class="error-message-header">
              <a-icon type="exclamation-circle" class="error-message-icon" />
              <span class="error-message-title">请求失败错误详情</span>
            </div>
            <div class="error-message-content">
              <pre>{{ selectedRecord.error_message }}</pre>
            </div>
            <a-button size="small" @click="copyErrorMessage" class="error-copy-btn">
              <a-icon type="copy" />
              复制错误信息
            </a-button>
          </div>
        </div>

        <div v-else class="no-error-message">
          <a-icon type="check-circle" />
          <span>该请求没有错误信息</span>
        </div>
      </div>
    </a-modal>

    <a-modal
      v-model="refreshPeriodConfirmVisible"
      title="确认设置刷新周期"
      :width="460"
      :confirm-loading="periodSaving"
      :getContainer="getModalContainer"
      ok-text="确认设置"
      cancel-text="取消"
      @ok="confirmRefreshPeriod"
      @cancel="cancelRefreshPeriod"
    >
      <div class="refresh-period-confirm-content">
        <a-icon type="question-circle" class="refresh-period-confirm-icon" />
        <div>
          <p class="refresh-period-confirm-title">
            确定将额度刷新周期设置为每 {{ pendingRefreshPeriodDays }} 天一次吗？
          </p>
          <p class="refresh-period-confirm-description">
            设置后立即生效，当前套餐只能设置一次，下一次需开通新套餐后重新选择。
          </p>
        </div>
      </div>
    </a-modal>
  </div>
</template>

<script>
import { getUsageLogs, getProfile, getModelUsageStats, getSiteConfig, setSubscriptionRefreshPeriod } from '@/api/user'
import { formatDate as formatLocalDate } from '@/utils'
import { getModelSeriesLabel } from '@/constants/modelSeries'
import { formatRequestReasoning } from '@/utils/requestReasoning'
import UsageStats from '@/views/user/UsageStats.vue'
import openaiLogo from '@/assets/provider-icons/openai.svg'
import anthropicLogo from '@/assets/provider-icons/anthropic.svg'
import googleLogo from '@/assets/provider-icons/google.svg'
import grokLogo from '@/assets/provider-icons/grok.svg'
import deepseekLogo from '@/assets/provider-icons/deepseek.svg'
import kimiLogo from '@/assets/provider-icons/kimi.svg'
import glmLogo from '@/assets/provider-icons/glm.svg'

const MODEL_BRAND_LOGOS = [
  { match: n => n.includes('gpt') || n.includes('openai') || n.includes('chatgpt') || n.includes('codex') || /^o[134]($|[-_])/i.test(n), src: openaiLogo, label: 'GPT', cls: 'is-mono-dark brand-gpt' },
  { match: n => n.includes('claude') || n.includes('anthropic'), src: anthropicLogo, label: 'Claude', cls: 'brand-claude' },
  { match: n => n.includes('gemini') || n.includes('google') || n.includes('imagen') || n.includes('veo'), src: googleLogo, label: 'Gemini', cls: 'brand-gemini' },
  { match: n => n.includes('grok') || n.includes('xai'), src: grokLogo, label: 'Grok', cls: 'is-mono-dark brand-grok' },
  { match: n => n.includes('deepseek'), src: deepseekLogo, label: 'DeepSeek', cls: 'brand-deepseek' },
  { match: n => n.includes('kimi') || n.includes('moonshot'), src: kimiLogo, label: 'Kimi', cls: 'is-mono-dark brand-kimi' },
  { match: n => n.includes('glm') || n.includes('zhipu'), src: glmLogo, label: 'GLM', cls: 'brand-glm' }
]

export default {
  name: 'BalanceLog',
  components: {
    UsageStats
  },
  data() {
    return {
      activeTab: 'logs',
      statsMounted: false,
      loading: false,
      refreshing: false,
      periodSaving: false,
      pendingRefreshPeriodDays: null,
      refreshPeriodConfirmVisible: false,
      logs: [],
      dateRange: [],
      statusFilter: undefined,
      detailModalVisible: false,
      selectedRecord: {},
      siteConfig: {},
      userInfo: { balance: 0, image_credit_balance: 0 },
      summary: {
        total_requests: 0,
        total_tokens: 0,
        total_success: 0,
        total_cost: 0
      },
      pagination: {
        current: 1,
        pageSize: 15,
        total: 0,
        showSizeChanger: true,
        showTotal: t => `共 ${t} 条`,
        pageSizeOptions: ['15', '30', '50', '100']
      },
      expandedRowKeys: [],
      isMobile: typeof window !== 'undefined' ? window.innerWidth <= 768 : false,
      columns: [
        { title: '模型名称', dataIndex: 'model', key: 'model', width: 220, scopedSlots: { customRender: 'col_model' } },
        { title: '调用分组', dataIndex: 'group_name_snapshot', key: 'group', width: 130, ellipsis: true, customRender: text => text || '-' },
        { title: '思考等级', dataIndex: 'reasoning_snapshot', key: 'reasoning', width: 170, customRender: (text, record) => formatRequestReasoning(record) },
        { title: '用量细则', dataIndex: 'total_tokens', key: 'tokens', width: 320, scopedSlots: { customRender: 'col_tokens' } },
        { title: '实际计费', dataIndex: 'total_cost', key: 'cost', width: 210, align: 'right', scopedSlots: { customRender: 'col_cost' } },
        { title: '请求状态', dataIndex: 'status', key: 'status', width: 120, align: 'center', scopedSlots: { customRender: 'col_status' } },
        { title: '响应/并发', dataIndex: 'response_time_ms', key: 'rt', width: 130, align: 'right', scopedSlots: { customRender: 'col_rt' } },
        { title: '请求时间', dataIndex: 'created_at', key: 'time', width: 160, scopedSlots: { customRender: 'col_time' } }
      ],
    }
  },
  computed: {
    successRate() {
      if (!this.summary.total_requests) return '100'
      return ((this.summary.total_success / this.summary.total_requests) * 100).toFixed(1)
    },
    subscriptionSummary() {
      return this.userInfo.subscription_summary || {}
    },
    subscriptionNextRefreshAt() {
      const summary = this.subscriptionSummary || {}
      return summary.next_refresh_at || (summary.current_cycle && summary.current_cycle.next_refresh_at) || (summary.current_cycle && summary.current_cycle.cycle_end_at) || ''
    },
    subscriptionModeText() {
      const summary = this.subscriptionSummary || {}
      const days = Number(summary.refresh_period_days || 1)
      return `每${days}天刷新一次`
    },
    subscriptionRefreshPeriodDays() {
      const value = this.subscriptionSummary && this.subscriptionSummary.refresh_period_days
      return value == null ? null : Number(value)
    },
    subscriptionRefreshPeriodOptions() {
      return (this.subscriptionSummary && this.subscriptionSummary.refresh_period_options) || []
    },
    subscriptionCanChooseRefreshPeriod() {
      return this.subscriptionRefreshPeriodDays == null && this.subscriptionRefreshPeriodOptions.length > 0
    },
    onlineRechargeEnabled() {
      return Boolean(this.siteConfig.online_recharge_enabled)
    },
    detailModalTitle() {
      if (!this.selectedRecord.status) return '请求详情'
      const statusMap = {
        success: '请求详情 - 成功',
        error: '请求详情 - 失败',
        failed: '请求详情 - 失败',
        timeout: '请求详情 - 超时',
        pending: '请求详情 - 处理中'
      }
      return statusMap[this.selectedRecord.status] || '请求详情'
    }
  },
  watch: {
    '$route.query.tab'() {
      this.syncTabFromRoute()
    }
  },
  created() {
    this.syncTabFromRoute()
    this.initData()
  },
  mounted() {
    this.updateViewport()
    window.addEventListener('resize', this.updateViewport)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.updateViewport)
  },
  methods: {
    formatRequestReasoning,
    syncTabFromRoute() {
      const tab = this.$route && this.$route.query ? this.$route.query.tab : ''
      const next = tab === 'stats' ? 'stats' : 'logs'
      this.activeTab = next
      if (next === 'stats') {
        this.statsMounted = true
        this.$nextTick(() => {
          if (this.$refs.usageStats) {
            this.$refs.usageStats.handleResize()
          }
        })
      }
    },
    switchTab(tab) {
      const next = tab === 'stats' ? 'stats' : 'logs'
      if (this.activeTab === next) return
      this.activeTab = next
      if (next === 'stats') {
        this.statsMounted = true
        this.$nextTick(() => {
          if (this.$refs.usageStats) {
            this.$refs.usageStats.handleResize()
          }
        })
      }
      const currentQueryTab = this.$route && this.$route.query ? this.$route.query.tab : undefined
      if (currentQueryTab !== next) {
        this.$router.replace({
          path: '/user/balance',
          query: { ...(this.$route.query || {}), tab: next }
        }).catch(() => {})
      }
    },
    updateViewport() {
      this.isMobile = (window.innerWidth || 1440) <= 768
    },
    handleMobilePageChange(page, pageSize) {
      this.handleTableChange({ current: page, pageSize: pageSize || this.pagination.pageSize })
    },
    formatBonusUsd(value) {
      return `$${Number(value || 0).toFixed(6)}`
    },
    formatBonusModels(grant) {
      if (!grant) return '-'
      if (grant.model_series && grant.model_series.length) {
        return grant.model_series.map(item => getModelSeriesLabel(item)).join('、')
      }
      const eligible = (grant.eligible_model_series || []).map(item => getModelSeriesLabel(item))
      return eligible.length ? `全部赠送模型（当前：${eligible.join('、')}）` : '暂无已启用赠送模型'
    },
    initData() {
      this.refreshAll()
    },
    async refreshAll() {
      if (this.refreshing) return
      this.refreshing = true
      try {
        const tasks = [
          this.fetchLogs(),
          this.fetchSummary(),
          this.fetchProfile(),
          this.fetchSiteConfig()
        ]
        if (this.activeTab === 'stats' && this.$refs.usageStats) {
          tasks.push(this.$refs.usageStats.fetchStats())
        }
        await Promise.all(tasks)
      } finally {
        this.refreshing = false
      }
    },
    async fetchSiteConfig() {
      try {
        const res = await getSiteConfig()
        this.siteConfig = res.data || {}
      } catch (err) {
        this.siteConfig = {}
      }
    },
    onFilterChange() {
      this.pagination.current = 1
      this.fetchLogs()
    },
    handleTableChange(p) {
      this.pagination.current = p.current
      this.pagination.pageSize = p.pageSize
      this.fetchLogs()
    },
    async fetchProfile() {
      try {
        const res = await getProfile()
        this.userInfo = res.data || { balance: 0 }
      } catch (err) {
        console.error('Failed to fetch profile:', err)
      }
    },
    async handleRefreshPeriodChange(event) {
      const periodDays = Number(event && event.target ? event.target.value : event)
      if (!periodDays || this.periodSaving) return
      this.pendingRefreshPeriodDays = periodDays
      this.refreshPeriodConfirmVisible = true
    },
    cancelRefreshPeriod() {
      this.refreshPeriodConfirmVisible = false
      this.pendingRefreshPeriodDays = null
    },
    async confirmRefreshPeriod() {
      const periodDays = Number(this.pendingRefreshPeriodDays)
      if (!periodDays || this.periodSaving) return
      this.periodSaving = true
      try {
        await setSubscriptionRefreshPeriod(periodDays)
        this.$message.success('额度刷新周期设置成功')
        this.refreshPeriodConfirmVisible = false
        this.pendingRefreshPeriodDays = null
        await this.fetchProfile()
      } catch (err) {
        // The request interceptor displays the server error.
      } finally {
        this.periodSaving = false
      }
    },
    async fetchSummary() {
      try {
        const res = await getModelUsageStats({ days: 30 })
        this.summary = res.data.summary || this.summary
      } catch (err) {
        console.error('Failed to fetch summary:', err)
      }
    },
    async fetchLogs() {
      this.loading = true
      this.expandedRowKeys = []
      try {
        const params = { page: this.pagination.current, page_size: this.pagination.pageSize }
        if (this.statusFilter) params.status = this.statusFilter
        if (this.dateRange && this.dateRange.length === 2) {
          params.start_date = this.dateRange[0].format('YYYY-MM-DD')
          params.end_date = this.dateRange[1].format('YYYY-MM-DD')
        }
        const res = await getUsageLogs(params)
        const data = res.data || {}
        this.logs = data.list || []
        this.pagination.total = data.total || 0
      } catch (e) { /* handled by interceptor */ } finally {
        this.loading = false
      }
    },
    toggleExpandedRow(record) {
      const key = record && record.id
      if (key == null) return
      this.expandedRowKeys = this.expandedRowKeys[0] === key ? [] : [key]
    },
    handleStatusClick(record) {
      this.selectedRecord = { ...record }
      this.detailModalVisible = true
    },
    customRow(record) {
      return {
        on: {
          click: (event) => {
            const target = event && event.target
            if (target && target.closest && target.closest('button,a,input,textarea,.copy-icon-inline,.copy-id-btn')) return
            this.toggleExpandedRow(record)
          }
        },
        style: { cursor: 'pointer' }
      }
    },
    copyText(text, label = '内容') {
      if (!text) return
      navigator.clipboard && navigator.clipboard.writeText(text)
        .then(() => this.$message.success(`${label}已复制`))
        .catch(() => this.$message.error('复制失败'))
    },
    copyErrorMessage() {
      if (!this.selectedRecord.error_message) return
      this.copyText(this.selectedRecord.error_message, this.selectedRecord.accounting_failed_after_success ? '异常信息' : '错误信息')
    },
    getModalContainer() {
      return this.$el || document.body
    },
    // ---- helpers ----
    getStatusLabel(status) {
      const map = { success: '成功', error: '失败', failed: '失败', timeout: '超时', pending: '进行中' }
      return map[status] || status || '未知'
    },
    getModelLogo(name) {
      if (!name) return null
      const lower = String(name).toLowerCase().trim()
      for (let i = 0; i < MODEL_BRAND_LOGOS.length; i++) {
        if (MODEL_BRAND_LOGOS[i].match(lower)) {
          return MODEL_BRAND_LOGOS[i]
        }
      }
      return null
    },
    getAvatarBg(name) {
      const colors = ['#007aff', '#5856d6', '#30b0c7', '#34c759', '#ff9500', '#636366']
      const idx = (name || '').length % colors.length
      return colors[idx]
    },
    formatBalance(b) {
      return (Number(b) || 0).toLocaleString('en-US', { minimumFractionDigits: 4, maximumFractionDigits: 4 })
    },
    formatDate(t) {
      return formatLocalDate(t, 'YYYY/MM/DD') || t || '-'
    },
    formatTimeOnly(t) {
      const d = new Date(t)
      if (Number.isNaN(d.getTime())) return t || '-'
      return `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
    },
    isImageRequest(record) {
      return record && (record.request_type === 'image_generation' || record.billing_type === 'image_credit')
    },
    isRequestSuccess(record) {
      return !!record && String(record.status || '') === 'success'
    },
    isAccountingFailureAfterSuccess(record) {
      return Boolean(record && record.accounting_failed_after_success)
    },
    getImageCreditsDisplay(record) {
      if (!this.isImageRequest(record)) return 0
      if (!this.isRequestSuccess(record)) return 0
      return Math.max(0, Number(record && record.image_credits_charged || 0))
    },
    getImageCountDisplay(record) {
      if (!this.isImageRequest(record)) return 0
      if (!this.isRequestSuccess(record)) return 0
      const imageCount = Number(record && record.image_count)
      if (Number.isFinite(imageCount) && imageCount > 0) return imageCount
      return 1
    },
    getImageSizeText(record) {
      if (!this.isImageRequest(record)) return ''
      return String(record && record.image_size || '').trim()
    },
    getImageSizeLabel(record) {
      return this.getImageSizeText(record) || '未记录尺寸'
    },
    getImageUnitCredits(record) {
      if (!this.isImageRequest(record) || !this.isRequestSuccess(record)) return 0
      const count = this.getImageCountDisplay(record)
      const credits = this.getImageCreditsDisplay(record)
      if (count > 0 && credits > 0) return credits / count
      const size = this.getImageSizeText(record).toUpperCase()
      const fallback = { '512': 0.5, '1K': 0.5, '2K': 1, '4K': 2 }
      return fallback[size] || 0
    },
    getImageUnitCreditText(record) {
      if (!this.isImageRequest(record)) return ''
      if (!this.isRequestSuccess(record)) return '未扣积分'
      return `${this.getImageSizeLabel(record)} 单张 ${this.formatNumber(this.getImageUnitCredits(record))} 积分`
    },
    getImageUsageSummary(record) {
      if (!this.isImageRequest(record)) return ''
      return `${this.getImageCountDisplay(record)} 张 · ${this.getImageSizeLabel(record)} · ${this.getRequestTypeText(record)}`
    },
    getRequestTypeText(record) {
      const map = {
        image_generation: '图片请求',
        responses: 'Responses',
        chat: '文本请求'
      }
      return map[String(record && record.request_type || 'chat')] || String(record && record.request_type || 'chat')
    },
    getBillingTypeText(record) {
      if (this.isImageRequest(record)) {
        if (!this.isRequestSuccess(record)) {
          return '未扣积分'
        }
        return `${this.formatNumber(this.getImageCreditsDisplay(record))} 图片积分`
      }
      const map = {
        token: '按 Token 计费',
        request: '按次计费',
        subscription: '套餐计费',
        free: '免费'
      }
      return map[String(record && record.billing_type || 'token')] || '按 Token 计费'
    },
    getTokenPercent(part, total) {
      if (!total || !part) return '0%'
      return Math.round((part / total) * 100) + '%'
    },
    getRtClass(ms) {
      if (ms <= 1000) return 'rt--fast'
      if (ms <= 5000) return 'rt--normal'
      return 'rt--slow'
    },
    formatResponseTime(ms) {
      return (Number(ms || 0) / 1000).toFixed(2)
    },
    formatNumberShort(n) {
      if (n == null) return '0'
      const num = Number(n)
      if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
      if (num >= 1000) return (num / 1000).toFixed(1) + 'k'
      return num.toString()
    },
    formatNumber(n) {
      if (n == null) return '0'
      return Number(n).toLocaleString()
    },
    formatCurrency(amount) {
      return Number(amount || 0).toFixed(6)
    },
    formatPrice(amount) {
      return Number(amount || 0).toFixed(6)
    },
    getDisplayModel(record) {
      return (record && (record.model || record.requested_model)) || '-'
    },
    formatMultiplier(value) {
      const num = Number(value == null ? 1 : value)
      if (!Number.isFinite(num)) return '1'
      return num.toFixed(3).replace(/\.?0+$/, '')
    },
    getFastPriceMultiplier(record) {
      const num = Number(record && record.fast_price_multiplier_snapshot != null ? record.fast_price_multiplier_snapshot : 1)
      if (!Number.isFinite(num) || num <= 0) return 1
      return num
    },
    getContextTokens(record) {
      const fallback = Number(record && record.raw_total_tokens || 0)
      const num = Number(record && record.context_tokens_snapshot != null ? record.context_tokens_snapshot : fallback)
      return Number.isFinite(num) && num > 0 ? num : 0
    },
    getContextThreshold(record) {
      const num = Number(record && record.context_token_threshold_snapshot != null ? record.context_token_threshold_snapshot : 262144)
      return Number.isFinite(num) && num > 0 ? num : 262144
    },
    getContextPriceMultiplier(record) {
      const num = Number(record && record.context_price_multiplier_snapshot != null ? record.context_price_multiplier_snapshot : 1)
      if (!Number.isFinite(num) || num <= 0) return 1
      return num
    },
    isLongContext(record) {
      return this.getContextPriceMultiplier(record) > 1 || this.getContextTokens(record) > this.getContextThreshold(record)
    },
    getEffectivePriceMultiplier(record) {
      return Number(record && record.price_multiplier_snapshot || 1) * this.getFastPriceMultiplier(record) * this.getContextPriceMultiplier(record)
    },
    isFastMode(record) {
      return this.getFastPriceMultiplier(record) > 1 || String(record && record.service_tier || '') === 'priority'
    },
    isRequestBilling(record) {
      return String(record && record.billing_type || '') === 'request' || Number(record && record.request_price_snapshot || 0) > 0
    },
    getCacheReadPricePerMillion(record) {
      const snapshot = record && record.cache_read_price_per_million_snapshot
      return snapshot !== null && snapshot !== undefined
        ? Number(snapshot)
        : Number(record && record.input_price_per_million_snapshot || 0) * 0.1
    },
    getCacheCreationPricePerMillion(record) {
      return Number(record && record.cache_creation_price_per_million_snapshot || 0)
    },
    getEffectiveInputPricePerMillion(record) {
      return Number(record && record.input_price_per_million_snapshot || 0) * this.getEffectivePriceMultiplier(record)
    },
    getEffectiveOutputPricePerMillion(record) {
      return Number(record && record.output_price_per_million_snapshot || 0) * this.getEffectivePriceMultiplier(record)
    },
    getEffectiveCacheReadPricePerMillion(record) {
      return this.getCacheReadPricePerMillion(record) * this.getEffectivePriceMultiplier(record)
    },
    formatQuotaAmount(value, metric) {
      if (metric === 'cost_usd') {
        return `$${Number(value || 0).toFixed(2)}`
      }
      return `${Number(value || 0).toLocaleString()} Token`
    },
    formatTime(t) {
      return formatLocalDate(t) || t || '-'
    },
    formatBeijingDateTime(t) {
      if (!t) return '-'
      const text = String(t).trim()
      const match = text.match(/^(\d{4})-(\d{2})-(\d{2})[T\s](\d{2}):(\d{2})(?::(\d{2}))?/)
      if (match) {
        return `${match[1]}-${match[2]}-${match[3]} ${match[4]}:${match[5]}:${match[6] || '00'}`
      }
      return this.formatTime(t)
    },
    hasPromptCacheUsage(r) {
      if (!r) return false
      return Boolean(Number(r.upstream_cache_read_input_tokens) > 0 || Number(r.upstream_cache_creation_input_tokens) > 0)
    },
    getBillableInputTokens(r) {
      return Number(r && (r.billable_input_tokens != null ? r.billable_input_tokens : r.input_tokens) || 0)
    },
    getBillableCacheReadTokens(r) {
      return Number(r && (r.billable_cache_read_input_tokens != null ? r.billable_cache_read_input_tokens : r.upstream_cache_read_input_tokens) || 0)
    },
    getBillableCacheCreationTokens(r) {
      return Math.floor(Number(r && r.upstream_cache_creation_input_tokens || 0) * Number(r && r.token_multiplier_snapshot || 1))
    },
    getRawInputTokens(r) {
      return Number(r && (r.raw_input_tokens != null ? r.raw_input_tokens : r.input_tokens) || 0)
    },
    getRawOutputTokens(r) {
      return Number(r && (r.raw_output_tokens != null ? r.raw_output_tokens : r.output_tokens) || 0)
    },
    getRawCacheReadTokens(r) {
      return Number(r && (r.upstream_cache_read_input_tokens != null ? r.upstream_cache_read_input_tokens : 0) || 0)
    },
    getPromptCacheStatusText(r) {
      const map = { READ: '缓存读取', WRITE: '缓存创建', MIXED: '读写混合', NONE: '已尝试未命中', BYPASS: '未启用' }
      return map[String(r && r.upstream_prompt_cache_status || 'BYPASS')] || '未启用'
    }
  }
}
</script>

<style lang="less" scoped>
.refresh-period-setting,
.refresh-period-selected {
  margin-top: 14px;
  padding: 14px;
  border: 0.5px solid rgba(0, 122, 255, 0.18);
  border-radius: 12px;
  background: rgba(0, 122, 255, 0.05);
}

.refresh-period-heading,
.refresh-period-selected-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}

.refresh-period-title {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 13px;
  font-weight: 600;
}

.refresh-period-title .anticon {
  color: var(--ios-blue, #007aff);
  font-size: 14px;
}

.refresh-period-once,
.refresh-period-locked {
  flex: 0 0 auto;
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
  color: var(--ios-blue, #007aff);
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
}

.refresh-period-description {
  margin: 6px 0 10px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12px;
  line-height: 1.5;
}

.refresh-period-options {
  display: flex;
  width: 100%;
}

.refresh-period-options /deep/ .ant-radio-button-wrapper {
  flex: 1 1 0;
  height: 38px;
  min-width: 0;
  padding: 0 4px;
  border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  background: rgba(255, 255, 255, 0.88);
  color: var(--ios-label-secondary, #48484a);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-size: 13px;
  line-height: 36px;
  transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
}

.refresh-period-options /deep/ .ant-radio-button-wrapper:first-child {
  border-radius: 9px 0 0 9px;
}

.refresh-period-options /deep/ .ant-radio-button-wrapper:last-child {
  border-radius: 0 9px 9px 0;
}

.refresh-period-options /deep/ .ant-radio-button-wrapper:not(:first-child)::before {
  background-color: var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.refresh-period-options /deep/ .ant-radio-button-wrapper:hover {
  color: var(--ios-blue, #007aff);
  border-color: rgba(0, 122, 255, 0.35);
}

.refresh-period-options /deep/ .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled) {
  z-index: 1;
  border-color: var(--ios-blue, #007aff);
  background: var(--ios-blue, #007aff);
  color: #ffffff;
  box-shadow: -1px 0 0 0 var(--ios-blue, #007aff);
}

.refresh-period-days {
  font-size: 15px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.refresh-period-unit {
  font-size: 11.5px;
}

.refresh-period-note {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin-top: 10px;
  color: var(--ios-red, #d70015);
  font-size: 12px;
  font-weight: 500;
  line-height: 1.5;
}

.refresh-period-note .anticon {
  flex: 0 0 auto;
  margin-top: 3px;
  color: var(--ios-red, #d70015);
}

.refresh-period-confirm-content {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

.refresh-period-confirm-icon {
  flex: 0 0 auto;
  margin-top: 2px;
  color: var(--ios-orange-dot, #ff9500);
  font-size: 20px;
}

.refresh-period-confirm-title {
  margin: 0;
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.5;
}

.refresh-period-confirm-description {
  margin: 6px 0 0;
  color: var(--ios-red, #d70015);
  font-size: 12px;
  line-height: 1.55;
}

.refresh-period-selected {
  background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
  border-color: rgba(52, 199, 89, 0.22);
}

.refresh-period-selected .refresh-period-title .anticon {
  color: var(--ios-green, #248a3d);
}

.refresh-period-selected .refresh-period-locked {
  background: rgba(52, 199, 89, 0.18);
  color: var(--ios-green, #248a3d);
}

.refresh-period-selected-value {
  margin-top: 8px;
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 15px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.bonus-grant-row {
  padding: 12px 0;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
}

.bonus-grant-title,
.bonus-grant-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  align-items: center;
}

.bonus-grant-title {
  font-weight: 600;
  font-size: 13.5px;
  color: var(--ios-label-primary, #1c1c1e);
}

.bonus-models {
  color: var(--ios-label-tertiary, #6e6e73);
  font-weight: 400;
  font-size: 12.5px;
}

.bonus-grant-meta {
  margin-top: 6px;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 12.5px;
  font-variant-numeric: tabular-nums;
}

.highlight-text {
  color: var(--ios-indigo, #5856d6);
  font-weight: 600;
}

.billing-usage-page {
  position: relative;
  padding: 0;
  max-width: 1360px;
  margin: 0 auto;
  background: transparent;

  /* ===== Wallet Header Section (3-Zone Zero-Squeeze Grid) ===== */
  .wallet-header {
    display: grid;
    grid-template-columns: minmax(270px, 3.5fr) minmax(340px, 4.9fr) minmax(275px, 3.6fr);
    gap: 14px;
    align-items: stretch;
    margin-bottom: 18px;
  }

  .stats-matrix-card,
  .image-credit-card,
  .package-card {
    background: var(--ios-card-bg);
    border-radius: var(--ios-radius-card);
    padding: 18px 20px;
    position: relative;
    overflow: hidden;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    border: 1px solid var(--ios-glass-rim);
    min-width: 0;
  }

  /* Zone 1: Carbon-Sapphire Balance Card */
  .wallet-main-card {
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-width: 0;
  }

  .wallet-content {
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 14px;
    min-width: 0;
  }

  .wallet-top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;

    .wallet-label {
      font-size: 12.5px;
      color: rgba(203, 213, 225, 0.85);
      font-weight: 500;
      white-space: nowrap;
    }

    .wallet-live-pill {
      padding: 2px 9px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: rgba(226, 232, 240, 0.90);
      font-size: 11px;
      font-weight: 500;
      white-space: nowrap;
      flex-shrink: 0;
    }
  }

  .wallet-balance {
    display: flex;
    align-items: baseline;
    gap: 4px;
    flex-wrap: wrap;
    padding: 4px 0;

    .currency {
      font-size: 19px;
      font-weight: 600;
      color: #60A5FA;
    }

    .amount {
      font-size: 32px;
      font-weight: 700;
      color: #FFFFFF;
      letter-spacing: -0.03em;
      line-height: 1.1;
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      word-break: break-all;
    }
  }

  .wallet-bottom-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding-top: 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.10);

    .wallet-sub-note {
      font-size: 11.5px;
      color: rgba(148, 163, 184, 0.88);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
  }

  .topup-btn {
    height: 32px;
    padding: 0 14px;
    border-radius: 9px;
    font-size: 12.5px;
    font-weight: 600;
    background: #0071E3;
    border-color: #0071E3;
    color: #ffffff;
    white-space: nowrap;
    box-shadow: 0 4px 12px -4px rgba(0, 113, 227, 0.55);

    &:hover {
      background: #1682F0;
      border-color: #1682F0;
    }
  }

  /* Zone 2: Clean 2x2 Typographic Stats Matrix */
  .stats-matrix-card {
    padding: 0;
    display: flex;
    flex-direction: column;
  }

  .stats-matrix-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 12px 18px;
    border-bottom: 1px solid var(--ios-hairline);

    .matrix-title {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ios-label-primary);
      white-space: nowrap;
    }

    .matrix-scope-pill {
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--ios-recessed-bg);
      color: var(--ios-label-tertiary);
      font-size: 11px;
      font-weight: 500;
      white-space: nowrap;
      flex-shrink: 0;
    }
  }

  .stats-grid {
    flex: 1;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    min-width: 0;
  }

  .stat-mini-card {
    padding: 13px 18px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 4px;
    min-width: 0;
    border-right: 1px solid var(--ios-hairline);
    border-bottom: 1px solid var(--ios-hairline);

    &:nth-child(2n) {
      border-right: none;
    }

    &:nth-last-child(-n+2) {
      border-bottom: none;
    }

    .stat-l {
      font-size: 11.5px;
      color: var(--ios-label-tertiary);
      font-weight: 500;
      white-space: nowrap;
    }

    .stat-v {
      font-size: 18px;
      font-weight: 700;
      color: var(--ios-label-primary);
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      line-height: 1.25;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;

      &.is-green {
        color: var(--ios-green);
      }
    }
  }

  /* Zone 3: Image Credit Card */
  .image-credit-card {
    display: flex;
    flex-direction: column;

    .card-content {
      height: 100%;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      min-width: 0;
    }

    .card-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 0;

      .card-title {
        font-size: 14px;
        font-weight: 600;
        color: var(--ios-label-primary);
        white-space: nowrap;
      }

      .credit-badge {
        padding: 2px 9px;
        border-radius: 999px;
        background: var(--ios-blue-tint);
        color: var(--ios-blue);
        font-size: 11px;
        font-weight: 600;
        white-space: nowrap;
        flex-shrink: 0;
      }
    }

    .image-credit-balance-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      padding: 6px 0;

      .label {
        font-size: 12.5px;
        color: var(--ios-label-tertiary);
        font-weight: 500;
        white-space: nowrap;
      }

      .value {
        font-size: 26px;
        font-weight: 700;
        color: var(--ios-blue);
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
      }
    }

    .credit-tiers-row {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 6px;
    }

    .credit-tier {
      padding: 7px 6px;
      border-radius: 10px;
      background: var(--ios-recessed-bg);
      text-align: center;
      display: flex;
      flex-direction: column;
      gap: 2px;
      min-width: 0;

      .tier-res {
        font-size: 10.5px;
        color: var(--ios-label-tertiary);
        white-space: nowrap;
      }

      .tier-val {
        font-size: 11.5px;
        font-weight: 600;
        color: var(--ios-label-primary);
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
      }
    }
  }

  .package-card {
    grid-column: 1 / -1;
    display: flex;
    flex-direction: column;

    .card-content {
      height: 100%;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }

    .card-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 10px;

      .package-icon {
        color: var(--ios-orange-dot);
        font-size: 17px;
      }

      .card-title {
        font-size: 15px;
        font-weight: 600;
        color: var(--ios-label-primary);
      }
    }
  }

  .package-card {
    .package-info {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(~"min(100%, 170px)", 1fr));
      gap: 10px;

      .info-item {
        display: flex;
        flex-direction: column;
        gap: 3px;
        padding: 10px 12px;
        border-radius: 12px;
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        font-size: 12.5px;
        min-width: 0;

        .label {
          color: var(--ios-label-tertiary, #6e6e73);
          font-size: 11.5px;
        }

        .val {
          color: var(--ios-label-primary, #1c1c1e);
          font-weight: 600;
          font-variant-numeric: tabular-nums;
          word-break: break-word;
        }

        &.refresh-time .val {
          font-size: 12px;
          font-family: var(--ios-font-mono);
        }

        &.highlight {
          background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

          .label {
            color: var(--ios-blue, #007aff);
            font-weight: 500;
          }

          .val {
            color: var(--ios-blue, #007aff);
            font-size: 15px;
            font-weight: 700;
          }
        }
      }
    }
  }

  /* ===== Content Section ===== */
  .content-section {
    position: relative;
    z-index: 1;
    padding: 0;
  }

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 12px;

    .section-title {
      font-size: 18px;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0 0 2px;
    }

    .section-subtitle {
      margin: 0;
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12.5px;
    }

    .section-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
  }

  .ios-view-segmented {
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

  .embedded-stats-panel {
    width: 100%;
  }

  .premium-table-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));

    /deep/ .ant-card-body {
      padding: 18px 20px;
    }
  }

  /* ===== Toolbar ===== */
  .filter-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    flex-wrap: wrap;
    gap: 10px 12px;
  }

  .filter-group {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;

    .custom-select {
      width: 140px;
    }

    .custom-range-picker {
      max-width: 100%;
    }
  }

  .dot-status {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    margin-right: 6px;

    &.success {
      background: var(--ios-green-dot, #34c759);
    }

    &.error {
      background: var(--ios-red-dot, #ff3b30);
    }

    &.warning {
      background: var(--ios-orange-dot, #ff9500);
    }
  }

  .total-count-tag {
    font-size: 12.5px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-variant-numeric: tabular-nums;

    strong {
      color: var(--ios-blue, #007aff);
      margin: 0 3px;
    }
  }

  /* ===== Table Cells ===== */
  .model-cell {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;

    .model-avatar-mini {
      width: 28px;
      height: 28px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 700;
      color: #ffffff;
      flex-shrink: 0;

      &.is-brand {
        background: var(--ios-card-solid, #ffffff);
        border: 1px solid var(--ios-hairline, rgba(15, 23, 42, 0.08));
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        padding: 4px;
      }

      .model-brand-logo {
        width: 18px;
        height: 18px;
        object-fit: contain;
        display: block;
      }
    }

    .model-name-text {
      font-size: 13px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      word-break: break-all;
    }
  }

  .token-viz {
    .viz-bar {
      height: 4px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-radius: 999px;
      overflow: hidden;
      margin-bottom: 6px;
      display: flex;

      .v-part {
        height: 100%;
        transition: width 0.25s ease;
      }

      .input {
        background: var(--ios-blue, #0071E3);
      }

      .cache {
        background: var(--ios-cyan-bar, #38BDF8);
      }

      .output {
        background: var(--ios-green-dot, #10B981);
      }
    }

    .viz-row {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 4px 10px;
      font-size: 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-variant-numeric: tabular-nums;

      .dot {
        display: inline-block;
        width: 6px;
        height: 6px;
        border-radius: 50%;
        margin-right: 4px;
      }

      .dot.i {
        background: var(--ios-blue, #007aff);
      }

      .dot.o {
        background: var(--ios-green-dot, #34c759);
      }

      .viz-total {
        margin-left: auto;
        color: var(--ios-label-primary, #1c1c1e);
        font-weight: 600;
        font-family: var(--ios-font-mono);
      }
    }

    .tech-badges {
      margin-top: 6px;
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }
  }

  .t-badge {
    font-size: 10.5px;
    font-weight: 600;
    padding: 1px 7px;
    border-radius: 999px;
    line-height: 17px;

    &.blue {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
    }

    &.gray {
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      color: var(--ios-label-secondary, #48484a);
    }

    &.purple {
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
      color: var(--ios-indigo, #5856d6);
    }

    &.green {
      background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
      color: var(--ios-green, #248a3d);
    }

    &.orange {
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
      color: var(--ios-orange, #c96a00);
    }
  }

  .quota-usage-row {
    margin-top: 5px;
    font-size: 11.5px;
    color: var(--ios-blue, #007aff);
    font-weight: 500;
    font-variant-numeric: tabular-nums;
  }

  .image-viz {
    .viz-main {
      font-weight: 700;
      color: var(--ios-indigo, #5856d6);
      font-size: 13.5px;
      font-variant-numeric: tabular-nums;
    }

    .viz-sub {
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12px;
      margin-left: 6px;
    }

    .viz-tags {
      margin-top: 4px;
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
    }

    .v-tag {
      font-size: 10.5px;
      padding: 1px 7px;
      border-radius: 999px;

      &.purple {
        background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
        color: var(--ios-indigo, #5856d6);
        font-weight: 600;
      }

      &.gray {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        color: var(--ios-label-secondary, #48484a);
      }
    }
  }

  .cost-cell {
    display: inline-flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 2px;
    line-height: 1.25;

    .price-container {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }

    .image-price-container {
      gap: 2px;
    }

    .billing-mode {
      font-size: 10.5px;
      color: var(--ios-label-quaternary, #8e8e93);
      font-weight: 600;

      &.fast {
        color: var(--ios-orange, #c96a00);
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        padding: 0 6px;
        border-radius: 999px;
      }

      &.image {
        color: var(--ios-indigo, #5856d6);
        background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
        padding: 0 6px;
        border-radius: 999px;
      }
    }

    .fast-detail-tag {
      font-weight: 600;
      border: none;
      border-radius: 999px;
      line-height: 20px;
      height: 20px;
    }
  }

  .price {
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-weight: 700;
    font-size: 13.5px;
    cursor: help;
    border-bottom: 1px dotted rgba(60, 60, 67, 0.18);

    &.token {
      color: var(--ios-red, #d70015);
    }

    &.image {
      color: var(--ios-indigo, #5856d6);
      border-bottom-color: rgba(88, 86, 214, 0.25);
      cursor: default;
    }

    &.free {
      color: var(--ios-green, #248a3d);
      border-bottom: none;
      cursor: default;
    }
  }

  .cost-tooltip-content {
    padding: 4px;

    .tooltip-line {
      font-size: 12px;
      line-height: 1.6;
      white-space: nowrap;
      font-variant-numeric: tabular-nums;

      &.cache {
        color: #69c0ff;
      }

      &.fast {
        color: #ffd666;
        font-weight: 600;
      }
    }
  }

  .compact-expand-panel {
    padding: 12px 14px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .compact-expand-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: var(--ios-label-secondary, #48484a);
    line-height: 1.45;
    font-variant-numeric: tabular-nums;
  }

  .compact-expand-label {
    color: var(--ios-label-tertiary, #6e6e73);
    min-width: 48px;
    font-weight: 600;
  }

  .compact-expand-meta,
  .compact-expand-metric {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.78);
  }

  .compact-expand-metric--cache {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }

  .compact-expand-metric--cache-create {
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    color: var(--ios-orange, #c96a00);
  }

  .compact-expand-metric--total {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    color: var(--ios-green, #248a3d);
    font-weight: 600;
  }

  .compact-expand-metric--image {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    color: var(--ios-indigo, #5856d6);
    font-weight: 600;
  }

  .status-indicator {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    cursor: pointer;
    flex-shrink: 0;
    transition: background-color 0.14s ease, opacity 0.14s ease;

    .status-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      flex-shrink: 0;
    }

    .status-text {
      font-size: 12px;
      font-weight: 600;
      white-space: nowrap;
    }

    &.success {
      background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));

      .status-dot {
        background: var(--ios-green-dot, #34c759);
      }

      .status-text {
        color: var(--ios-green, #248a3d);
      }
    }

    &.error,
    &.failed {
      background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));

      .status-dot {
        background: var(--ios-red-dot, #ff3b30);
      }

      .status-text {
        color: var(--ios-red, #d70015);
      }
    }

    &.timeout {
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));

      .status-dot {
        background: var(--ios-orange-dot, #ff9500);
      }

      .status-text {
        color: var(--ios-orange, #c96a00);
      }
    }

    &.pending {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

      .status-dot {
        background: var(--ios-blue, #007aff);
      }

      .status-text {
        color: var(--ios-blue, #007aff);
      }
    }

    &:hover {
      opacity: 0.85;
    }
  }

  .rt-cell {
    position: relative;
    padding-bottom: 4px;

    .rt-val {
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      font-weight: 700;
      font-size: 13px;
    }

    .rt-unit {
      color: var(--ios-label-quaternary, #8e8e93);
      font-size: 10.5px;
      margin-left: 2px;
    }

    .rt-bar {
      position: absolute;
      bottom: 0;
      right: 0;
      height: 2px;
      border-radius: 1px;
    }

    &.rt--fast {
      .rt-val {
        color: var(--ios-green, #248a3d);
      }

      .rt-bar {
        background: var(--ios-green-dot, #34c759);
      }
    }

    &.rt--normal {
      .rt-val {
        color: var(--ios-orange, #c96a00);
      }

      .rt-bar {
        background: var(--ios-orange-dot, #ff9500);
      }
    }

    &.rt--slow {
      .rt-val {
        color: var(--ios-red, #d70015);
      }

      .rt-bar {
        background: var(--ios-red-dot, #ff3b30);
      }
    }
  }

  .time-cell {
    text-align: right;
    font-variant-numeric: tabular-nums;

    .t-date {
      font-size: 12.5px;
      color: var(--ios-label-primary, #1c1c1e);
      font-weight: 500;
    }

    .t-time {
      font-size: 11px;
      color: var(--ios-label-quaternary, #8e8e93);
      font-family: var(--ios-font-mono);
    }
  }

  /* ===== Mobile Log Cards ===== */
  .mobile-logs-spin {
    display: block;
    width: 100%;
  }

  .mobile-log-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .mobile-log-card {
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 14px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    cursor: pointer;
    transition: background-color 0.14s ease, border-color 0.14s ease;

    &.is-expanded {
      border-color: rgba(0, 122, 255, 0.35);
      background: #ffffff;
    }
  }

  .ml-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }

  .ml-model-meta {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .ml-sub-meta {
    font-size: 11px;
    color: var(--ios-label-quaternary, #8e8e93);
    margin-top: 1px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .ml-body {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    padding: 8px 10px;
    border-radius: 10px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  }

  .ml-usage {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 6px;
    font-size: 12px;
    color: var(--ios-label-secondary, #48484a);
    font-variant-numeric: tabular-nums;
  }

  .ml-usage-strong {
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);

    &.is-image {
      color: var(--ios-indigo, #5856d6);
    }
  }

  .ml-usage-sub {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 11.5px;
  }

  .ml-cost .price {
    border-bottom: none;
    cursor: default;
    font-size: 13px;
  }

  .ml-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }

  .ml-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    padding-top: 8px;
  }

  .ml-time-rt {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11.5px;
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .ml-rt {
    font-weight: 600;

    &.rt--fast {
      color: var(--ios-green, #248a3d);
    }

    &.rt--normal {
      color: var(--ios-orange, #c96a00);
    }

    &.rt--slow {
      color: var(--ios-red, #d70015);
    }
  }

  .ml-actions {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .ml-expand-hint {
    font-size: 11.5px;
    color: var(--ios-label-quaternary, #8e8e93);
  }

  .ml-detail-btn {
    padding: 0 4px;
    height: 22px;
    font-size: 12px;
  }

  .mobile-expand {
    margin-top: 2px;
    padding: 10px;
  }

  .mobile-pagination-wrap {
    display: flex;
    justify-content: center;
    padding: 10px 0 2px;
    overflow-x: auto;
  }

  .mobile-empty-wrap {
    padding: 36px 12px;
  }

  /* ===== Request Detail Modal ===== */
  .request-detail-modal {
    /deep/ .ant-modal-content {
      border-radius: 20px;
      overflow: hidden;
      background: #f5f7fa;
    }

    /deep/ .ant-modal-header {
      padding: 16px 20px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      background: rgba(255, 255, 255, 0.96);
    }

    /deep/ .ant-modal-body {
      background: #f5f7fa;
    }
  }

  .detail-modal-shell {
    padding: 18px 20px;
  }

  .detail-hero,
  .detail-section,
  .no-error-message {
    background: var(--ios-card-solid, #ffffff);
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 16px;
    box-shadow: var(--ios-shadow-card);
  }

  .detail-hero {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    padding: 16px 18px;
    margin-bottom: 14px;
  }

  .detail-hero-main {
    min-width: 0;
    flex: 1 1 auto;
  }

  .detail-title-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
  }

  .detail-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .detail-chip {
    border-radius: 999px;
    margin-right: 0;
  }

  .detail-subtitle {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .detail-subtitle-line {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    color: var(--ios-label-secondary, #48484a);
  }

  .detail-label,
  .detail-item-label,
  .hero-metric-label,
  .billing-price-label,
  .detail-kpi-label,
  .billing-total-label {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .detail-hero-metrics {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
    min-width: 0;
    flex: 0 1 380px;
  }

  .hero-metric {
    padding: 10px 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 12px;
    min-width: 0;
  }

  .hero-metric-label {
    display: block;
    margin-bottom: 4px;
  }

  .hero-metric-value {
    font-size: 13.5px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    word-break: break-all;

    &.rt--fast {
      color: var(--ios-green, #248a3d);
    }

    &.rt--normal {
      color: var(--ios-orange, #c96a00);
    }

    &.rt--slow {
      color: var(--ios-red, #d70015);
    }
  }

  .detail-section {
    padding: 16px 18px;
    margin-bottom: 14px;
  }

  .detail-section-title {
    font-size: 14px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .detail-grid {
    display: grid;
    gap: 10px;
  }

  .detail-grid--meta {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .detail-item {
    padding: 10px 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 12px;
    min-width: 0;
  }

  .detail-item-label {
    display: block;
    margin-bottom: 4px;
  }

  .detail-item-value {
    font-size: 13px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    word-break: break-all;
  }

  .detail-item-subtext {
    display: inline-block;
    margin-left: 6px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-weight: 400;
  }

  .detail-kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(~"min(100%, 120px)", 1fr));
    gap: 10px;
  }

  .detail-kpi-grid--user {
    grid-template-columns: repeat(auto-fit, minmax(~"min(100%, 130px)", 1fr));
  }

  .detail-kpi-card {
    padding: 12px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    min-width: 0;
  }

  .detail-kpi-card--input {
    border-color: rgba(0, 122, 255, 0.2);
  }

  .detail-kpi-card--output {
    border-color: rgba(52, 199, 89, 0.22);
  }

  .detail-kpi-card--cache,
  .detail-kpi-card--cache-create {
    border-color: rgba(88, 86, 214, 0.2);
  }

  .detail-kpi-card--total {
    border-color: rgba(255, 149, 0, 0.24);
  }

  .detail-kpi-value {
    display: block;
    margin: 4px 0;
    font-size: 20px;
    line-height: 1.15;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    word-break: break-all;
  }

  .detail-kpi-hint {
    font-size: 11.5px;
    color: var(--ios-label-tertiary, #6e6e73);
    line-height: 1.4;
  }

  .detail-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .billing-panel {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .billing-price-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(~"min(100%, 160px)", 1fr));
    gap: 10px;
  }

  .billing-price-card {
    padding: 12px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    min-width: 0;
  }

  .billing-price-value {
    display: block;
    margin: 4px 0;
    font-size: 18px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    word-break: break-all;
  }

  .billing-price-hint {
    font-size: 11.5px;
    color: var(--ios-label-tertiary, #6e6e73);
    line-height: 1.4;
  }

  .billing-formula-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .billing-formula-row,
  .billing-total-row {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 12px;
    background: #fafafa;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  .billing-formula-row--cache {
    border-color: rgba(0, 122, 255, 0.18);
    background: rgba(0, 122, 255, 0.04);
  }

  .billing-formula-row--muted {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  }

  .billing-formula-tag {
    flex-shrink: 0;
    min-width: 44px;
    text-align: center;
    line-height: 20px;
    padding: 0 8px;
    border-radius: 999px;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
    font-size: 11.5px;
    font-weight: 600;
  }

  .billing-formula-tag--output {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    color: var(--ios-green, #248a3d);
  }

  .billing-formula-tag--cache {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    color: var(--ios-indigo, #5856d6);
  }

  .billing-formula-tag--muted {
    background: rgba(118, 118, 128, 0.14);
    color: var(--ios-label-secondary, #48484a);
  }

  .billing-formula-text {
    flex: 1;
    min-width: 0;
    color: var(--ios-label-secondary, #48484a);
    font-size: 12.5px;
    line-height: 1.55;
    word-break: break-word;
    font-variant-numeric: tabular-nums;
  }

  .billing-formula-cost {
    flex-shrink: 0;
    font-size: 13.5px;
    color: var(--ios-label-primary, #1c1c1e);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
  }

  .billing-total-row {
    justify-content: space-between;
    align-items: center;
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    border-color: rgba(255, 149, 0, 0.22);
  }

  .billing-total-value {
    font-size: 17px;
    color: var(--ios-orange, #c96a00);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
  }

  .detail-empty-state {
    padding: 14px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }

  .detail-empty-text {
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .detail-empty-hint {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
  }

  .detail-section--error {
    margin-bottom: 0;
  }

  .error-message-section {
    padding: 14px;
    background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
    border: 0.5px solid rgba(255, 59, 48, 0.22);
    border-radius: 12px;
  }

  .error-message-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
    font-size: 13.5px;
  }

  .error-message-icon {
    color: var(--ios-red, #d70015);
  }

  .error-message-title {
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .error-message-content {
    background: #ffffff;
    border: 0.5px solid rgba(255, 59, 48, 0.25);
    border-radius: 8px;
    padding: 10px 12px;
    max-height: 260px;
    overflow-y: auto;

    pre {
      margin: 0;
      font-family: var(--ios-font-mono);
      font-size: 12px;
      line-height: 1.55;
      color: var(--ios-red, #d70015);
      white-space: pre-wrap;
      word-break: break-word;
    }
  }

  .error-copy-btn {
    margin-top: 10px;
  }

  .no-error-message {
    margin-top: 0;
    padding: 14px 16px;
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13.5px;
    color: var(--ios-green, #248a3d);
  }

  .request-id-code {
    font-family: var(--ios-font-mono);
    font-size: 11px;
    color: var(--ios-label-secondary, #48484a);
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    padding: 2px 6px;
    border-radius: 6px;
    word-break: break-all;
  }

  .copy-icon-inline {
    font-size: 13px;
    color: var(--ios-label-tertiary, #6e6e73);
    cursor: pointer;

    &:hover {
      color: var(--ios-blue, #007aff);
    }
  }

  .model-tag {
    border-radius: 999px;
    font-size: 12px;
    padding: 0 9px;
    max-width: 100%;
    white-space: normal;
    word-break: break-all;
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border-color: transparent;
    color: var(--ios-blue, #007aff);
  }

  .response-time-unit {
    font-size: 11px;
    font-weight: 400;
    opacity: 0.7;
    margin-left: 1px;
  }

  .text-muted {
    color: var(--ios-label-quaternary, #8e8e93);
  }

  /* ===== Table Customization ===== */
  /deep/ .ant-table {
    border-radius: 12px;
    overflow: hidden;

    .ant-table-thead > tr > th {
      background: rgba(242, 245, 250, 0.72);
      color: var(--ios-label-tertiary, #6e6e73);
      font-weight: 600;
      font-size: 12px;
      padding: 12px 14px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .ant-table-tbody > tr {
      &:hover > td {
        background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
      }

      > td {
        padding: 13px 14px;
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }
    }

    .ant-table-expanded-row > td {
      background: transparent !important;
      padding: 8px 14px 14px;
    }
  }

  /* ===== Responsive ===== */
  @media (max-width: 1220px) {
    .wallet-header {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .wallet-main-card {
      grid-column: 1 / 2;
    }

    .image-credit-card {
      grid-column: 2 / 3;
      order: 2;
    }

    .stats-matrix-card {
      grid-column: 1 / -1;
      order: 3;

      .stats-grid {
        grid-template-columns: repeat(4, minmax(0, 1fr));
      }

      .stat-mini-card {
        border-bottom: none;
        border-right: 1px solid var(--ios-hairline);

        &:last-child {
          border-right: none;
        }
      }
    }

    .package-card {
      order: 4;
    }
  }

  @media (max-width: 768px) {
    .wallet-header {
      grid-template-columns: minmax(0, 1fr);
      gap: 12px;
    }

    .wallet-main-card,
    .stats-matrix-card,
    .image-credit-card,
    .package-card {
      grid-column: 1 / -1;
      order: unset;
    }

    .wallet-main-card,
    .image-credit-card,
    .package-card {
      padding: 16px;
      border-radius: 14px;
    }

    .wallet-main-card .wallet-balance .amount {
      font-size: 27px;
    }

    .stats-matrix-card {
      .stats-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }

      .stat-mini-card {
        padding: 12px 14px;
        border-right: 1px solid var(--ios-hairline);
        border-bottom: 1px solid var(--ios-hairline);

        &:nth-child(2n) {
          border-right: none;
        }

        &:nth-last-child(-n+2) {
          border-bottom: none;
        }

        .stat-v {
          font-size: 16px;
        }
      }
    }

    .section-header {
      align-items: stretch;
      flex-direction: column;
      gap: 10px;

      .section-actions {
        width: 100%;
        justify-content: space-between;
      }
    }

    .ios-view-segmented {
      flex: 1;
      display: flex;

      .seg-item {
        flex: 1;
        padding: 0 10px;
      }
    }

    .premium-table-card {
      border-radius: 16px;

      /deep/ .ant-card-body {
        padding: 14px;
      }
    }

    .filter-toolbar {
      flex-direction: column;
      align-items: stretch;
    }

    .filter-group {
      width: 100%;

      .custom-select,
      .custom-range-picker {
        width: 100% !important;
      }
    }

    .detail-modal-shell {
      padding: 14px;
    }

    .detail-hero {
      flex-direction: column;
      padding: 14px;
    }

    .detail-hero-metrics {
      flex: none;
      grid-template-columns: 1fr;
    }

    .detail-section {
      padding: 14px;
    }

    .detail-grid--meta {
      grid-template-columns: 1fr;
    }

    .billing-formula-row {
      flex-wrap: wrap;
    }

    .billing-formula-cost {
      margin-left: auto;
    }
  }
}
</style>
