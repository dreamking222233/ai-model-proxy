<template>
  <div class="request-log-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-left">
        <h2 class="page-title">请求日志</h2>
        <span class="page-desc">查看所有用户的 API 调用记录</span>
      </div>
      <div class="header-right">
        <a-button icon="reload" @click="handleFilter" :loading="loading">刷新</a-button>
      </div>
    </div>

    <!-- Filter Bar -->
    <div class="filter-card">
      <div class="filter-title">
        <a-icon type="filter" />
        <span>筛选条件</span>
      </div>
      <a-row :gutter="[16, 12]">
        <a-col :xs="24" :sm="12" :md="6">
          <a-input
            v-model="filters.model"
            placeholder="模型名称"
            allowClear
            @pressEnter="handleFilter"
          >
            <a-icon slot="prefix" type="robot" style="color: #8e8e93;" />
          </a-input>
        </a-col>
        <a-col :xs="24" :sm="12" :md="4">
          <a-select
            v-model="filters.status"
            placeholder="状态"
            allowClear
            style="width: 100%;"
            @change="handleStatusChange"
          >
            <a-select-option value="success">
              <a-badge status="success" text="成功" />
            </a-select-option>
            <a-select-option value="error">
              <a-badge status="error" text="错误" />
            </a-select-option>
            <a-select-option value="timeout">
              <a-badge status="warning" text="超时" />
            </a-select-option>
          </a-select>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6">
          <a-range-picker
            v-model="filters.dateRange"
            format="YYYY-MM-DD"
            :placeholder="['开始日期', '结束日期']"
            style="width: 100%;"
            @change="handleDateRangeChange"
          />
        </a-col>
        <a-col :xs="24" :sm="12" :md="4">
          <a-input
            v-model="filters.user_id"
            placeholder="用户 ID"
            allowClear
            @pressEnter="handleFilter"
          >
            <a-icon slot="prefix" type="user" style="color: #8e8e93;" />
          </a-input>
        </a-col>
        <a-col :xs="24" :sm="24" :md="4">
          <div class="filter-actions">
            <a-button type="primary" icon="search" @click="handleFilter">搜索</a-button>
            <a-button icon="undo" @click="handleReset">重置</a-button>
          </div>
        </a-col>
      </a-row>
    </div>

    <div v-if="hasUserFilter" class="summary-card">
      <div class="summary-header">
        <div class="summary-title-wrap">
          <h3 class="section-title">用户汇总</h3>
          <span class="summary-subtitle">按当前用户和时间筛选条件统计</span>
        </div>
        <div v-if="userSummary && userSummary.user" class="summary-user">
          <a-avatar :size="36" icon="user" style="background: #007aff; flex-shrink: 0;" />
          <div class="summary-user-meta">
            <div class="summary-user-name-row">
              <span class="summary-user-name">{{ userSummary.user.username || `用户 ${userSummary.user.id}` }}</span>
              <a-tag :color="userSummary.user.role === 'admin' ? 'purple' : 'blue'">
                {{ userSummary.user.role === 'admin' ? '管理员' : '用户' }}
              </a-tag>
              <a-tag :color="userSummary.user.status === 1 ? 'green' : 'red'">
                {{ userSummary.user.status === 1 ? '正常' : '禁用' }}
              </a-tag>
            </div>
            <div class="summary-user-desc">
              <span>ID: {{ userSummary.user.id }}</span>
              <span v-if="userSummary.user.email">{{ userSummary.user.email }}</span>
              <span>统计范围：{{ getSummaryRangeText() }}</span>
            </div>
          </div>
        </div>
      </div>

      <a-spin :spinning="userSummaryLoading">
        <a-row :gutter="[12, 12]" class="summary-stats" v-if="userSummary && userSummary.summary">
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-stat-card">
              <div class="summary-stat-label">请求数</div>
              <div class="summary-stat-value">{{ formatNumber(userSummary.summary.request_count) }}</div>
            </div>
          </a-col>
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-stat-card">
              <div class="summary-stat-label">总 Token</div>
              <div class="summary-stat-value">{{ formatNumber(userSummary.summary.total_tokens) }}</div>
            </div>
          </a-col>
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-stat-card">
              <div class="summary-stat-label">消费金额</div>
              <div class="summary-stat-value summary-stat-value--cost">${{ formatCurrency(userSummary.summary.total_cost) }}</div>
            </div>
          </a-col>
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-stat-card">
              <div class="summary-stat-label">成功率</div>
              <div class="summary-stat-value">{{ formatPercent(userSummary.summary.success_rate) }}%</div>
            </div>
          </a-col>
        </a-row>

        <a-row :gutter="[16, 4]" class="summary-metrics" v-if="userSummary && userSummary.summary">
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-metric-item">
              <span class="summary-metric-key">输入 Token</span>
              <span class="summary-metric-value">{{ formatNumber(userSummary.summary.input_tokens) }}</span>
            </div>
          </a-col>
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-metric-item">
              <span class="summary-metric-key">输出 Token</span>
              <span class="summary-metric-value">{{ formatNumber(userSummary.summary.output_tokens) }}</span>
            </div>
          </a-col>
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-metric-item">
              <span class="summary-metric-key">图片积分</span>
              <span class="summary-metric-value">{{ formatNumber(userSummary.summary.image_credits) }}</span>
            </div>
          </a-col>
          <a-col :xs="12" :sm="12" :md="6">
            <div class="summary-metric-item">
              <span class="summary-metric-key">平均响应</span>
              <span class="summary-metric-value">{{ formatDuration(userSummary.summary.avg_response_time_ms) }}</span>
            </div>
          </a-col>
          <a-col :xs="24" :sm="12" :md="12">
            <div class="summary-metric-item">
              <span class="summary-metric-key">最近请求时间</span>
              <span class="summary-metric-value">{{ userSummary.summary.last_request_at ? formatDate(userSummary.summary.last_request_at) : '-' }}</span>
            </div>
          </a-col>
          <a-col :xs="24" :sm="12" :md="12">
            <div class="summary-metric-item">
              <span class="summary-metric-key">最后登录</span>
              <span class="summary-metric-value">{{ userSummary && userSummary.user && userSummary.user.last_login_at ? formatUtcDate(userSummary.user.last_login_at) : '从未登录' }}</span>
            </div>
          </a-col>
        </a-row>
      </a-spin>
    </div>

    <!-- Table Section -->
    <div class="table-card">
      <div class="table-header">
        <h3 class="section-title">调用明细</h3>
        <div class="table-toolbar">
          <span class="table-total">共 {{ pagination.total }} 条记录</span>
          <a-button size="small" :icon="showActualModel ? 'eye-invisible' : 'eye'" @click="toggleActualModelVisible">
            {{ showActualModel ? '隐藏实际模型' : '显示实际模型' }}
          </a-button>
        </div>
      </div>
      <a-table
        :columns="visibleColumns"
        :data-source="logList"
        :loading="loading"
        :pagination="pagination"
        row-key="id"
        @change="handleTableChange"
        :expanded-row-keys="expandedRowKeys"
        :custom-row="customRow"
        :expand-icon-column-index="-1"
        :expand-icon-as-cell="false"
        :scroll="{ x: tableScrollX }"
        size="middle"
      >
        <template slot="expandedRowRender" slot-scope="record">
          <div class="compact-expand-panel">
            <div class="compact-expand-line">
              <span class="compact-expand-label">用量</span>
              <span class="compact-expand-metric">入 {{ formatNumber(getBillableInputTokens(record)) }}</span>
              <span class="compact-expand-metric">出 {{ formatNumber(record.output_tokens || 0) }}</span>
              <span v-if="getBillableCacheReadTokens(record) > 0" class="compact-expand-metric compact-expand-metric--cache">缓存读 {{ formatNumber(getBillableCacheReadTokens(record)) }}</span>
              <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-metric compact-expand-metric--cache-create">缓存建 {{ formatNumber(record.upstream_cache_creation_input_tokens || 0) }}</span>
              <span class="compact-expand-metric compact-expand-metric--total">合计 {{ formatNumber(record.total_tokens || 0) }}</span>
            </div>
            <div v-if="record.accounting_failed_after_success" class="compact-expand-line">
              <span class="compact-expand-label">计费</span>
              <span class="compact-expand-meta">上游已返回，余额不足导致本地未落账</span>
            </div>
            <div v-else class="compact-expand-line">
              <span class="compact-expand-label">日志详情</span>
              <template v-if="isRequestBilling(record)">
                <span class="compact-expand-meta">单次价格 ${{ formatPrice(record.request_price_snapshot) }} / 次</span>
              </template>
              <template v-else>
                <span class="compact-expand-meta">输入价格 ${{ formatPrice(record.input_price_per_million_snapshot) }} / 1M tokens</span>
                <span class="compact-expand-meta">补全价格 ${{ formatPrice(record.output_price_per_million_snapshot) }} / 1M tokens</span>
                <span v-if="getBillableCacheReadTokens(record) > 0 || record.upstream_cache_creation_input_tokens > 0" class="compact-expand-meta">缓存读取价格 ${{ formatPrice(getCacheReadPricePerMillion(record)) }} / 1M tokens</span>
                <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-meta">缓存创建价格 ${{ formatPrice(getCacheCreationPricePerMillion(record)) }} / 1M tokens</span>
              </template>
              <span class="compact-expand-meta">基础价格倍率 {{ formatMultiplier(record.price_multiplier_snapshot) }}</span>
              <span class="compact-expand-meta">用户倍率 x{{ formatMultiplier(getAdjustmentMultiplier(record)) }} · {{ getAdjustmentSourceLabel(record) }}</span>
              <span class="compact-expand-meta">综合价格倍率 {{ formatMultiplier(getEffectivePriceMultiplier(record)) }}</span>
              <a-tag v-if="isFastMode(record)" color="orange" class="fast-detail-tag">Fast 模式 x{{ formatMultiplier(getFastPriceMultiplier(record)) }}</a-tag>
              <a-tag v-if="isLongContext(record)" color="red" class="fast-detail-tag">计费上下文 x{{ formatMultiplier(getContextPriceMultiplier(record)) }}</a-tag>
            </div>
            <div v-if="!record.accounting_failed_after_success" class="compact-expand-line">
              <span class="compact-expand-label">计费过程</span>
              <template v-if="isRequestBilling(record)">
                <span class="compact-expand-metric">1 次 × ${{ formatPrice(record.request_price_snapshot) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }}</span>
              </template>
              <template v-else>
                <span class="compact-expand-metric">输入 {{ formatNumber(getBillableInputTokens(record)) }} × ${{ formatPrice(record.input_price_per_million_snapshot) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.input_cost || 0) }}</span>
                <span class="compact-expand-metric">输出 {{ formatNumber(record.output_tokens || 0) }} × ${{ formatPrice(record.output_price_per_million_snapshot) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.output_cost || 0) }}</span>
                <span v-if="getBillableCacheReadTokens(record) > 0" class="compact-expand-metric compact-expand-metric--cache">缓存 {{ formatNumber(getBillableCacheReadTokens(record)) }} × ${{ formatPrice(getCacheReadPricePerMillion(record)) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.cache_read_cost || 0) }}</span>
                <span v-if="record.upstream_cache_creation_input_tokens > 0" class="compact-expand-metric compact-expand-metric--cache-create">缓存创建 {{ formatNumber(getBillableCacheCreationTokens(record)) }} × ${{ formatPrice(getCacheCreationPricePerMillion(record)) }} × {{ formatMultiplier(getEffectivePriceMultiplier(record)) }} = ${{ formatCurrency(record.cache_creation_cost || 0) }}</span>
              </template>
              <strong class="compact-expand-metric compact-expand-metric--total">总计 ${{ formatCurrency(record.total_cost || 0) }}</strong>
            </div>
          </div>
        </template>

        <template slot="requestId" slot-scope="text">
          <div class="request-id-cell">
            <a-tooltip :title="text" placement="topLeft">
              <code class="request-id-code">{{ text ? text.substring(0, 10) + '...' : '-' }}</code>
            </a-tooltip>
            <a-tooltip v-if="text" title="复制请求 ID">
              <a-icon type="copy" class="copy-icon-inline" @click="copyText(text, '请求 ID')" />
            </a-tooltip>
          </div>
        </template>

        <template slot="username" slot-scope="text">
          <span class="username-cell">
            <a-avatar :size="20" icon="user" style="background: #007aff; margin-right: 6px; font-size: 10px; flex-shrink: 0;" />
            {{ text || '-' }}
          </span>
        </template>

        <template slot="requested_model" slot-scope="text">
          <a-tooltip :title="text || '-'" placement="topLeft">
            <a-tag class="model-tag model-tag--ellipsis">{{ text || '-' }}</a-tag>
          </a-tooltip>
        </template>

        <template slot="actual_model" slot-scope="text">
          <a-tooltip v-if="text" :title="text" placement="topLeft">
            <a-tag class="actual-model-tag actual-model-tag--ellipsis">{{ text }}</a-tag>
          </a-tooltip>
          <span v-else class="text-muted">-</span>
        </template>

        <template slot="channel_name" slot-scope="text">
          <a-tooltip :title="text || '-'" placement="topLeft">
            <span class="channel-cell channel-cell--ellipsis">{{ text || '-' }}</span>
          </a-tooltip>
        </template>

        <template slot="userMultiplier" slot-scope="text, record">
          <div class="user-multiplier-cell">
            <span class="user-multiplier-value">x{{ formatMultiplier(getAdjustmentMultiplier(record)) }}</span>
            <a-tag :color="getAdjustmentSourceColor(record)" class="user-multiplier-tag">
              {{ getAdjustmentSourceLabel(record) }}
            </a-tag>
          </div>
        </template>

        <template slot="total_cost" slot-scope="text, record">
          <span v-if="record.accounting_failed_after_success" class="text-muted">未落账</span>
          <span v-else-if="isImageRequest(record)" class="image-credit-cost">{{ formatNumber(getImageCreditsDisplay(record)) }} 积分</span>
          <div v-else-if="text != null && text > 0" class="cost-breakdown-cell">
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
                <span class="cost-text">${{ formatCurrency(text) }}</span>
                <span class="billing-mode" :class="{ 'fast': isFastMode(record) }">
                  {{ isFastMode(record) ? 'Fast' : '普通' }}
                </span>
              </div>
            </a-tooltip>
          </div>
          <span v-else-if="isAccountingFailureAfterSuccess(record)" class="text-warning">记账异常</span>
          <span v-else class="text-muted">$0.00</span>
        </template>

        <template slot="client_ip" slot-scope="text">
          <code v-if="text" class="ip-code">{{ text }}</code>
          <span v-else class="text-muted">-</span>
        </template>

        <template slot="tokens" slot-scope="text, record">
          <div v-if="isImageRequest(record)" class="token-cell token-cell--image">
            <div class="image-credit-row">
              <span class="image-credit-main">{{ formatNumber(getImageCreditsDisplay(record)) }} 图片积分</span>
              <span class="image-credit-meta">
                <template v-if="isVideoRequest(record)">{{ getImageSizeText(record) || '视频生成' }}</template>
                <template v-else>{{ getImageCountDisplay(record) }} 张<span v-if="getImageSizeText(record)"> · {{ getImageSizeText(record) }}</span> · {{ getRequestTypeText(record) }}</template>
              </span>
            </div>
            <div class="cache-detail cache-detail--image">
              <span class="cache-chip cache-chip--token">{{ isVideoRequest(record) ? '视频生成' : '图片生成' }}</span>
              <span class="cache-chip cache-chip--miss">Non-stream</span>
            </div>
          </div>
          <div v-else class="token-cell">
            <div class="token-bar">
              <div class="token-bar-segment token-bar-segment--input" :style="{ width: getTokenPercent(getBillableInputTokens(record), record.total_tokens) }"></div>
              <div class="token-bar-segment token-bar-segment--output" :style="{ width: getTokenPercent(record.output_tokens, record.total_tokens) }"></div>
            </div>
            <div class="token-detail">
              <span class="token-item">
                <span class="token-dot token-dot--input"></span>
                <span class="token-label">入</span>
                <span class="token-value">{{ formatNumber(getBillableInputTokens(record)) }}</span>
              </span>
              <span class="token-item">
                <span class="token-dot token-dot--output"></span>
                <span class="token-label">出</span>
                <span class="token-value">{{ formatNumber(record.output_tokens || 0) }}</span>
              </span>
              <span class="token-item token-item--total">
                <span class="token-label">合计</span>
                <span class="token-value">{{ formatNumber(record.total_tokens || 0) }}</span>
              </span>
            </div>
            <div v-if="hasPromptCacheUsage(record)" class="cache-detail">
              <span v-if="getBillableCacheReadTokens(record) > 0" class="cache-chip cache-chip--hit">缓存读取 {{ formatNumber(getBillableCacheReadTokens(record)) }}</span>
              <span v-if="record.upstream_cache_creation_input_tokens > 0" class="cache-chip cache-chip--miss">缓存创建 {{ formatNumber(record.upstream_cache_creation_input_tokens || 0) }}</span>
              <span v-if="isFastMode(record)" class="cache-chip cache-chip--token">Fast x{{ formatMultiplier(getFastPriceMultiplier(record)) }}</span>
              <span v-if="isLongContext(record)" class="cache-chip cache-chip--token">计费上下文 x{{ formatMultiplier(getContextPriceMultiplier(record)) }}</span>
            </div>
          </div>
        </template>

        <template slot="status" slot-scope="text, record">
          <div style="cursor: pointer;" @click.stop="handleStatusClick(record)">
            <a-badge v-if="record.accounting_failed_after_success" status="warning" text="计费失败" />
            <a-badge v-else-if="text === 'success'" status="success" text="成功" />
            <a-badge v-else-if="text === 'error' || text === 'failed'" status="error" text="失败" />
            <a-badge v-else-if="text === 'timeout'" status="warning" text="超时" />
            <a-badge v-else-if="text === 'pending'" status="processing" text="处理中" />
            <a-badge v-else status="default" :text="String(text || '-')" />
          </div>
        </template>

        <template slot="detailAction" slot-scope="text, record">
          <a-button type="link" size="small" @click.stop="handleStatusClick(record)">
            查看详情
          </a-button>
        </template>

        <template slot="responseTime" slot-scope="text">
          <span v-if="text != null" class="response-time" :class="getResponseTimeClass(text)">
            {{ formatResponseTime(text) }} <span class="response-time-unit">s</span>
          </span>
          <span v-else class="text-muted">-</span>
        </template>

        <template slot="is_stream" slot-scope="text, record">
          <a-tag v-if="text" color="blue" class="stream-tag">Stream</a-tag>
          <a-tag v-else-if="isImageRequest(record)" color="purple" class="stream-tag">Non-stream</a-tag>
          <span v-else class="text-muted">-</span>
        </template>

        <template slot="createdAt" slot-scope="text">
          <span class="time-text">{{ text ? formatDate(text) : '-' }}</span>
        </template>
      </a-table>
    </div>

    <!-- Error Detail Modal -->
    <a-modal
      v-model="errorModalVisible"
      :title="errorModalTitle"
      :width="980"
      :footer="null"
      :getContainer="getModalContainer"
      :bodyStyle="{ padding: '0' }"
      wrapClassName="request-detail-modal"
    >
      <div class="detail-modal-shell">
        <div class="detail-hero">
          <div class="detail-hero-main">
            <div class="detail-title-row">
              <span class="detail-title">{{ errorModalTitle }}</span>
              <a-badge v-if="selectedRecord.accounting_failed_after_success" status="warning" text="计费失败" />
              <a-badge v-else-if="selectedRecord.status === 'success'" status="success" text="成功" />
              <a-badge v-else-if="selectedRecord.status === 'error' || selectedRecord.status === 'failed'" status="error" text="失败" />
              <a-badge v-else-if="selectedRecord.status === 'timeout'" status="warning" text="超时" />
              <a-badge v-else-if="selectedRecord.status === 'pending'" status="processing" text="处理中" />
              <a-badge v-else status="default" :text="String(selectedRecord.status || '-')" />
              <a-tag v-if="selectedRecord.request_source === 'site_chat'" color="blue">站内对话</a-tag>
              <a-tag v-if="selectedRecord.request_type" class="detail-chip">{{ getRequestTypeText(selectedRecord) }}</a-tag>
            </div>
            <div class="detail-subtitle">
              <div class="detail-subtitle-line">
                <span class="detail-label">请求 ID</span>
                <code class="request-id-code">{{ selectedRecord.request_id || '-' }}</code>
                <a-icon v-if="selectedRecord.request_id" type="copy" class="copy-icon-inline" @click="copyText(selectedRecord.request_id, '请求 ID')" />
              </div>
              <div class="detail-subtitle-line detail-subtitle-line--muted">
                <span v-if="selectedRecord.username">用户 {{ selectedRecord.username }}</span>
                <span v-if="selectedRecord.channel_name">渠道 {{ selectedRecord.channel_name }}</span>
              </div>
            </div>
          </div>
          <div class="detail-hero-metrics">
            <div class="hero-metric">
              <span class="hero-metric-label">响应时间</span>
              <span v-if="selectedRecord.response_time_ms != null" class="hero-metric-value" :class="getResponseTimeClass(selectedRecord.response_time_ms)">
                {{ formatResponseTime(selectedRecord.response_time_ms) }}<span class="response-time-unit">s</span>
              </span>
              <span v-else class="hero-metric-value text-muted">-</span>
            </div>
            <div class="hero-metric">
              <span class="hero-metric-label">请求时间</span>
              <span class="hero-metric-value">{{ selectedRecord.created_at ? formatDate(selectedRecord.created_at) : '-' }}</span>
            </div>
            <div class="hero-metric">
              <span class="hero-metric-label">客户端 IP</span>
              <code v-if="selectedRecord.client_ip" class="ip-code">{{ selectedRecord.client_ip }}</code>
              <span v-else class="hero-metric-value text-muted">-</span>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <div class="detail-section-title">基础信息</div>
          <div class="detail-grid detail-grid--meta">
            <div class="detail-item">
              <span class="detail-item-label">用户</span>
              <span class="detail-item-value">{{ selectedRecord.username || '-' }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">请求模型</span>
              <a-tag class="model-tag">{{ selectedRecord.requested_model || '-' }}</a-tag>
            </div>
            <div v-if="showActualModel" class="detail-item">
              <span class="detail-item-label">实际模型</span>
              <a-tag v-if="selectedRecord.actual_model" class="actual-model-tag">{{ selectedRecord.actual_model }}</a-tag>
              <span v-else class="detail-item-value text-muted">-</span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">渠道</span>
              <span class="detail-item-value">{{ selectedRecord.channel_name || '-' }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">请求分组</span>
              <span class="detail-item-value">
                {{ selectedRecord.group_name_snapshot || selectedRecord.group_name || '-' }}
                <span v-if="selectedRecord.group_multiplier_snapshot != null" class="detail-item-subtext">倍率 x{{ formatMultiplier(selectedRecord.group_multiplier_snapshot) }}</span>
              </span>
            </div>
            <div class="detail-item">
              <span class="detail-item-label">思考等级</span>
              <span class="detail-item-value">{{ formatRequestReasoning(selectedRecord) }}</span>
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
            <span class="detail-empty-text">{{ formatNumber(getImageCreditsDisplay(selectedRecord)) }} 图片积分 / {{ getImageCountDisplay(selectedRecord) }} 张</span>
            <span v-if="getImageSizeText(selectedRecord)" class="detail-empty-hint">{{ getImageSizeText(selectedRecord) }}</span>
          </div>
          <div v-else class="detail-kpi-grid">
            <div class="detail-kpi-card detail-kpi-card--input">
              <span class="detail-kpi-label">输入</span>
              <span class="detail-kpi-value">{{ formatNumber(getBillableInputTokens(selectedRecord)) }}</span>
              <span class="detail-kpi-hint">原始 {{ formatNumber(getRawInputTokens(selectedRecord)) }} × Token倍率 {{ formatMultiplier(selectedRecord.token_multiplier_snapshot) }}</span>
            </div>
            <div class="detail-kpi-card detail-kpi-card--output">
              <span class="detail-kpi-label">输出</span>
              <span class="detail-kpi-value">{{ formatNumber(selectedRecord.output_tokens || 0) }}</span>
              <span class="detail-kpi-hint">原始 {{ formatNumber(getRawOutputTokens(selectedRecord)) }}</span>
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
            <div v-if="selectedRecord.upstream_cache_creation_input_tokens > 0" class="detail-kpi-card detail-kpi-card--cache-create">
              <span class="detail-kpi-label">缓存创建</span>
              <span class="detail-kpi-value">{{ formatNumber(selectedRecord.upstream_cache_creation_input_tokens || 0) }}</span>
              <span class="detail-kpi-hint">按缓存创建价格计费</span>
            </div>
          </div>
        </div>

        <div v-if="hasPromptCacheUsage(selectedRecord)" class="detail-section">
          <div class="detail-section-title">真实上游缓存</div>
          <div class="detail-chip-row">
            <a-tag color="blue">{{ getPromptCacheStatusText(selectedRecord) }}</a-tag>
            <a-tag v-if="getBillableCacheReadTokens(selectedRecord) > 0" color="geekblue">缓存读取 {{ formatNumber(getBillableCacheReadTokens(selectedRecord)) }} tok</a-tag>
            <a-tag v-if="selectedRecord.upstream_cache_creation_input_tokens > 0" color="cyan">缓存创建 {{ formatNumber(selectedRecord.upstream_cache_creation_input_tokens || 0) }} tok</a-tag>
            <a-tag color="purple">计费输入 {{ formatNumber(getBillableInputTokens(selectedRecord)) }} tok</a-tag>
            <a-tag v-if="isFastMode(selectedRecord)" color="volcano">Fast x{{ formatMultiplier(getFastPriceMultiplier(selectedRecord)) }}</a-tag>
            <a-tag v-if="isLongContext(selectedRecord)" color="red">计费上下文 {{ formatNumber(getContextTokens(selectedRecord)) }} tok x{{ formatMultiplier(getContextPriceMultiplier(selectedRecord)) }}</a-tag>
          </div>
        </div>

        <div v-if="!isImageRequest(selectedRecord) && !selectedRecord.accounting_failed_after_success" class="detail-section">
          <div class="detail-section-title">计费详情</div>
          <div class="billing-panel">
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
              <span class="error-message-title">错误详情</span>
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
  </div>
</template>

<script>
import { getRequestUserSummary, listRequestLogs } from '@/api/system'
import { formatDate, formatUtcDate } from '@/utils'
import { formatRequestReasoning } from '@/utils/requestReasoning'

export default {
  name: 'RequestLog',
  data() {
    return {
      loading: false,
      userSummaryLoading: false,
      logList: [],
      userSummary: null,
      showActualModel: true,
      filters: {
        model: '',
        status: undefined,
        dateRange: [],
        user_id: ''
      },
      errorModalVisible: false,
      selectedRecord: {},
      pagination: {
        current: 1,
        pageSize: 20,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`,
        pageSizeOptions: ['10', '20', '50', '100']
      },
      expandedRowKeys: [],
      columns: [
        {
          title: '请求 ID',
          dataIndex: 'request_id',
          key: 'requestId',
          width: 130,
          scopedSlots: { customRender: 'requestId' }
        },
        {
          title: '用户',
          dataIndex: 'username',
          key: 'username',
          width: 120,
          scopedSlots: { customRender: 'username' }
        },
        {
          title: '请求模型',
          dataIndex: 'requested_model',
          key: 'requested_model',
          width: 140,
          ellipsis: true,
          scopedSlots: { customRender: 'requested_model' }
        },
        {
          title: '实际模型',
          dataIndex: 'actual_model',
          key: 'actual_model',
          width: 140,
          ellipsis: true,
          scopedSlots: { customRender: 'actual_model' }
        },
        {
          title: '渠道',
          dataIndex: 'channel_name',
          key: 'channel_name',
          width: 140,
          ellipsis: true,
          scopedSlots: { customRender: 'channel_name' }
        },
        {
          title: '分组',
          dataIndex: 'group_name_snapshot',
          key: 'group_name_snapshot',
          width: 130,
          ellipsis: true,
          customRender: (text, record) => text || record.group_name || '-'
        },
        {
          title: '思考等级',
          dataIndex: 'reasoning_snapshot',
          key: 'reasoning_snapshot',
          width: 170,
          customRender: (text, record) => formatRequestReasoning(record)
        },
        {
          title: '用量',
          key: 'tokens',
          width: 300,
          scopedSlots: { customRender: 'tokens' }
        },
        {
          title: '状态',
          dataIndex: 'status',
          key: 'status',
          width: 90,
          align: 'center',
          scopedSlots: { customRender: 'status' }
        },
        {
          title: '详情',
          key: 'detailAction',
          width: 100,
          align: 'center',
          scopedSlots: { customRender: 'detailAction' }
        },
        {
          title: '响应时间',
          dataIndex: 'response_time_ms',
          key: 'responseTime',
          width: 110,
          align: 'right',
          scopedSlots: { customRender: 'responseTime' }
        },
        {
          title: '用户倍率',
          dataIndex: 'adjustment_price_multiplier_snapshot',
          key: 'userMultiplier',
          width: 120,
          align: 'center',
          scopedSlots: { customRender: 'userMultiplier' }
        },
        {
          title: '计费',
          dataIndex: 'total_cost',
          key: 'total_cost',
          width: 180,
          align: 'right',
          scopedSlots: { customRender: 'total_cost' }
        },
        {
          title: 'IP地址',
          dataIndex: 'client_ip',
          key: 'client_ip',
          width: 130,
          scopedSlots: { customRender: 'client_ip' }
        },
        {
          title: '流式',
          dataIndex: 'is_stream',
          key: 'is_stream',
          width: 70,
          align: 'center',
          scopedSlots: { customRender: 'is_stream' }
        },
        {
          title: '时间',
          dataIndex: 'created_at',
          key: 'createdAt',
          width: 170,
          scopedSlots: { customRender: 'createdAt' }
        }
      ]
    }
  },
  computed: {
    visibleColumns() {
      if (this.showActualModel) return this.columns
      return this.columns.filter(column => column.key !== 'actual_model')
    },
    tableScrollX() {
      return this.visibleColumns.reduce((total, column) => total + (column.width || 120), 0)
    },
    hasUserFilter() {
      return String(this.filters.user_id || '').trim() !== ''
    },
    errorModalTitle() {
      if (!this.selectedRecord.status) return '请求详情'
      const statusMap = {
        'success': '请求详情 - 成功',
        'error': '请求详情 - 失败',
        'failed': '请求详情 - 失败',
        'timeout': '请求详情 - 超时',
        'pending': '请求详情 - 处理中'
      }
      return statusMap[this.selectedRecord.status] || '请求详情'
    }
  },
  mounted() {
    // Check if user_id is passed from route query
    if (this.$route.query.user_id) {
      this.filters.user_id = this.$route.query.user_id
    }
    this.fetchList()
  },
  methods: {
    formatRequestReasoning,
    formatDate,
    formatUtcDate,
    buildRequestParams() {
      const params = {
        page: this.pagination.current,
        page_size: this.pagination.pageSize,
        platform_only: true
      }
      if (this.filters.model) {
        params.model = this.filters.model
      }
      if (this.filters.status) {
        params.status = this.filters.status
      }
      if (this.hasUserFilter) {
        params.user_id = String(this.filters.user_id).trim()
      }
      if (this.filters.dateRange && this.filters.dateRange.length === 2) {
        params.start_date = this.filters.dateRange[0].format('YYYY-MM-DD')
        params.end_date = this.filters.dateRange[1].format('YYYY-MM-DD')
      }
      return params
    },
    getStatusColor(status) {
      const map = {
        success: 'green',
        error: 'red',
        timeout: 'orange'
      }
      return map[status] || 'default'
    },
    isVideoRequest(record) {
      return !!record && String(record.request_type || '') === 'video_generation'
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
    getRequestTypeText(record) {
      const map = {
        image_generation: '图片请求',
        video_generation: '视频生成',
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
      if (this.isRequestBilling(record)) {
        return '按请求计费'
      }
      const map = {
        token: '按 Token 计费',
        request: '按请求计费',
        subscription: '套餐计费',
        free: '免费'
      }
      return map[String(record && record.billing_type || 'token')] || '按 Token 计费'
    },
    formatQuotaAmount(value, metric) {
      if (metric === 'cost_usd') {
        return `$${Number(value || 0).toFixed(2)}`
      }
      return `${this.formatNumber(value)} Token`
    },
    getResponseTimeClass(ms) {
      if (ms <= 1000) return 'response-time--fast'
      if (ms <= 5000) return 'response-time--normal'
      return 'response-time--slow'
    },
    formatResponseTime(ms) {
      return (Number(ms || 0) / 1000).toFixed(2)
    },
    getTokenPercent(part, total) {
      if (!total || !part) return '0%'
      return Math.round((part / total) * 100) + '%'
    },
    formatNumber(num) {
      if (num === null || num === undefined) return '0'
      return Number(num).toLocaleString()
    },
    formatCurrency(amount) {
      return Number(amount || 0).toFixed(6)
    },
    formatPrice(amount) {
      return Number(amount || 0).toFixed(6)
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
    getAdjustmentMultiplier(record) {
      const value = record && record.adjustment_price_multiplier_snapshot != null
        ? record.adjustment_price_multiplier_snapshot
        : record && record.price_multiplier_snapshot
      const num = Number(value == null ? 1 : value)
      return Number.isFinite(num) && num > 0 ? num : 1
    },
    getAdjustmentSourceLabel(record) {
      const source = String(record && record.price_adjustment_source_snapshot || '').toLowerCase()
      const map = {
        user: '用户专属',
        global: '全局',
        default: '默认'
      }
      return map[source] || '历史'
    },
    getAdjustmentSourceColor(record) {
      const source = String(record && record.price_adjustment_source_snapshot || '').toLowerCase()
      const map = {
        user: 'purple',
        global: 'blue',
        default: 'default'
      }
      return map[source] || 'default'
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
    getBillableCacheCreationTokens(record) {
      return Math.floor(Number(record && record.upstream_cache_creation_input_tokens || 0) * Number(record && record.token_multiplier_snapshot || 1))
    },
    getBillableInputTokens(record) {
      return Number(record && (record.billable_input_tokens != null ? record.billable_input_tokens : record.input_tokens) || 0)
    },
    getBillableCacheReadTokens(record) {
      return Number(record && (record.billable_cache_read_input_tokens != null ? record.billable_cache_read_input_tokens : record.upstream_cache_read_input_tokens) || 0)
    },
    getTokenMultiplier(record) {
      return Number(record && record.token_multiplier_snapshot != null ? record.token_multiplier_snapshot : 1)
    },
    getRawInputTokens(record) {
      return Number(record && (record.raw_input_tokens != null ? record.raw_input_tokens : record.input_tokens) || 0)
    },
    getRawOutputTokens(record) {
      return Number(record && (record.raw_output_tokens != null ? record.raw_output_tokens : record.output_tokens) || 0)
    },
    getRawCacheReadTokens(record) {
      return Number(record && (record.upstream_cache_read_input_tokens != null ? record.upstream_cache_read_input_tokens : 0) || 0)
    },
    formatPercent(value) {
      return Number(value || 0).toFixed(1)
    },
    formatDuration(ms) {
      if (!ms) return '-'
      return `${(Number(ms) / 1000).toFixed(2)} s`
    },
    getSummaryRangeText() {
      if (this.filters.dateRange && this.filters.dateRange.length === 2) {
        return `${this.filters.dateRange[0].format('YYYY-MM-DD')} 至 ${this.filters.dateRange[1].format('YYYY-MM-DD')}`
      }
      return '全部时间'
    },
    hasPromptCacheUsage(record) {
      if (!record) return false
      return Boolean(
        Number(record.upstream_cache_read_input_tokens || 0) > 0 ||
        Number(record.upstream_cache_creation_input_tokens || 0) > 0
      )
    },
    getPromptCacheStatusText(record) {
      const map = {
        READ: '缓存读取',
        WRITE: '缓存创建',
        MIXED: '读写混合',
        NONE: '已尝试未命中',
        BYPASS: '未启用'
      }
      return map[String(record && record.upstream_prompt_cache_status || 'BYPASS')] || '未启用'
    },
    async fetchList() {
      this.loading = true
      this.expandedRowKeys = []
      try {
        const params = this.buildRequestParams()
        if (this.hasUserFilter) {
          this.userSummary = null
        } else {
          this.userSummary = null
          this.userSummaryLoading = false
        }
        const res = await listRequestLogs(params)
        const data = res.data || {}
        this.logList = data.list || []
        this.pagination.total = data.total || 0
        if (this.hasUserFilter) {
          await this.fetchUserSummary(params)
        } else {
          this.userSummary = null
        }
      } catch (err) {
        console.error('Failed to fetch request logs:', err)
      } finally {
        this.loading = false
      }
    },
    async fetchUserSummary(params) {
      this.userSummaryLoading = true
      try {
        const res = await getRequestUserSummary({
          user_id: params.user_id,
          start_date: params.start_date,
          end_date: params.end_date,
          platform_only: true
        })
        this.userSummary = res.data || null
      } catch (err) {
        this.userSummary = null
        console.error('Failed to fetch user summary:', err)
      } finally {
        this.userSummaryLoading = false
      }
    },
    handleFilter() {
      this.pagination.current = 1
      this.fetchList()
    },
    handleDateRangeChange() {
      this.handleFilter()
    },
    handleStatusChange() {
      this.handleFilter()
    },
    toggleActualModelVisible() {
      this.showActualModel = !this.showActualModel
    },
    handleReset() {
      this.filters = {
        model: '',
        status: undefined,
        dateRange: [],
        user_id: ''
      }
      this.userSummary = null
      this.pagination.current = 1
      this.fetchList()
    },
    handleTableChange(pagination) {
      this.pagination.current = pagination.current
      this.pagination.pageSize = pagination.pageSize
      this.fetchList()
    },
    toggleExpandedRow(record) {
      const key = record && record.id
      if (key == null) return
      this.expandedRowKeys = this.expandedRowKeys[0] === key ? [] : [key]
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
    handleStatusClick(record) {
      this.selectedRecord = { ...record }
      this.errorModalVisible = true
    },
    copyErrorMessage() {
      if (this.selectedRecord.error_message) {
        navigator.clipboard.writeText(this.selectedRecord.error_message).then(() => {
          this.$message.success('错误信息已复制到剪贴板')
        }).catch(() => {
          this.$message.error('复制失败')
        })
      }
    },
    copyText(text, label = '内容') {
      if (!text) return
      navigator.clipboard.writeText(text).then(() => {
        this.$message.success(`${label}已复制到剪贴板`)
      }).catch(() => {
        this.$message.error('复制失败')
      })
    },
    getModalContainer() {
      return this.$el || document.body
    }
  }
}
</script>

<style lang="less" scoped>
.request-log-page {
  padding: 0;

  .section-title {
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: var(--ios-label-primary, #1c1c1e);
    margin: 0;
    padding-left: 10px;
    border-left: 3px solid var(--ios-blue, #007aff);
    line-height: 1.3;
  }

  /* ===== Shared Optical Glass Surface ===== */
  .page-header,
  .filter-card,
  .summary-card,
  .table-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    margin-bottom: 16px;
  }

  /* ===== Page Header ===== */
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px 12px;
    padding: 18px 22px;

    .header-left {
      display: flex;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 4px 12px;
      min-width: 0;
      flex: 1 1 200px;
    }

    .header-right {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }

    .page-title {
      font-size: 21px;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0;
      line-height: 1.25;
    }

    .page-desc {
      font-size: 13px;
      color: var(--ios-label-tertiary, #6e6e73);
    }
  }

  /* ===== Filter Card ===== */
  .filter-card {
    padding: 18px 22px;

    .filter-title {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ios-label-secondary, #48484a);
      margin-bottom: 14px;
      display: flex;
      align-items: center;
      gap: 6px;

      .anticon {
        color: var(--ios-blue, #007aff);
      }
    }

    .filter-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      justify-content: flex-end;
    }
  }

  /* ===== Summary Card ===== */
  .summary-card {
    padding: 18px 22px;

    .summary-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 14px 16px;
      margin-bottom: 16px;
    }

    .summary-title-wrap {
      display: flex;
      flex-direction: column;
      gap: 5px;
      min-width: 0;
    }

    .summary-subtitle {
      font-size: 12.5px;
      color: var(--ios-label-tertiary, #6e6e73);
    }

    .summary-user {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      min-width: 0;
      max-width: 100%;
    }

    .summary-user-meta {
      min-width: 0;
      flex: 1;
    }

    .summary-user-name-row {
      display: flex;
      align-items: center;
      gap: 6px 8px;
      flex-wrap: wrap;
      margin-bottom: 4px;

      /deep/ .ant-tag {
        margin-right: 0;
      }
    }

    .summary-user-name {
      font-size: 15px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      overflow-wrap: anywhere;
    }

    .summary-user-desc {
      display: flex;
      flex-wrap: wrap;
      gap: 4px 12px;
      font-size: 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-variant-numeric: tabular-nums;
      overflow-wrap: anywhere;
    }

    .summary-stats {
      margin-bottom: 10px;
    }

    .summary-stat-card {
      height: 100%;
      padding: 14px 16px;
      border-radius: 12px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .summary-stat-label {
      font-size: 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin-bottom: 6px;
    }

    .summary-stat-value {
      font-size: 22px;
      line-height: 1.15;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--ios-label-primary, #1c1c1e);
      font-variant-numeric: tabular-nums;
      word-break: break-word;

      &--cost {
        color: var(--ios-orange, #c96a00);
      }
    }

    .summary-metric-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      padding: 10px 0;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .summary-metric-key {
      font-size: 12.5px;
      color: var(--ios-label-tertiary, #6e6e73);
      flex-shrink: 0;
    }

    .summary-metric-value {
      font-size: 13px;
      color: var(--ios-label-primary, #1c1c1e);
      font-weight: 600;
      text-align: right;
      font-variant-numeric: tabular-nums;
      overflow-wrap: anywhere;
    }
  }

  /* ===== Table Card ===== */
  .table-card {
    padding: 18px 22px;
    margin-bottom: 0;

    .table-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px 12px;
      margin-bottom: 14px;
    }

    .table-toolbar {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      justify-content: flex-end;
    }

    .table-total {
      font-size: 12.5px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-variant-numeric: tabular-nums;
    }
  }

  /* ===== Table Styling ===== */
  /deep/ .ant-table {
    .ant-table-thead > tr > th {
      background: rgba(242, 245, 250, 0.72);
      color: var(--ios-label-tertiary, #6e6e73);
      font-weight: 600;
      font-size: 12px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .ant-table-tbody > tr {
      transition: background-color 0.14s ease;

      &:hover:not(.ant-table-expanded-row) > td {
        background-color: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
      }

      > td {
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        font-size: 13px;
        vertical-align: top;
      }
    }

    .ant-table-tbody > tr > td .ant-tag {
      white-space: nowrap;
    }
  }

  /* ===== Request ID ===== */
  .request-id-code {
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-size: 11px;
    color: var(--ios-label-secondary, #48484a);
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    padding: 2px 7px;
    border-radius: 6px;
    cursor: pointer;
    overflow-wrap: anywhere;
    transition: background-color 0.16s ease, color 0.16s ease;

    &:hover {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
    }
  }

  .request-id-cell {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  /* ===== Username Cell ===== */
  .username-cell {
    display: flex;
    align-items: center;
    font-size: 13px;
    color: var(--ios-label-primary, #1c1c1e);
    font-weight: 500;
  }

  /* ===== Model Tag ===== */
  .model-tag {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border-color: transparent;
    color: var(--ios-blue, #007aff);
    border-radius: 999px;
    font-size: 12px;
    padding: 0 9px;
    max-width: 100%;

    &--ellipsis {
      display: inline-block;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      vertical-align: middle;
    }
  }

  .actual-model-tag {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    border-color: transparent;
    color: var(--ios-green, #248a3d);
    border-radius: 999px;
    font-size: 12px;
    padding: 0 9px;
    max-width: 100%;

    &--ellipsis {
      display: inline-block;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      vertical-align: middle;
    }
  }

  /* ===== Channel Cell ===== */
  .channel-cell {
    font-size: 13px;
    color: var(--ios-label-secondary, #48484a);

    &--ellipsis {
      display: inline-block;
      max-width: 100%;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      vertical-align: middle;
    }
  }

  .image-credit-meta {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
    white-space: nowrap;
  }

  .cache-detail--image {
    margin-top: 4px;
  }

  .image-credit-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: nowrap;
  }

  .image-credit-main,
  .image-credit-cost {
    color: var(--ios-indigo, #5856d6);
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  .model-cell {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .copy-icon-inline {
    font-size: 12px;
    color: var(--ios-label-quaternary, #8e8e93);
    cursor: pointer;
    transition: color 0.16s ease, transform 0.12s ease;
    flex-shrink: 0;

    &:hover {
      color: var(--ios-blue, #007aff);
      transform: scale(1.12);
    }

    &:active {
      transform: scale(0.95);
    }
  }

  /* ===== Cost Text ===== */
  .cost-text {
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-size: 13.5px;
    color: var(--ios-orange, #c96a00);
    font-weight: 700;
    cursor: help;
    border-bottom: 1px dotted rgba(201, 106, 0, 0.35);
  }

  .cost-breakdown-cell {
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

    .billing-mode {
      font-size: 10.5px;
      color: var(--ios-label-quaternary, #8e8e93);
      font-weight: 600;
      &.fast {
        color: var(--ios-orange, #c96a00);
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        padding: 0 5px;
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

  .user-multiplier-cell {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    min-width: 76px;
  }

  .user-multiplier-value {
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    line-height: 1;
  }

  .user-multiplier-tag {
    margin-right: 0;
    line-height: 18px;
  }

  .cost-tooltip-content {
    padding: 4px;
    max-width: min(360px, calc(100vw - 48px));
    .tooltip-line {
      font-size: 12px;
      line-height: 1.55;
      white-space: normal;
      word-break: break-word;
      font-variant-numeric: tabular-nums;
      &.cache { color: #64d2ff; }
      &.fast { color: #bfafff; font-weight: 600; }
    }
  }

  .compact-expand-panel {
    padding: 12px 14px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 12px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .compact-expand-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px 8px;
    font-size: 12px;
    color: var(--ios-label-secondary, #48484a);
    line-height: 1.45;
    font-variant-numeric: tabular-nums;
  }

  .compact-expand-line--error {
    color: var(--ios-red, #d70015);
  }

  .compact-expand-label {
    color: var(--ios-label-tertiary, #6e6e73);
    min-width: 44px;
    font-weight: 600;
  }

  .compact-expand-meta,
  .compact-expand-metric {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  .compact-expand-metric--cache {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    border-color: transparent;
    color: var(--ios-blue, #007aff);
  }

  .compact-expand-metric--cache-create {
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    border-color: transparent;
    color: var(--ios-orange, #c96a00);
  }

  .compact-expand-metric--total {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    border-color: transparent;
    color: var(--ios-green, #248a3d);
    font-weight: 600;
  }

  .compact-expand-error {
    color: var(--ios-red, #d70015);
    display: inline-block;
    max-width: 100%;
    word-break: break-all;
  }

  /* ===== IP Code ===== */
  .ip-code {
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-size: 11px;
    color: var(--ios-label-secondary, #48484a);
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    padding: 2px 7px;
    border-radius: 6px;
  }

  /* ===== Token Cell ===== */
  .token-cell {
    .token-bar {
      display: flex;
      height: 4px;
      border-radius: 999px;
      background: rgba(118, 118, 128, 0.14);
      overflow: hidden;
      margin-bottom: 8px;

      &-segment {
        height: 100%;
        transition: width 0.25s ease;

        &--input {
          background: var(--ios-blue, #007aff);
        }

        &--output {
          background: #30b0c7;
        }
      }
    }

    .token-detail {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 6px;
    }

    .token-item {
      display: flex;
      align-items: center;
      gap: 4px;

      &--total {
        margin-left: auto;
        padding-left: 10px;
        border-left: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }
    }

    .token-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      flex-shrink: 0;

      &--input {
        background: var(--ios-blue, #007aff);
      }

      &--output {
        background: #30b0c7;
      }
    }

    .token-label {
      font-size: 11px;
      color: var(--ios-label-tertiary, #6e6e73);
    }

    .token-value {
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 12px;
      color: var(--ios-label-secondary, #48484a);
      font-weight: 500;
    }

    .token-item--total .token-value {
      color: var(--ios-label-primary, #1c1c1e);
      font-weight: 600;
      font-size: 12.5px;
    }

    .cache-detail {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }

    .cache-chip {
      padding: 1px 8px;
      border-radius: 999px;
      font-size: 11px;
      line-height: 18px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      color: var(--ios-label-secondary, #48484a);
      font-variant-numeric: tabular-nums;

      &--hit {
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
        color: var(--ios-green, #248a3d);
      }

      &--miss {
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
      }

      &--token {
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        color: var(--ios-orange, #c96a00);
      }
    }
  }

  .modal-cache-summary {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }

  /deep/ .request-detail-modal {
    .ant-modal-content {
      border-radius: 20px;
      overflow: hidden;
      background: var(--ios-canvas-solid, #ebf0f6);
    }

    .ant-modal-header {
      padding: 16px 22px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      background: rgba(255, 255, 255, 0.94);
    }

    .ant-modal-body {
      background: var(--ios-canvas-solid, #ebf0f6);
    }
  }

  .detail-modal-shell {
    padding: 20px;
  }

  .detail-hero,
  .detail-section,
  .no-error-message {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 16px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
  }

  .detail-hero {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
  }

  .detail-hero-main {
    min-width: 0;
    flex: 1 1 280px;
  }

  .detail-title-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 10px;
    margin-bottom: 10px;
  }

  .detail-title {
    font-size: 17px;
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
    gap: 8px;
    flex-wrap: wrap;
    color: var(--ios-label-secondary, #48484a);
  }

  .detail-subtitle-line--muted {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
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
    flex: 1 1 320px;
    min-width: 0;
  }

  .hero-metric {
    padding: 12px 14px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 12px;
    min-width: 0;
  }

  .hero-metric-label {
    display: block;
    margin-bottom: 5px;
  }

  .hero-metric-value {
    font-size: 13.5px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    word-break: break-word;
  }

  .detail-section {
    padding: 16px 18px;
    margin-bottom: 14px;
  }

  .detail-section-title {
    font-size: 14px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    margin-bottom: 12px;
    padding-left: 9px;
    border-left: 3px solid var(--ios-blue, #007aff);
    display: flex;
    align-items: center;
    gap: 8px;
    line-height: 1.25;
  }

  .detail-grid {
    display: grid;
    gap: 10px;
  }

  .detail-grid--meta {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .detail-item {
    padding: 11px 14px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 12px;
    min-width: 0;
  }

  .detail-item-label {
    display: block;
    margin-bottom: 5px;
  }

  .detail-item-value {
    font-size: 13px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    word-break: break-word;
  }

  .detail-item-subtext {
    display: inline-block;
    margin-left: 6px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-weight: 400;
  }

  .detail-kpi-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 10px;
  }

  .detail-kpi-card {
    padding: 12px 14px;
    border-radius: 12px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    min-width: 0;
  }

  .detail-kpi-card--input {
    border-color: rgba(0, 122, 255, 0.22);
    background: rgba(0, 122, 255, 0.05);
  }

  .detail-kpi-card--output {
    border-color: rgba(48, 176, 199, 0.26);
    background: rgba(48, 176, 199, 0.06);
  }

  .detail-kpi-card--cache,
  .detail-kpi-card--cache-create {
    border-color: rgba(0, 122, 255, 0.18);
    background: rgba(0, 122, 255, 0.04);
  }

  .detail-kpi-card--total {
    border-color: rgba(255, 149, 0, 0.24);
    background: rgba(255, 149, 0, 0.06);
  }

  .detail-kpi-value {
    display: block;
    margin: 4px 0;
    font-size: 20px;
    line-height: 1.15;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
    word-break: break-word;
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

    /deep/ .ant-tag {
      margin-right: 0;
    }
  }

  .billing-panel {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .billing-price-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
  }

  .billing-price-card {
    padding: 12px 14px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    min-width: 0;
  }

  .billing-price-value {
    display: block;
    margin: 4px 0;
    font-size: 19px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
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
    padding: 11px 14px;
    border-radius: 12px;
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  .billing-formula-row--cache {
    border-color: rgba(0, 122, 255, 0.18);
    background: rgba(0, 122, 255, 0.045);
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
    font-size: 12px;
    font-weight: 600;
  }

  .billing-formula-tag--output {
    background: rgba(48, 176, 199, 0.14);
    color: #0071a4;
  }

  .billing-formula-tag--cache {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }

  .billing-formula-tag--muted {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.14));
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .billing-formula-text {
    flex: 1;
    min-width: 0;
    color: var(--ios-label-secondary, #48484a);
    line-height: 1.55;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
  }

  .billing-formula-cost {
    flex-shrink: 0;
    font-size: 14px;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
  }

  .billing-total-row {
    justify-content: space-between;
    align-items: center;
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    border-color: rgba(255, 149, 0, 0.24);
  }

  .billing-total-value {
    font-size: 18px;
    color: var(--ios-orange, #c96a00);
    font-variant-numeric: tabular-nums;
  }

  .detail-empty-state {
    padding: 14px 16px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px dashed var(--ios-hairline-strong, rgba(60, 60, 67, 0.16));
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }

  .detail-empty-text {
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
  }

  .detail-empty-hint {
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 12px;
  }

  .detail-section--error {
    margin-bottom: 0;
  }

  /* ===== Response Time ===== */
  .response-time {
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-size: 13px;
    font-weight: 500;

    &--fast {
      color: var(--ios-green, #248a3d);
    }

    &--normal {
      color: var(--ios-orange, #c96a00);
    }

    &--slow {
      color: var(--ios-red, #d70015);
    }

    &-unit {
      font-size: 11px;
      font-weight: 400;
      opacity: 0.72;
    }
  }

  /* ===== Stream Tag ===== */
  .stream-tag {
    font-size: 11px;
    border-radius: 999px;
    padding: 0 8px;
    margin-right: 0;
  }

  /* ===== Time Text ===== */
  .time-text {
    font-size: 12.5px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-variant-numeric: tabular-nums;
  }

  .text-muted {
    color: var(--ios-label-quaternary, #8e8e93);
  }

  .text-warning {
    color: var(--ios-orange, #c96a00);
    font-weight: 500;
  }

  .error-message-section {
    padding: 14px;
    background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
    border: 0.5px solid rgba(255, 59, 48, 0.25);
    border-radius: 12px;
  }

  .error-message-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
    font-size: 14px;
  }

  .error-message-icon {
    color: var(--ios-red, #d70015);
  }

  .error-message-title {
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .error-message-content {
    background: rgba(255, 255, 255, 0.92);
    border: 0.5px solid rgba(255, 59, 48, 0.22);
    border-radius: 10px;
    padding: 12px;
    max-height: 280px;
    overflow-y: auto;

    pre {
      margin: 0;
      font-family: var(--ios-font-mono);
      font-size: 12px;
      line-height: 1.6;
      color: var(--ios-red, #d70015);
      white-space: pre-wrap;
      word-wrap: break-word;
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
    font-size: 14px;
    font-weight: 500;
    color: var(--ios-green, #248a3d);
  }

  @media (max-width: 992px) {
    .summary-card {
      .summary-header {
        flex-direction: column;
      }
    }

    .detail-kpi-grid {
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }

    .billing-price-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 768px) {
    .page-header,
    .filter-card,
    .summary-card,
    .table-card {
      padding: 14px;
      border-radius: 16px;
    }

    .page-header {
      .header-left {
        flex-direction: column;
        align-items: flex-start;
        gap: 3px;
        flex: 1 1 160px;
      }

      .page-title {
        font-size: 19px;
      }

      .page-desc {
        font-size: 12.5px;
      }
    }

    .filter-card {
      .filter-actions {
        justify-content: flex-start;

        /deep/ .ant-btn {
          flex: 1;
        }
      }
    }

    .summary-card {
      .summary-stat-card {
        padding: 12px;
      }

      .summary-stat-value {
        font-size: 19px;
      }

      .summary-metric-item {
        flex-wrap: wrap;
        gap: 4px 8px;
        padding: 9px 0;
      }
    }

    .table-card {
      .table-header {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
      }

      .table-toolbar {
        width: 100%;
        justify-content: space-between;
      }
    }

    .compact-expand-panel {
      padding: 10px 12px;
    }

    .detail-modal-shell {
      padding: 14px;
    }

    .detail-hero,
    .detail-section {
      padding: 14px;
      border-radius: 14px;
    }

    .detail-hero {
      flex-direction: column;
      gap: 12px;
    }

    .detail-hero-main {
      flex: none;
      width: 100%;
    }

    .detail-hero-metrics {
      flex: none;
      width: 100%;
      grid-template-columns: 1fr;
      gap: 8px;
    }

    .detail-grid--meta,
    .billing-price-grid {
      grid-template-columns: 1fr;
    }

    .detail-kpi-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px;
    }

    .detail-kpi-value {
      font-size: 18px;
    }

    .billing-formula-row {
      flex-wrap: wrap;
      gap: 6px 8px;
      padding: 10px 12px;
    }

    .billing-formula-cost {
      margin-left: auto;
    }
  }

  @media (max-width: 420px) {
    .summary-card .summary-stat-value {
      font-size: 17px;
    }

    .detail-kpi-grid {
      grid-template-columns: 1fr;
    }
  }
}
</style>
