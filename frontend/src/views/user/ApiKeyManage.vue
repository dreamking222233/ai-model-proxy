<template>
  <div class="api-key-manage">
    <div class="page-container">
      <!-- Header Section -->
      <section class="page-header-section">
        <div class="header-glass">
          <div class="header-left">
            <div class="header-badge">API SECURITY</div>
            <h1 class="page-title">密钥<span>管理</span></h1>
            <p class="page-desc">管理您的访问密钥，监控实时用量，并确保调用安全。</p>
          </div>
          <div class="header-right">
            <a-button @click="fetchApiKeys" :loading="loading" class="refresh-btn"><a-icon type="reload" /> 刷新用量</a-button>
            <a-button id="tour-create-api-key" type="primary" class="create-btn" @click="showCreateModal">
              <a-icon type="plus" /> 创建 API 密钥
            </a-button>
          </div>
        </div>
      </section>

      <a-alert type="info" show-icon class="daily-limit-note" message="每日限额按北京时间 00:00–24:00 计算" description="每个 Key 综合累计余额、套餐及赠送额度的美元消费值，达到上限后停止新请求。在途请求仍会结算，可能使最终用量超出上限。独立图片/视频积分不折算美元；刷新可查看最新用量。" />

      <!-- Stats Grid -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon-box blue"><a-icon type="key" /></div>
          <div class="stat-info">
            <div class="stat-label">总密钥数</div>
            <div class="stat-value">{{ apiKeys.length }} <span class="unit">个</span></div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-box green"><a-icon type="safety-certificate" /></div>
          <div class="stat-info">
            <div class="stat-label">已启用密钥</div>
            <div class="stat-value text-green">{{ activeKeysCount }} <span class="unit">个</span></div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-box purple"><a-icon type="fire" /></div>
          <div class="stat-info">
            <div class="stat-label">累计消耗 Token</div>
            <div class="stat-value">{{ formatNumberShort(totalTokens) }} <span class="unit">tok</span></div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-box orange"><a-icon type="transaction" /></div>
          <div class="stat-info">
            <div class="stat-label">累计消耗金额</div>
            <div class="stat-value text-orange">${{ totalCost.toFixed(3) }}</div>
          </div>
        </div>
      </div>

      <!-- Table / Mobile Cards Section -->
      <div class="table-container">
        <div v-if="!isMobile" class="glass-card table-glass">
          <a-table
            :columns="tableColumns"
            :dataSource="apiKeys"
            :loading="loading"
            :pagination="false"
            rowKey="id"
            size="middle"
            :scroll="{ x: 1620 }"
            class="premium-table"
          >
            <!-- Name Column -->
            <template slot="name" slot-scope="text">
              <span class="key-name">{{ text }}</span>
            </template>

            <template slot="group" slot-scope="text, record">
              <div class="key-group-cell">
                <a-tag v-if="record.group_mode === 'special'" :color="record.group_status === 'active' ? 'cyan' : 'red'">
                  {{ record.group_name || `分组 #${record.group_id || '-'}` }}{{ record.group_status !== 'active' ? '（已停用）' : '' }}
                </a-tag>
                <a-tag v-else color="blue">通用 / 各系列默认</a-tag>
                <span v-if="record.group_mode === 'special' && record.group_model_series" class="key-group-series">
                  {{ getSeriesLabel(record.group_model_series) }}
                </span>
              </div>
            </template>

            <!-- Key Prefix Column -->
            <template slot="key_prefix" slot-scope="text, record">
              <div class="key-secure-cell">
                <div class="key-box" :class="{ 'is-revealed': !!record._revealedKey }">
                  <code class="key-text">{{ record._revealedKey || (text + '····················') }}</code>
                </div>
                <div class="key-actions">
                  <a-tooltip :title="record._revealedKey ? '复制密钥' : '点击查看'">
                    <a-button
                      type="link"
                      size="small"
                      class="reveal-btn"
                      @click="record._revealedKey ? handleCopy(record._revealedKey, 'copy-' + record.id) : handleReveal(record)"
                      :loading="record._revealing"
                    >
                      <a-icon :type="copyStates['copy-' + record.id] ? 'check' : (record._revealedKey ? 'copy' : 'eye')" :class="{ 'success-icon': copyStates['copy-' + record.id] }" />
                    </a-button>
                  </a-tooltip>
                  <a-tooltip title="导入到 CC Switch">
                    <a-button
                      type="link"
                      size="small"
                      class="ccswitch-btn"
                      @click="handleImportToCcSwitch(record)"
                      :loading="record._revealing"
                    >
                      <img :src="ccswitchLogoUrl" alt="CC Switch" class="ccswitch-logo-icon" />
                    </a-button>
                  </a-tooltip>
                  <a-tooltip v-if="record._revealedKey" title="隐藏密钥">
                    <a-button
                      type="link"
                      size="small"
                      class="hide-btn"
                      @click="handleHide(record)"
                    >
                      <a-icon type="eye-invisible" />
                    </a-button>
                  </a-tooltip>
                </div>
              </div>
            </template>

            <!-- Usage Stats Column -->
            <template slot="usage_stats" slot-scope="text, record">
              <div class="usage-overview">
                <div class="usage-item" title="请求数">
                  <a-icon type="interaction" class="u-icon blue" />
                  <span class="u-val">{{ formatNumber(record.total_requests || 0) }}</span>
                </div>
                <div class="usage-item" title="Tokens 消耗">
                  <a-icon type="fire" class="u-icon purple" />
                  <span class="u-val">{{ formatNumberShort(record.total_tokens || 0) }}</span>
                </div>
                <div class="usage-item" title="消费金额">
                  <a-icon type="dollar" class="u-icon orange" />
                  <span class="u-val text-orange">${{ (record.total_cost || 0).toFixed(4) }}</span>
                </div>
              </div>
            </template>

            <template slot="daily_usage" slot-scope="text, record">
              <div class="daily-usage-cell">
                <span>今日 ${{ formatDailyUsd(record.daily_used_usd) }} / {{ record.daily_limit_usd == null ? '不限额' : '$' + formatDailyUsd(record.daily_limit_usd) }}</span>
                <small>{{ record.daily_usage_date }} · 北京时间</small>
                <a-tag v-if="record.daily_limit_exceeded" color="red">已达每日上限</a-tag>
                <div>
                  <a-button type="link" size="small" @click="showDailyLimitModal(record)">设置限额</a-button>
                  <a-popconfirm title="确定清零此 Key 的今日用量？每日上限保留，历史账单和余额不受影响。" ok-text="重置" cancel-text="取消" :disabled="!!dailyResettingKeys[record.id]" @confirm="handleResetDailyUsage(record)">
                    <a-button type="link" size="small" :loading="!!dailyResettingKeys[record.id]">重置今日用量</a-button>
                  </a-popconfirm>
                </div>
              </div>
            </template>

            <!-- Status Column -->
            <template slot="status" slot-scope="text">
              <span class="status-indicator" :class="text">
                <span class="dot"></span>
                {{ statusText(text) }}
              </span>
            </template>

            <!-- Last Used Column -->
            <template slot="last_used_at" slot-scope="text">
              <span class="time-text">{{ text ? formatTime(text) : '从未' }}</span>
            </template>

            <!-- Action Column -->
            <template slot="action" slot-scope="text, record">
              <div class="row-actions">
                <a-popconfirm
                  title="确定重置请求数、Token 和美元消耗？历史账单和余额不受影响。"
                  :disabled="!!resettingKeys[record.id]"
                  ok-text="确定"
                  cancel-text="取消"
                  @confirm="handleResetUsage(record)"
                >
                  <a-tooltip title="重置用量统计">
                    <a-button type="link" class="action-btn reset-btn" :loading="!!resettingKeys[record.id]" aria-label="重置用量统计">
                      <a-icon type="reload" />
                    </a-button>
                  </a-tooltip>
                </a-popconfirm>
                <a-tooltip :title="record.status === 'active' ? '禁用密钥' : '启用密钥'">
                  <a-button
                    type="link"
                    class="action-btn"
                    :class="{ 'disable-btn': record.status === 'active', 'enable-btn': record.status !== 'active' }"
                    @click="handleToggleStatus(record)"
                  >
                    <a-icon :type="record.status === 'active' ? 'pause-circle' : 'play-circle'" />
                  </a-button>
                </a-tooltip>
                <a-tooltip title="删除密钥">
                  <a-button
                    type="link"
                    class="action-btn delete-btn"
                    @click="handleDelete(record)"
                  >
                    <a-icon type="delete" />
                  </a-button>
                </a-tooltip>
                <a-tooltip title="修改分组">
                  <a-button type="link" class="action-btn" @click="openBindingModal(record)">
                    <a-icon type="branches" />
                  </a-button>
                </a-tooltip>
              </div>
            </template>
          </a-table>
        </div>

        <!-- Mobile Card List (<= 768px) -->
        <a-spin v-else :spinning="loading" class="mobile-spin">
          <div v-if="apiKeys.length" class="mobile-key-list">
            <div v-for="record in apiKeys" :key="record.id" class="mobile-key-card">
              <div class="m-card-head">
                <div class="m-card-title-wrap">
                  <div class="m-card-name">{{ record.name }}</div>
                  <div class="m-card-tags">
                    <a-tag v-if="record.group_mode === 'special'" :color="record.group_status === 'active' ? 'cyan' : 'red'">
                      {{ record.group_name || `分组 #${record.group_id || '-'}` }}{{ record.group_status !== 'active' ? '（已停用）' : '' }}
                    </a-tag>
                    <a-tag v-else color="blue">通用 / 各系列默认</a-tag>
                    <span v-if="record.group_mode === 'special' && record.group_model_series" class="key-group-series">
                      {{ getSeriesLabel(record.group_model_series) }}
                    </span>
                  </div>
                </div>
                <span class="status-indicator" :class="record.status">
                  <span class="dot"></span>
                  {{ statusText(record.status) }}
                </span>
              </div>

              <div class="m-key-row">
                <div class="key-box" :class="{ 'is-revealed': !!record._revealedKey }">
                  <code class="key-text">{{ record._revealedKey || (record.key_prefix + '················') }}</code>
                </div>
                <div class="m-key-btns">
                  <a-button
                    size="small"
                    class="m-icon-btn"
                    @click="record._revealedKey ? handleCopy(record._revealedKey, 'copy-' + record.id) : handleReveal(record)"
                    :loading="record._revealing"
                  >
                    <a-icon :type="copyStates['copy-' + record.id] ? 'check' : (record._revealedKey ? 'copy' : 'eye')" :class="{ 'success-icon': copyStates['copy-' + record.id] }" />
                    <span>{{ copyStates['copy-' + record.id] ? '已复制' : (record._revealedKey ? '复制' : '查看') }}</span>
                  </a-button>
                  <a-button
                    v-if="record._revealedKey"
                    size="small"
                    class="m-icon-btn"
                    @click="handleHide(record)"
                  >
                    <a-icon type="eye-invisible" />
                    <span>隐藏</span>
                  </a-button>
                  <a-button
                    size="small"
                    class="m-icon-btn"
                    @click="handleImportToCcSwitch(record)"
                    :loading="record._revealing"
                  >
                    <img :src="ccswitchLogoUrl" alt="CC Switch" class="ccswitch-logo-icon" />
                    <span>CC Switch</span>
                  </a-button>
                </div>
              </div>

              <div class="m-usage-grid">
                <div class="m-usage-item">
                  <span class="m-usage-label">请求数</span>
                  <span class="m-usage-val">{{ formatNumber(record.total_requests || 0) }}</span>
                </div>
                <div class="m-usage-item">
                  <span class="m-usage-label">Token</span>
                  <span class="m-usage-val">{{ formatNumberShort(record.total_tokens || 0) }}</span>
                </div>
                <div class="m-usage-item">
                  <span class="m-usage-label">累计消费</span>
                  <span class="m-usage-val text-orange">${{ (record.total_cost || 0).toFixed(4) }}</span>
                </div>
              </div>

              <div class="m-daily-box">
                <div class="m-daily-top">
                  <span class="m-daily-val">
                    今日 ${{ formatDailyUsd(record.daily_used_usd) }} / {{ record.daily_limit_usd == null ? '不限额' : '$' + formatDailyUsd(record.daily_limit_usd) }}
                  </span>
                  <a-tag v-if="record.daily_limit_exceeded" color="red" class="m-daily-tag">已达上限</a-tag>
                </div>
                <div v-if="record.daily_limit_usd != null && Number(record.daily_limit_usd) > 0" class="m-daily-progress">
                  <div
                    class="m-daily-progress-bar"
                    :class="{ 'is-exceeded': record.daily_limit_exceeded }"
                    :style="{ width: getDailyProgressWidth(record) }"
                  ></div>
                </div>
                <div class="m-daily-meta">
                  <small>{{ record.daily_usage_date }} · 北京时间</small>
                  <div class="m-daily-links">
                    <a-button type="link" size="small" @click="showDailyLimitModal(record)">设置限额</a-button>
                    <a-popconfirm title="确定清零此 Key 的今日用量？每日上限保留，历史账单和余额不受影响。" ok-text="重置" cancel-text="取消" :disabled="!!dailyResettingKeys[record.id]" @confirm="handleResetDailyUsage(record)">
                      <a-button type="link" size="small" :loading="!!dailyResettingKeys[record.id]">重置今日</a-button>
                    </a-popconfirm>
                  </div>
                </div>
              </div>

              <div class="m-card-foot">
                <span class="time-text">活跃：{{ record.last_used_at ? formatTime(record.last_used_at) : '从未' }}</span>
                <div class="m-card-actions">
                  <a-popconfirm
                    title="确定重置请求数、Token 和美元消耗？历史账单和余额不受影响。"
                    :disabled="!!resettingKeys[record.id]"
                    ok-text="确定"
                    cancel-text="取消"
                    @confirm="handleResetUsage(record)"
                  >
                    <a-button size="small" class="m-act-btn" :loading="!!resettingKeys[record.id]">重置</a-button>
                  </a-popconfirm>
                  <a-button size="small" class="m-act-btn" @click="openBindingModal(record)">分组</a-button>
                  <a-button
                    size="small"
                    class="m-act-btn"
                    :class="{ 'is-warn': record.status === 'active', 'is-ok': record.status !== 'active' }"
                    @click="handleToggleStatus(record)"
                  >
                    {{ record.status === 'active' ? '禁用' : '启用' }}
                  </a-button>
                  <a-button size="small" class="m-act-btn is-danger" @click="handleDelete(record)">删除</a-button>
                </div>
              </div>
            </div>
          </div>
          <div v-else-if="!loading" class="mobile-empty-wrap">
            <a-empty description="暂无 API 密钥，点击上方按钮创建" />
          </div>
        </a-spin>
      </div>
    </div>

    <!-- Create Modal -->
    <a-modal
      v-model="createModalVisible"
      :confirmLoading="createLoading"
      @ok="handleCreate"
      class="glass-modal create-modal"
      centered
      :footer="null"
      :width="460"
      :getContainer="false"
    >
      <div class="modal-form-content">
        <div class="modal-illustration">
          <a-icon type="key" class="main-icon" />
        </div>
        <h3 class="modal-title-text">创建新的访问令牌</h3>
        <p class="modal-subtitle">为您的密钥命名，以便在控制台中轻松识别用量来源。</p>
        
        <a-form layout="vertical" class="modern-form">
          <a-form-item label="密钥名称">
            <a-input
              ref="nameInput"
              v-model="createForm.name"
              placeholder="输入名称，例如：生产环境"
              :maxLength="64"
              class="premium-input"
              @pressEnter="handleCreate"
            />
          </a-form-item>
          <a-form-item label="每日最大额度（美元）" extra="留空为不限额，支持最多六位小数。">
            <a-input-number v-model="createForm.daily_limit_usd" :min="0.000001" :max="1000000000" :precision="6" placeholder="不限额" style="width: 100%" />
          </a-form-item>
          <a-form-item label="路由模式">
            <a-radio-group v-model="createForm.group_mode" class="group-mode-options">
              <a-radio value="unified">通用：各模型系列使用默认分组</a-radio>
              <a-radio value="special">专用：绑定一个系列和分组</a-radio>
            </a-radio-group>
          </a-form-item>
          <template v-if="createForm.group_mode === 'special'">
            <a-form-item label="模型系列">
              <a-select v-model="createForm.group_model_series" placeholder="选择模型系列" @change="handleCreateSeriesChange">
                <a-select-option v-for="item in groupSeriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
              </a-select>
            </a-form-item>
            <a-form-item label="模型分组">
              <a-select v-model="createForm.group_id" placeholder="选择模型分组" :loading="groupOptionsLoading">
                <a-select-option v-for="item in groupsForSeries(createForm.group_model_series)" :key="item.id" :value="item.id">
                  {{ item.name }} ({{ item.code }}) · x{{ formatMultiplier(item.multiplier) }}
                </a-select-option>
              </a-select>
            </a-form-item>
          </template>
          <div class="modal-btns">
            <a-button @click="createModalVisible = false" class="cancel-btn">取消</a-button>
            <a-button type="primary" :loading="createLoading" @click="handleCreate" class="submit-btn">
              确认并生成
            </a-button>
          </div>
        </a-form>
      </div>
    </a-modal>

    <!-- Success Modal -->
    <a-modal
      v-model="showKeyModalVisible"
      :footer="null"
      :maskClosable="false"
      class="glass-modal success-modal"
      centered
      :width="520"
      :getContainer="false"
      @cancel="showKeyModalVisible = false"
    >
      <div class="modal-success-content">
        <div class="success-header">
          <div class="success-icon-wrapper">
            <a-icon type="check-circle" theme="filled" />
          </div>
          <h2 class="success-title">API 密钥已生成</h2>
        </div>

        <div class="success-body">
          <div class="security-warning-banner">
            <a-icon type="warning" theme="filled" class="warning-icon" />
            <div class="warning-text">
              请立即复制并保存在安全的地方。出于安全原因，<strong>此密钥将不再显示</strong>。
            </div>
          </div>

          <div class="key-reveal-container">
            <div class="key-display-label">您的 API 密钥</div>
            <div class="key-reveal-box" @click="handleCopy(createdKey, 'created')">
              <div class="key-value-display">
                <code>{{ createdKey }}</code>
              </div>
              <div class="copy-hint-row">
                <div class="copy-hint" :class="{ 'copied': copyStates['created'] }">
                  <a-icon :type="copyStates['created'] ? 'check' : 'copy'" />
                  <span>{{ copyStates['created'] ? '已复制' : '点击复制' }}</span>
                </div>
              </div>
            </div>
          </div>

          <div class="modal-footer-actions">
            <a-button block type="primary" @click="handleImportCreatedKeyToCcSwitch" class="import-btn">
              导入到 CC Switch
            </a-button>
            <a-button block @click="showKeyModalVisible = false" class="finish-btn">
              我已妥善保存，关闭
            </a-button>
          </div>
        </div>
      </div>
    </a-modal>

    <a-modal
      v-model="bindingModalVisible"
      title="修改 API Key 分组"
      :confirm-loading="bindingLoading"
      @ok="handleBindingUpdate"
      @cancel="bindingModalVisible = false"
      :width="480"
      :getContainer="false"
    >
      <a-form layout="vertical">
        <a-form-item label="路由模式">
          <a-radio-group v-model="bindingForm.group_mode">
            <a-radio value="unified">通用 / 各系列默认</a-radio>
            <a-radio value="special">专用分组</a-radio>
          </a-radio-group>
        </a-form-item>
        <template v-if="bindingForm.group_mode === 'special'">
          <a-form-item label="模型系列">
            <a-select v-model="bindingForm.group_model_series" @change="handleBindingSeriesChange">
              <a-select-option v-for="item in groupSeriesOptions" :key="item.value" :value="item.value">{{ item.label }}</a-select-option>
            </a-select>
          </a-form-item>
          <a-form-item label="模型分组">
            <a-select v-model="bindingForm.group_id" :loading="groupOptionsLoading" placeholder="选择模型分组">
              <a-select-option v-for="item in groupsForSeries(bindingForm.group_model_series)" :key="item.id" :value="item.id">
                {{ item.name }} ({{ item.code }}) · x{{ formatMultiplier(item.multiplier) }}
              </a-select-option>
            </a-select>
          </a-form-item>
        </template>
      </a-form>
    </a-modal>

    <a-modal
      v-model="importModalVisible"
      :footer="null"
      class="glass-modal import-modal"
      centered
      :width="520"
      :getContainer="false"
    >
      <div class="import-modal-content">
        <div class="import-modal-brand">
          <img :src="ccswitchLogoUrl" alt="CC Switch" class="import-brand-logo" />
          <h3 class="modal-title-text import-brand-title">选择 CC Switch 导入目标</h3>
        </div>
        <p class="modal-subtitle">同一个 API Key 可按不同 CLI 目标生成不同的供应商配置。</p>

        <a-radio-group v-model="importTargetApp" class="target-radio-group">
          <label class="target-card" :class="{ active: importTargetApp === 'codex' }">
            <a-radio value="codex" />
            <div class="target-card-body">
              <div class="target-title">Codex</div>
              <div class="target-desc">使用 OpenAI 兼容接入，endpoint 为 {{ relayOpenaiBase || '-' }}</div>
            </div>
          </label>
          <label class="target-card" :class="{ active: importTargetApp === 'claude' }">
            <a-radio value="claude" />
            <div class="target-card-body">
              <div class="target-title">Claude Code</div>
              <div class="target-desc">使用 Anthropic 兼容接入，endpoint 为 {{ relayBase || '-' }}</div>
            </div>
          </label>
          <label class="target-card" :class="{ active: importTargetApp === 'openclaw' }">
            <a-radio value="openclaw" />
            <div class="target-card-body">
              <div class="target-title">OpenClaw</div>
              <div class="target-desc">CC Switch 当前按 OpenAI 兼容模式导入，endpoint 为 {{ relayOpenaiBase || '-' }}</div>
            </div>
          </label>
          <label class="target-card" :class="{ active: importTargetApp === 'hermes' }">
            <a-radio value="hermes" />
            <div class="target-card-body">
              <div class="target-title">Hermes</div>
              <div class="target-desc">CC Switch 当前按 chat_completions 模式导入，endpoint 为 {{ relayOpenaiBase || '-' }}</div>
            </div>
          </label>
        </a-radio-group>

        <div class="import-preview" v-if="pendingImport.name">
          <div class="preview-row">
            <span class="preview-label">应用类型</span>
            <code>{{ currentImportAppLabel }}</code>
          </div>
          <div class="preview-row">
            <span class="preview-label">供应商名称</span>
            <code>{{ ccswitchProviderName }}</code>
          </div>
          <div class="preview-row">
            <span class="preview-label">官网地址</span>
            <code>{{ ccswitchHomepage || '-' }}</code>
          </div>
          <div class="preview-row">
            <span class="preview-label">API 端点</span>
            <code>{{ currentImportEndpoint || '-' }}</code>
          </div>
          <div class="preview-row" v-if="currentImportModel">
            <span class="preview-label">模型名称</span>
            <code>{{ currentImportModel }}</code>
          </div>
        </div>

        <div v-if="currentImportHint" class="import-hint-banner">
          {{ currentImportHint }}
        </div>

        <div class="modal-btns import-modal-btns">
          <a-button @click="importModalVisible = false" class="cancel-btn">取消</a-button>
          <a-button type="primary" @click="confirmImportToCcSwitch" class="submit-btn">
            导入到 CC Switch
          </a-button>
        </div>
      </div>
    </a-modal>
    <a-modal title="设置每日最大额度" :visible="dailyModalVisible" :confirm-loading="dailyLimitLoading" @ok="handleSaveDailyLimit" @cancel="dailyModalVisible = false">
      <p>{{ dailyKey && dailyKey.name }} · 修改上限保留今日已使用额度。</p>
      <a-form-item label="每日最大额度（美元）" extra="留空为不限额，按北京时间每天零点重新累计。">
        <a-input-number v-model="dailyLimitValue" :min="0.000001" :max="1000000000" :precision="6" placeholder="不限额" style="width: 100%" />
      </a-form-item>
    </a-modal>
  </div>
</template>

<script>
import { listApiKeys, createApiKey, updateApiKeyGroupBinding, getApiKeyGroupOptions, deleteApiKey, disableApiKey, enableApiKey, revealApiKey, resetApiKeyUsage, updateApiKeyDailyLimit, resetApiKeyDailyUsage, getSiteConfig } from '@/api/user'
import { MODEL_SERIES_OPTIONS, getModelSeriesLabel } from '@/constants/modelSeries'
import { formatUtcDate } from '@/utils'

export default {
  name: 'ApiKeyManage',
  data() {
    return {
      loading: false,
      apiKeys: [],
      resettingKeys: {},
      dailyResettingKeys: {},
      dailyModalVisible: false,
      dailyLimitLoading: false,
      dailyKey: null,
      dailyLimitValue: null,
      createModalVisible: false,
      createLoading: false,
      createForm: {
        name: '',
        daily_limit_usd: null,
        group_mode: 'unified',
        group_model_series: undefined,
        group_id: undefined
      },
      bindingModalVisible: false,
      bindingLoading: false,
      bindingKey: null,
      bindingForm: {
        group_mode: 'unified',
        group_model_series: undefined,
        group_id: undefined
      },
      groupOptionsLoading: false,
      groupSeriesOptions: MODEL_SERIES_OPTIONS,
      groupsBySeries: {},
      showKeyModalVisible: false,
      createdKey: '',
      createdKeyName: '',
      importModalVisible: false,
      importTargetApp: 'codex',
      pendingImport: {
        key: '',
        name: '',
        status: ''
      },
      apiBase: '',
      siteName: '',
      siteHomepage: '',
      copyStates: {},
      windowWidth: typeof window !== 'undefined' ? window.innerWidth : 1440,
      isMobile: typeof window !== 'undefined' ? window.innerWidth <= 768 : false,
      columns: [
        { title: '密钥名称', dataIndex: 'name', key: 'name', width: 170, fixed: 'left', scopedSlots: { customRender: 'name' } },
        { title: '路由分组', key: 'group', width: 180, scopedSlots: { customRender: 'group' } },
        { title: '密钥令牌 (Revealed/Prefix)', dataIndex: 'key_prefix', key: 'key_prefix', width: 310, scopedSlots: { customRender: 'key_prefix' } },
        { title: '用量统计', key: 'usage_stats', width: 250, scopedSlots: { customRender: 'usage_stats' } },
        { title: '每日限额 / 用量', key: 'daily_usage', width: 250, scopedSlots: { customRender: 'daily_usage' } },
        { title: '状态', dataIndex: 'status', key: 'status', width: 110, align: 'center', scopedSlots: { customRender: 'status' } },
        { title: '最近活跃', dataIndex: 'last_used_at', key: 'last_used_at', width: 160, scopedSlots: { customRender: 'last_used_at' } },
        { title: '安全操作', key: 'action', width: 170, fixed: 'right', align: 'center', scopedSlots: { customRender: 'action' } }
      ]
    }
  },
  computed: {
    tableColumns() {
      // 窄桌面屏取消两侧 fixed，避免固定列互相压盖中间列
      if (this.windowWidth <= 1360) {
        return this.columns.map(col => {
          const next = { ...col }
          delete next.fixed
          return next
        })
      }
      return this.columns
    },
    ccswitchLogoUrl() {
      return 'https://www.ccswitch.io/assets/cc-switch-logo-BPrI77SG.png'
    },
    relayBase() {
      return (this.apiBase || '').trim().replace(/\/+$/, '').replace(/\/v1$/i, '')
    },
    relayOpenaiBase() {
      return this.relayBase ? `${this.relayBase}/v1` : ''
    },
    currentImportEndpoint() {
      return this.importTargetApp === 'claude' ? this.relayBase : this.relayOpenaiBase
    },
    currentImportModel() {
      const models = {
        codex: 'gpt-5.5'
      }
      return models[this.importTargetApp] || ''
    },
    currentImportAppLabel() {
      const labels = {
        codex: 'Codex',
        claude: 'Claude Code',
        openclaw: 'OpenClaw',
        hermes: 'Hermes'
      }
      return labels[this.importTargetApp] || 'Codex'
    },
    currentImportHint() {
      if (this.importTargetApp === 'openclaw') {
        return '说明：CC Switch 的 OpenClaw Deep Link 导入当前会写成 openai-completions，因此这里使用带 /v1 的 OpenAI 兼容地址。'
      }
      if (this.importTargetApp === 'hermes') {
        return '说明：CC Switch 的 Hermes Deep Link 导入当前会写成 chat_completions，因此这里使用带 /v1 的 OpenAI 兼容地址。'
      }
      return ''
    },
    ccswitchProviderName() {
      return this.siteName || '当前站点'
    },
    ccswitchHomepage() {
      return this.siteHomepage || (window.location && window.location.origin) || ''
    },
    activeKeysCount() {
      return this.apiKeys.filter(k => k.status === 'active').length
    },
    totalTokens() {
      return this.apiKeys.reduce((sum, k) => sum + (k.total_tokens || 0), 0)
    },
    totalCost() {
      return this.apiKeys.reduce((sum, k) => sum + (k.total_cost || 0), 0)
    }
  },
  watch: {
    showKeyModalVisible(val, oldVal) {
      if (oldVal && !val) {
        this.$root.$emit('user-onboarding:api-key-created')
      }
    }
  },
  created() {
    this.fetchGroupOptions()
    this.fetchSiteConfig()
    this.fetchApiKeys()
  },
  mounted() {
    this.updateViewport()
    window.addEventListener('resize', this.updateViewport)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.updateViewport)
  },
  methods: {
    updateViewport() {
      const width = window.innerWidth || 1440
      this.windowWidth = width
      this.isMobile = width <= 768
    },
    getDailyProgressWidth(record) {
      const limit = Number(record && record.daily_limit_usd)
      const used = Number(record && record.daily_used_usd || 0)
      if (!limit || limit <= 0) return '0%'
      return `${Math.min(100, Math.max(0, (used / limit) * 100)).toFixed(1)}%`
    },
    async fetchSiteConfig() {
      try {
        const res = await getSiteConfig()
        const config = res.data || {}
        this.siteName = (config.site_name || '').trim()
        this.siteHomepage = this.resolveSiteHomepage(config)
        const configuredApiBase = config.quickstart_api_base_url || config.api_base_url
        if (configuredApiBase) {
          this.apiBase = configuredApiBase
          return
        }
      } catch (e) {
        console.error('Failed to fetch site config:', e)
      }
      this.apiBase = window.location.origin
      this.siteHomepage = window.location.origin
    },
    resolveSiteHomepage(config) {
      const frontendDomain = String(config.frontend_domain || '').trim().replace(/\/+$/, '')
      if (!frontendDomain) {
        return window.location.origin
      }
      if (/^https?:\/\//i.test(frontendDomain)) {
        return frontendDomain
      }
      const currentHost = (window.location && window.location.host) || ''
      if (currentHost && frontendDomain === currentHost) {
        return window.location.origin
      }
      const protocol = (window.location && window.location.protocol) || 'https:'
      return `${protocol}//${frontendDomain}`
    },
    async fetchApiKeys() {
      this.loading = true
      try {
        const res = await listApiKeys()
        const data = res.data
        const list = Array.isArray(data) ? data : (data.list || [])
        this.apiKeys = list.map(k => ({ ...k, _revealedKey: '', _revealing: false }))
      } catch (e) {
        console.error('Failed to fetch API keys:', e)
      } finally {
        this.loading = false
      }
    },
    showCreateModal() {
      this.createForm.name = ''
      this.createForm.daily_limit_usd = null
      this.createForm.group_mode = 'unified'
      this.createForm.group_model_series = undefined
      this.createForm.group_id = undefined
      this.createModalVisible = true
      this.$nextTick(() => {
        if (this.$refs.nameInput) {
          this.$refs.nameInput.focus()
        }
      })
    },
    async handleCreate() {
      if (!this.createForm.name || !this.createForm.name.trim()) {
        this.$message.error('请输入 API 密钥名称')
        return
      }
      this.createLoading = true
      try {
        if (this.createForm.group_mode === 'special' && (!this.createForm.group_model_series || !this.createForm.group_id)) {
          this.$message.error('请选择专用 Key 的模型系列和分组')
          return
        }
        const res = await createApiKey({
          name: this.createForm.name.trim(),
          daily_limit_usd: this.createForm.daily_limit_usd == null ? null : this.createForm.daily_limit_usd,
          group_mode: this.createForm.group_mode,
          group_model_series: this.createForm.group_mode === 'special' ? this.createForm.group_model_series : null,
          group_id: this.createForm.group_mode === 'special' ? this.createForm.group_id : null
        })
        this.createdKey = res.data.key || res.data.api_key || ''
        this.createdKeyName = res.data.name || this.createForm.name.trim()
        this.createModalVisible = false
        this.showKeyModalVisible = true
        this.fetchApiKeys()
      } catch (e) {
        // error handled by interceptor
      } finally {
        this.createLoading = false
      }
    },
    async fetchGroupOptions() {
      this.groupOptionsLoading = true
      try {
        const res = await getApiKeyGroupOptions()
        const data = res.data || {}
        const series = data.model_series || data.series || data.series_options
        if (Array.isArray(series) && series.length) this.groupSeriesOptions = series
        this.groupsBySeries = data.groups_by_series || data.groups || {}
        if (Array.isArray(this.groupsBySeries)) {
          this.groupsBySeries = this.groupsBySeries.reduce((acc, item) => {
            const key = item.model_series || item.series || 'other'
            if (!acc[key]) acc[key] = []
            acc[key].push(item)
            return acc
          }, {})
        }
      } catch (e) {
        console.error('Failed to fetch API key group options:', e)
      } finally {
        this.groupOptionsLoading = false
      }
    },
    groupsForSeries(series) {
      if (!series) return []
      return Array.isArray(this.groupsBySeries) ? this.groupsBySeries : (this.groupsBySeries[series] || [])
    },
    handleCreateSeriesChange() {
      this.createForm.group_id = undefined
    },
    openBindingModal(record) {
      this.bindingKey = record
      this.bindingForm = {
        group_mode: record.group_mode || 'unified',
        group_model_series: record.group_model_series || undefined,
        group_id: record.group_id || undefined
      }
      this.bindingModalVisible = true
      if (!Object.keys(this.groupsBySeries).length) this.fetchGroupOptions()
    },
    handleBindingSeriesChange() {
      this.bindingForm.group_id = undefined
    },
    async handleBindingUpdate() {
      if (!this.bindingKey) return
      if (this.bindingForm.group_mode === 'special' && (!this.bindingForm.group_model_series || !this.bindingForm.group_id)) {
        this.$message.error('请选择专用 Key 的模型系列和分组')
        return
      }
      this.bindingLoading = true
      try {
        await updateApiKeyGroupBinding(this.bindingKey.id, {
          group_mode: this.bindingForm.group_mode,
          group_model_series: this.bindingForm.group_mode === 'special' ? this.bindingForm.group_model_series : null,
          group_id: this.bindingForm.group_mode === 'special' ? this.bindingForm.group_id : null
        })
        this.$message.success('API Key 分组已更新')
        this.bindingModalVisible = false
        this.fetchApiKeys()
      } finally {
        this.bindingLoading = false
      }
    },
    formatDailyUsd(value) {
      return Number(value || 0).toFixed(6).replace(/0+$/, '').replace(/\.$/, '')
    },
    mergeKeyMetadata(id, data) {
      const index = this.apiKeys.findIndex(key => key.id === id)
      if (index !== -1) this.$set(this.apiKeys, index, { ...this.apiKeys[index], ...data })
    },
    showDailyLimitModal(record) {
      this.dailyKey = record
      this.dailyLimitValue = record.daily_limit_usd
      this.dailyModalVisible = true
    },
    async handleSaveDailyLimit() {
      this.dailyLimitLoading = true
      try {
        const res = await updateApiKeyDailyLimit(this.dailyKey.id, { daily_limit_usd: this.dailyLimitValue == null ? null : this.dailyLimitValue })
        this.mergeKeyMetadata(this.dailyKey.id, res.data)
        this.dailyModalVisible = false
        this.$message.success('每日限额已更新')
      } catch (e) {
        this.$message.error(e.message || '更新每日限额失败')
      } finally {
        this.dailyLimitLoading = false
      }
    },
    async handleResetDailyUsage(record) {
      if (this.dailyResettingKeys[record.id]) return
      this.$set(this.dailyResettingKeys, record.id, true)
      try {
        const res = await resetApiKeyDailyUsage(record.id)
        this.mergeKeyMetadata(record.id, res.data)
        this.$message.success('今日限额用量已重置')
      } catch (e) {
        this.$message.error(e.message || '重置今日用量失败')
      } finally {
        this.$delete(this.dailyResettingKeys, record.id)
      }
    },
    async handleResetUsage(record) {
      if (this.resettingKeys[record.id]) return
      this.$set(this.resettingKeys, record.id, true)
      try {
        const res = await resetApiKeyUsage(record.id)
        const index = this.apiKeys.findIndex(key => key.id === record.id)
        if (index !== -1) {
          this.$set(this.apiKeys, index, { ...this.apiKeys[index], ...res.data })
        }
        this.$message.success('API Key 用量统计已重置')
      } catch (e) {
        this.$message.error(e.message || '重置用量统计失败')
      } finally {
        this.$delete(this.resettingKeys, record.id)
      }
    },
    getSeriesLabel(value) {
      return getModelSeriesLabel(value)
    },
    formatMultiplier(value) {
      const num = Number(value || 1)
      return Number.isInteger(num) ? String(num) : num.toFixed(3).replace(/0+$/, '').replace(/\.$/, '')
    },
    async handleReveal(record) {
      await this.ensureRevealedKey(record)
    },
    async ensureRevealedKey(record) {
      if (record._revealedKey) {
        return record._revealedKey
      }
      const index = this.apiKeys.findIndex(k => k.id === record.id)
      if (index < 0) return ''
      this.$set(this.apiKeys[index], '_revealing', true)
      try {
        const res = await revealApiKey(record.id)
        const key = res.data.key || ''
        this.$set(this.apiKeys[index], '_revealedKey', key)
        return key
      } catch (e) {
        this.$message.error('无法揭取密钥安全令牌')
        return ''
      } finally {
        this.$set(this.apiKeys[index], '_revealing', false)
      }
    },
    handleHide(record) {
      const index = this.apiKeys.findIndex(k => k.id === record.id)
      if (index >= 0) {
        this.$set(this.apiKeys[index], '_revealedKey', '')
      }
    },
    handleCopy(text, key) {
      this.copyText(text)
      this.$set(this.copyStates, key, true)
      setTimeout(() => {
        this.$set(this.copyStates, key, false)
      }, 2000)
    },
    copyText(text) {
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
          this.$message.success('已安全复制到剪贴板')
        }).catch(() => {
          this.fallbackCopyText(text)
        })
      } else {
        this.fallbackCopyText(text)
      }
    },
    fallbackCopyText(text) {
      const textarea = document.createElement('textarea')
      textarea.value = text
      textarea.style.position = 'fixed'
      textarea.style.opacity = '0'
      document.body.appendChild(textarea)
      textarea.select()
      try {
        document.execCommand('copy')
        this.$message.success('已复制到剪贴板')
      } catch (err) {
        this.$message.error('复制失败，请尝试手动复制')
      }
      document.body.removeChild(textarea)
    },
    openImportModal(payload) {
      this.pendingImport = {
        key: payload.key || '',
        name: payload.name || '',
        status: payload.status || ''
      }
      this.importTargetApp = 'codex'
      this.importModalVisible = true
    },
    buildCcSwitchDeepLink(apiKey, targetApp) {
      const supportedApps = ['codex', 'claude', 'openclaw', 'hermes']
      const app = supportedApps.includes(targetApp) ? targetApp : 'codex'
      const endpoint = targetApp === 'claude' ? this.relayBase : this.relayOpenaiBase
      const payload = {
        resource: 'provider',
        app,
        name: this.ccswitchProviderName,
        homepage: this.ccswitchHomepage,
        endpoint,
        apiKey
      }
      const model = app === 'codex' ? 'gpt-5.5' : ''
      if (model) {
        payload.model = model
      }
      const params = new URLSearchParams(payload)
      return `ccswitch://v1/import?${params.toString()}`
    },
    openCcSwitchDeepLink(url) {
      const link = document.createElement('a')
      link.href = url
      link.style.display = 'none'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      this.$message.info('已尝试唤起 CC Switch；如果没有反应，请确认本机已安装并注册 ccswitch:// 协议')
    },
    async handleImportToCcSwitch(record) {
      if (!this.relayBase || !this.relayOpenaiBase) {
        this.$message.error('当前站点 API 地址未就绪，暂时无法生成 CC Switch 导入链接')
        return
      }
      const apiKey = await this.ensureRevealedKey(record)
      if (!apiKey) {
        return
      }
      if (record.status !== 'active') {
        this.$message.warning('当前密钥未启用，导入到 CC Switch 后仍无法正常调用，建议先启用')
      }
      this.openImportModal({
        key: apiKey,
        name: record.name,
        status: record.status
      })
    },
    handleImportCreatedKeyToCcSwitch() {
      if (!this.createdKey) {
        this.$message.error('当前没有可导入的 API Key')
        return
      }
      if (!this.relayBase || !this.relayOpenaiBase) {
        this.$message.error('当前站点 API 地址未就绪，暂时无法生成 CC Switch 导入链接')
        return
      }
      this.openImportModal({
        key: this.createdKey,
        name: this.createdKeyName || '新建密钥',
        status: 'active'
      })
    },
    confirmImportToCcSwitch() {
      if (!this.pendingImport.key || !this.pendingImport.name) {
        this.$message.error('当前没有可导入的 API Key')
        return
      }
      if (!this.currentImportEndpoint) {
        this.$message.error('当前导入目标缺少可用 endpoint，请稍后重试')
        return
      }
      this.importModalVisible = false
      this.openCcSwitchDeepLink(this.buildCcSwitchDeepLink(this.pendingImport.key, this.importTargetApp))
    },
    handleToggleStatus(record) {
      const isDisabling = record.status === 'active'
      this.$confirm({
        title: isDisabling ? '禁用安全连接' : '恢复安全连接',
        content: `您确定要${isDisabling ? '禁用' : '重新启用'}密钥「${record.name}」吗？禁用后相关集成将立即停止工作。`,
        okText: isDisabling ? '立即禁用' : '立即启用',
        okType: isDisabling ? 'danger' : 'primary',
        cancelText: '取消',
        onOk: async () => {
          try {
            if (isDisabling) {
              await disableApiKey(record.id)
            } else {
              await enableApiKey(record.id)
            }
            this.$message.success(`API 密钥已${isDisabling ? '禁用' : '启用'}`)
            this.fetchApiKeys()
          } catch (e) {
            console.error('Update key failed:', e)
          }
        }
      })
    },
    handleDelete(record) {
      this.$confirm({
        title: '永久移除密钥',
        content: `注意：移除密钥「${record.name}」操作无法撤销。所有正在使用此密钥的 API 调用都将失效。`,
        okText: '确认删除',
        okType: 'danger',
        cancelText: '取消',
        onOk: async () => {
          try {
            await deleteApiKey(record.id)
            this.$message.success('API 密钥已从云端移除')
            this.fetchApiKeys()
          } catch (e) {
            console.error('Delete key failed:', e)
          }
        }
      })
    },
    statusText(status) {
      const map = { 'active': '运行中', 'disabled': '已挂起', 'expired': '已过期' }
      return map[status] || status
    },
    formatNumber(num) {
      if (!num) return '0'
      return Number(num).toLocaleString()
    },
    formatNumberShort(num) {
      if (!num) return '0'
      if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
      if (num >= 1000) return (num / 1000).toFixed(1) + 'k'
      return num.toString()
    },
    formatTime(time) {
      return formatUtcDate(time, 'YYYY-MM-DD HH:mm') || time || '-'
    }
  }
}
</script>

<style lang="less" scoped>
.api-key-manage {
  position: relative;
  padding: 0;
  background: transparent;

  .daily-limit-note {
    margin-bottom: 16px;
  }

  .daily-usage-cell {
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 13px;
    font-variant-numeric: tabular-nums;

    small {
      color: var(--ios-label-quaternary, #8e8e93);
      font-size: 11.5px;
    }

    /deep/ .ant-btn-link {
      padding: 0 6px 0 0;
      height: 24px;
      font-size: 12px;
    }
  }

  .page-container {
    position: relative;
    z-index: 1;
    max-width: 1280px;
    margin: 0 auto;
  }

  /* ===== Page Header ===== */
  .page-header-section {
    margin-bottom: 16px;

    .header-glass {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border-radius: 18px;
      padding: 20px 22px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

      .header-left {
        min-width: 0;
        flex: 1 1 240px;
      }

      .header-right {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px;
      }

      .header-badge {
        display: inline-block;
        padding: 2px 10px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
        border-radius: 999px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.04em;
        margin-bottom: 8px;
      }

      .page-title {
        font-size: 24px;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ios-label-primary, #1c1c1e);
        margin: 0 0 4px;
        line-height: 1.25;

        span {
          color: var(--ios-blue, #007aff);
        }
      }

      .page-desc {
        font-size: 13px;
        color: var(--ios-label-tertiary, #6e6e73);
        margin: 0;
      }

      .refresh-btn {
        height: 38px;
        border-radius: 10px;
        font-size: 13.5px;
      }

      .create-btn {
        height: 38px;
        padding: 0 18px;
        border-radius: 10px;
        font-weight: 600;
        font-size: 13.5px;
        background: var(--ios-blue, #007aff);
        border-color: var(--ios-blue, #007aff);
        color: #ffffff;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.24), 0 4px 12px -4px rgba(0, 122, 255, 0.42);
        transition: background-color 0.16s ease, border-color 0.16s ease, transform 0.12s ease;

        &:hover {
          background: var(--ios-blue-hover, #0066d6);
          border-color: var(--ios-blue-hover, #0066d6);
        }
      }
    }
  }

  /* ===== Stats Grid ===== */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 16px;

    .stat-card {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border-radius: 18px;
      padding: 16px 18px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      display: flex;
      align-items: center;
      gap: 14px;
      min-width: 0;
      transition: background-color 0.16s ease, box-shadow 0.16s ease;

      &:hover {
        background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
        box-shadow: var(--card-hover-shadow), var(--ios-specular-top);
      }

      .stat-icon-box {
        width: 40px;
        height: 40px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        flex-shrink: 0;

        &.blue {
          background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
          color: var(--ios-blue, #007aff);
        }

        &.green {
          background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          color: var(--ios-green, #248a3d);
        }

        &.purple {
          background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
          color: var(--ios-indigo, #5856d6);
        }

        &.orange {
          background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
          color: var(--ios-orange, #c96a00);
        }
      }

      .stat-info {
        min-width: 0;
        flex: 1;
      }

      .stat-label {
        font-size: 12px;
        color: var(--ios-label-tertiary, #6e6e73);
        margin-bottom: 2px;
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .stat-value {
        font-size: 20px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.02em;
        line-height: 1.25;
        word-break: break-all;

        &.text-green {
          color: var(--ios-green, #248a3d);
        }

        &.text-orange {
          color: var(--ios-orange, #c96a00);
        }

        .unit {
          font-size: 11px;
          font-weight: 500;
          color: var(--ios-label-quaternary, #8e8e93);
          margin-left: 3px;
        }
      }
    }
  }

  /* ===== Table Container ===== */
  .table-container {
    .table-glass {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border-radius: 18px;
      padding: 0;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      overflow: hidden;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    }
  }

  .premium-table {
    /deep/ .ant-table {
      background: transparent;

      .ant-table-thead > tr > th {
        background: rgba(242, 245, 250, 0.72);
        font-weight: 600;
        color: var(--ios-label-tertiary, #6e6e73);
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        padding: 12px 16px;
        font-size: 12px;
      }

      .ant-table-tbody > tr > td {
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
        padding: 14px 16px;
        transition: background-color 0.14s ease;
      }

      .ant-table-tbody > tr:hover > td {
        background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
      }
    }
  }

  .key-name {
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    font-size: 14px;
  }

  .key-group-cell {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;

    /deep/ .ant-tag {
      margin-right: 0;
    }
  }

  .key-group-series {
    font-size: 11.5px;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  /* ===== Key Box UI ===== */
  .key-secure-cell {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .key-box {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    padding: 6px 12px;
    border-radius: 10px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    min-width: 0;
    flex: 1;
    transition: background-color 0.16s ease, border-color 0.16s ease;

    &.is-revealed {
      background: #1c1c1e;
      border-color: #1c1c1e;

      .key-text {
        color: #f2f2f7;
        font-weight: 600;
      }
    }

    .key-text {
      font-family: var(--ios-font-mono);
      font-size: 12.5px;
      color: var(--ios-label-secondary, #48484a);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      display: block;
    }
  }

  .key-actions {
    display: flex;
    gap: 4px;
    flex-shrink: 0;
  }

  .reveal-btn,
  .hide-btn,
  .ccswitch-btn {
    width: 30px;
    height: 30px;
    padding: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    color: var(--ios-label-secondary, #48484a);
    transition: background-color 0.14s ease, color 0.14s ease;

    &:hover {
      color: var(--ios-blue, #007aff);
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    }

    .success-icon {
      color: var(--ios-green, #248a3d);
    }
  }

  .ccswitch-logo-icon {
    width: 16px;
    height: 16px;
    object-fit: contain;
    display: block;
    border-radius: 4px;
  }

  /* ===== Usage Overview ===== */
  .usage-overview {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px 14px;

    .usage-item {
      display: flex;
      align-items: center;
      gap: 4px;

      .u-icon {
        font-size: 13px;

        &.blue {
          color: var(--ios-blue, #007aff);
        }

        &.purple {
          color: var(--ios-indigo, #5856d6);
        }

        &.orange {
          color: var(--ios-orange, #c96a00);
        }
      }

      .u-val {
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        font-size: 12.5px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);
      }

      .text-orange {
        color: var(--ios-orange, #c96a00);
      }
    }
  }

  /* ===== Status Indicator ===== */
  .status-indicator {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    flex-shrink: 0;

    &.active {
      background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
      color: var(--ios-green, #248a3d);

      .dot {
        background: var(--ios-green-dot, #34c759);
      }
    }

    &.disabled {
      background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
      color: var(--ios-red, #d70015);

      .dot {
        background: var(--ios-red-dot, #ff3b30);
      }
    }

    &.expired {
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
      color: var(--ios-orange, #c96a00);

      .dot {
        background: var(--ios-orange-dot, #ff9500);
      }
    }

    .dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
    }
  }

  .time-text {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
  }

  /* ===== Action Row ===== */
  .row-actions {
    display: flex;
    justify-content: center;
    gap: 6px;

    .action-btn {
      width: 30px;
      height: 30px;
      padding: 0;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 15px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      color: var(--ios-label-secondary, #48484a);
      transition: background-color 0.14s ease, color 0.14s ease;

      &:hover {
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
      }

      &.enable-btn {
        color: var(--ios-green, #248a3d);
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
      }

      &.disable-btn {
        color: var(--ios-orange, #c96a00);
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
      }

      &.delete-btn {
        color: var(--ios-red, #d70015);
        background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
      }
    }
  }

  /* ===== Mobile Card List ===== */
  .mobile-spin {
    display: block;
    width: 100%;
  }

  .mobile-key-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .mobile-key-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 16px;
    padding: 14px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .m-card-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;
  }

  .m-card-title-wrap {
    min-width: 0;
    flex: 1;
  }

  .m-card-name {
    font-size: 15px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    line-height: 1.3;
    word-break: break-word;
    margin-bottom: 6px;
  }

  .m-card-tags {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;

    /deep/ .ant-tag {
      margin-right: 0;
      font-size: 11px;
    }
  }

  .m-key-row {
    display: flex;
    flex-direction: column;
    gap: 8px;

    .key-box {
      padding: 8px 10px;

      &.is-revealed .key-text {
        white-space: normal;
        word-break: break-all;
      }
    }
  }

  .m-key-btns {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .m-icon-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 30px;
    padding: 0 10px;
    border-radius: 8px;
    font-size: 12px;
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));

    .success-icon {
      color: var(--ios-green, #248a3d);
    }
  }

  .m-usage-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    padding: 10px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  }

  .m-usage-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }

  .m-usage-label {
    font-size: 11px;
    color: var(--ios-label-tertiary, #6e6e73);
  }

  .m-usage-val {
    font-size: 13px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;

    &.text-orange {
      color: var(--ios-orange, #c96a00);
    }
  }

  .m-daily-box {
    border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    padding-top: 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .m-daily-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 6px;
  }

  .m-daily-val {
    font-size: 12.5px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    font-variant-numeric: tabular-nums;
  }

  .m-daily-tag {
    margin-right: 0;
    font-size: 11px;
  }

  .m-daily-progress {
    width: 100%;
    height: 5px;
    border-radius: 999px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    overflow: hidden;
  }

  .m-daily-progress-bar {
    height: 100%;
    border-radius: 999px;
    background: var(--ios-blue, #007aff);
    transition: width 0.2s ease;

    &.is-exceeded {
      background: var(--ios-red-dot, #ff3b30);
    }
  }

  .m-daily-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 6px;

    small {
      font-size: 11px;
      color: var(--ios-label-quaternary, #8e8e93);
    }
  }

  .m-daily-links {
    display: flex;
    align-items: center;
    gap: 4px;

    /deep/ .ant-btn-link {
      padding: 0 6px;
      height: 24px;
      font-size: 12px;
    }
  }

  .m-card-foot {
    border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    padding-top: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .m-card-actions {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 6px;
  }

  .m-act-btn {
    height: 32px;
    padding: 0 4px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 500;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-color: transparent;
    color: var(--ios-label-primary, #1c1c1e);

    &.is-warn {
      color: var(--ios-orange, #c96a00);
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    }

    &.is-ok {
      color: var(--ios-green, #248a3d);
      background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    }

    &.is-danger {
      color: var(--ios-red, #d70015);
      background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
    }
  }

  .mobile-empty-wrap {
    padding: 40px 16px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border-radius: 16px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
  }

  /* ===== Modals ===== */
  .glass-modal {
    /deep/ .ant-modal-content {
      background: rgba(255, 255, 255, 0.96);
      border-radius: 20px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      overflow: hidden;
      box-shadow: 0 24px 60px -16px rgba(15, 23, 42, 0.24), 0 0 0 0.5px rgba(15, 23, 42, 0.06);
    }

    /deep/ .ant-modal-body {
      padding: 0;
    }
  }

  /* Create Modal Content */
  .modal-form-content {
    padding: 26px 24px 24px;
    text-align: center;

    .modal-illustration {
      width: 56px;
      height: 56px;
      margin: 0 auto 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      border-radius: 16px;

      .main-icon {
        font-size: 26px;
        color: var(--ios-blue, #007aff);
      }
    }

    .modal-title-text {
      font-size: 19px;
      font-weight: 700;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0 0 6px;
      letter-spacing: -0.02em;
    }

    .modal-subtitle {
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 13px;
      line-height: 1.5;
      margin: 0 0 20px;
    }
  }

  .group-mode-options {
    display: flex;
    flex-direction: column;
    gap: 8px;

    /deep/ .ant-radio-wrapper {
      white-space: normal;
      margin-right: 0;
    }
  }

  .import-modal-content {
    padding: 24px 22px 22px;
  }

  .import-modal-brand {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin-bottom: 8px;
  }

  .import-brand-logo {
    width: 34px;
    height: 34px;
    object-fit: contain;
    border-radius: 9px;
  }

  .import-brand-title {
    margin: 0;
    font-size: 18px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .import-modal-content .modal-subtitle {
    text-align: center;
    color: var(--ios-label-tertiary, #6e6e73);
    font-size: 13px;
    margin: 0 0 16px;
  }

  .target-radio-group {
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-bottom: 16px;

    /deep/ .ant-radio-wrapper {
      margin-right: 0;
    }
  }

  .target-card {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 12px 14px;
    border-radius: 12px;
    border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    cursor: pointer;
    transition: background-color 0.16s ease, border-color 0.16s ease;

    &:hover,
    &.active {
      border-color: var(--ios-blue, #007aff);
      background: rgba(0, 122, 255, 0.07);
    }
  }

  .target-card-body {
    flex: 1;
    min-width: 0;
  }

  .target-title {
    font-size: 14px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    margin-bottom: 2px;
  }

  .target-desc {
    font-size: 12px;
    line-height: 1.5;
    color: var(--ios-label-tertiary, #6e6e73);
    word-break: break-all;
  }

  .import-preview {
    margin-bottom: 14px;
    padding: 12px 14px;
    border-radius: 12px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
  }

  .preview-row {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    align-items: flex-start;
    font-size: 12.5px;
    color: var(--ios-label-secondary, #48484a);

    & + .preview-row {
      margin-top: 8px;
    }

    code {
      flex: 1;
      min-width: 0;
      text-align: right;
      word-break: break-all;
      color: var(--ios-label-primary, #1c1c1e);
      background: transparent;
      font-family: var(--ios-font-mono);
    }
  }

  .preview-label {
    flex-shrink: 0;
    color: var(--ios-label-tertiary, #6e6e73);
    font-weight: 600;
  }

  .import-hint-banner {
    margin-bottom: 16px;
    padding: 10px 12px;
    border-radius: 12px;
    background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    border: 0.5px solid rgba(255, 149, 0, 0.25);
    color: var(--ios-orange, #c96a00);
    font-size: 12.5px;
    line-height: 1.55;
  }

  .import-modal-btns {
    margin-top: 0;
  }

  .modern-form {
    text-align: left;

    /deep/ .ant-form-item {
      margin-bottom: 14px;
    }

    /deep/ .ant-form-item-label > label {
      font-weight: 600;
      color: var(--ios-label-secondary, #48484a);
      font-size: 13px;
    }
  }

  .premium-input {
    height: 40px;
    border-radius: 10px;
    border: 1px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    background: rgba(255, 255, 255, 0.86);
    font-weight: 500;
    padding: 0 12px;
    font-size: 14px;
  }

  .modal-btns {
    display: flex;
    gap: 10px;
    margin-top: 20px;

    .ant-btn {
      height: 40px;
      border-radius: 10px;
      font-weight: 600;
      font-size: 14px;
      flex: 1;
    }

    .cancel-btn {
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-color: transparent;
      color: var(--ios-label-secondary, #48484a);

      &:hover {
        background: rgba(118, 118, 128, 0.16);
        color: var(--ios-label-primary, #1c1c1e);
      }
    }

    .submit-btn {
      background: var(--ios-blue, #007aff);
      border-color: var(--ios-blue, #007aff);
      color: #ffffff;

      &:hover {
        background: var(--ios-blue-hover, #0066d6);
        border-color: var(--ios-blue-hover, #0066d6);
      }
    }
  }

  /* Success Modal Detail（无负边距、无绝对定位遮挡长 Key） */
  .modal-success-content {
    padding: 24px 22px 22px;
    text-align: center;

    .success-header {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      margin-bottom: 16px;

      .success-icon-wrapper {
        font-size: 48px;
        line-height: 1;
        color: var(--ios-green-dot, #34c759);
      }
    }

    .success-title {
      font-size: 20px;
      font-weight: 700;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0;
      letter-spacing: -0.02em;
    }

    .success-body {
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .security-warning-banner {
      padding: 12px 14px;
      border-radius: 12px;
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
      border: 0.5px solid rgba(255, 149, 0, 0.25);
      display: flex;
      align-items: flex-start;
      gap: 10px;
      text-align: left;

      .warning-icon {
        font-size: 16px;
        color: var(--ios-orange-dot, #ff9500);
        flex-shrink: 0;
        margin-top: 2px;
      }

      .warning-text {
        color: #8a4b00;
        font-size: 12.5px;
        line-height: 1.55;

        strong {
          color: #a35200;
          font-weight: 700;
        }
      }
    }

    .key-reveal-container {
      text-align: left;

      .key-display-label {
        font-size: 11.5px;
        font-weight: 600;
        color: var(--ios-label-tertiary, #6e6e73);
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 6px;
      }

      .key-reveal-box {
        background: #1c1c1e;
        border-radius: 14px;
        padding: 14px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        cursor: pointer;
        border: 1px solid rgba(255, 255, 255, 0.08);
        transition: background-color 0.16s ease, border-color 0.16s ease;

        &:hover {
          background: #111113;
          border-color: rgba(0, 122, 255, 0.45);
        }

        .key-value-display {
          word-break: break-all;

          code {
            font-family: var(--ios-font-mono);
            color: #f2f2f7;
            font-weight: 600;
            font-size: 13.5px;
            line-height: 1.6;
          }
        }

        .copy-hint-row {
          display: flex;
          justify-content: flex-end;
        }

        .copy-hint {
          font-size: 12px;
          color: rgba(255, 255, 255, 0.78);
          display: inline-flex;
          align-items: center;
          gap: 6px;
          padding: 4px 12px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.12);
          font-weight: 600;
          transition: background-color 0.16s ease, color 0.16s ease;

          &.copied {
            color: #ffffff;
            background: var(--ios-green-dot, #34c759);
          }
        }
      }
    }

    .modal-footer-actions {
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin-top: 2px;
    }

    .import-btn {
      height: 42px;
      border-radius: 12px;
      font-weight: 600;
      font-size: 14px;
      background: var(--ios-blue, #007aff);
      border-color: var(--ios-blue, #007aff);
      color: #ffffff;

      &:hover {
        background: var(--ios-blue-hover, #0066d6);
        border-color: var(--ios-blue-hover, #0066d6);
      }
    }

    .finish-btn {
      height: 42px;
      border-radius: 12px;
      font-weight: 600;
      font-size: 14px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-color: transparent;
      color: var(--ios-label-secondary, #48484a);

      &:hover {
        background: rgba(118, 118, 128, 0.16);
        color: var(--ios-label-primary, #1c1c1e);
      }
    }
  }

  /* ===== Responsive ===== */
  @media (max-width: 1080px) {
    .stats-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 768px) {
    .page-header-section .header-glass {
      padding: 16px;
      border-radius: 16px;

      .header-right {
        width: 100%;

        .ant-btn {
          flex: 1 1 0;
          padding: 0 10px;
        }
      }

      .page-title {
        font-size: 21px;
      }
    }

    .stats-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;

      .stat-card {
        padding: 13px 12px;
        gap: 10px;
        border-radius: 16px;

        .stat-icon-box {
          width: 34px;
          height: 34px;
          border-radius: 10px;
          font-size: 16px;
        }

        .stat-value {
          font-size: 17px;
        }
      }
    }

    .modal-form-content {
      padding: 20px 16px 16px;
    }

    .import-modal-content {
      padding: 20px 16px 16px;
    }

    .modal-success-content {
      padding: 20px 16px 16px;
    }

    .preview-row {
      flex-direction: column;
      gap: 2px;

      code {
        text-align: left;
      }
    }
  }
}
</style>
