<template>
  <div class="health-monitor-page">
    <!-- Real-time Update Notification -->
    <transition name="slide-down">
      <div v-if="showUpdateNotification" class="update-notification">
        <a-icon type="sync" spin style="margin-right: 8px;" />
        数据已更新
      </div>
    </transition>

    <!-- Summary Cards -->
    <a-row :gutter="16" class="stat-row">
      <a-col :xs="12" :sm="12" :lg="6" class="stat-col">
        <a-card class="stat-card">
          <div class="card-icon">
            <a-icon type="cloud-server" />
          </div>
          <a-statistic title="渠道总数" :value="healthList.length" />
        </a-card>
      </a-col>
      <a-col :xs="12" :sm="12" :lg="6" class="stat-col">
        <a-card class="stat-card">
          <div class="card-icon card-icon-success">
            <a-icon type="check-circle" />
          </div>
          <a-statistic title="健康渠道" :value="healthyCount" :value-style="{ color: '#248a3d' }" />
        </a-card>
      </a-col>
      <a-col :xs="12" :sm="12" :lg="6" class="stat-col">
        <a-card class="stat-card">
          <div class="card-icon card-icon-warning">
            <a-icon type="warning" />
          </div>
          <a-statistic title="异常渠道" :value="unhealthyCount" :value-style="{ color: unhealthyCount > 0 ? '#d70015' : '#248a3d' }" />
        </a-card>
      </a-col>
      <a-col :xs="12" :sm="12" :lg="6" class="stat-col">
        <a-card class="stat-card">
          <div class="card-icon card-icon-heart">
            <a-icon type="heart" />
          </div>
          <a-statistic title="平均健康分" :value="avgHealthScore" :precision="0" suffix="分" />
        </a-card>
      </a-col>
    </a-row>

    <!-- Health Status Card -->
    <a-card class="section-card" :bordered="false">
      <div class="section-header">
        <div class="section-title">
          <a-icon type="dashboard" class="section-title-icon" />
          渠道健康状态
        </div>
        <div class="header-actions">
          <div class="auto-refresh-control">
            <a-switch
              v-model="autoRefresh"
              @change="handleAutoRefreshChange"
            >
              <a-icon slot="checkedChildren" type="sync" />
              <a-icon slot="unCheckedChildren" type="pause" />
            </a-switch>
            <span class="auto-refresh-label">自动刷新</span>
          </div>
          <a-button
            type="primary"
            :loading="checkAllLoading"
            @click="handleCheckAll"
            icon="sync"
            class="check-all-btn"
          >
            全部检查
          </a-button>
        </div>
      </div>

      <!-- Empty State -->
      <div v-if="!healthLoading && healthList.length === 0" class="empty-state">
        <a-icon type="inbox" class="empty-icon" />
        <p class="empty-text">暂无渠道数据</p>
        <p class="empty-hint">请先添加渠道配置</p>
      </div>

      <a-table
        v-else-if="!isMobile"
        :columns="healthColumns"
        :data-source="healthList"
        :loading="healthLoading"
        :pagination="false"
        row-key="channel_id"
        class="health-table"
        :scroll="{ x: 1050 }"
      >
        <template slot="channelName" slot-scope="text, record">
          <div class="channel-info">
            <a-badge :status="record.is_healthy ? 'success' : 'error'" />
            <span class="channel-name">{{ text }}</span>
            <a-tag size="small" class="protocol-tag">{{ record.protocol_type }}</a-tag>
          </div>
        </template>

        <template slot="healthCheckModel" slot-scope="text, record">
          <div class="model-editor">
            <a-auto-complete
              :value="record._healthCheckModelDraft"
              :data-source="getChannelModelOptions(record.channel_id)"
              placeholder="输入或选择测试模型"
              class="model-editor-input"
              @change="value => handleHealthCheckModelChange(record, value)"
            />
            <div class="model-editor-hint" :class="{ 'is-dirty': isHealthCheckModelDirty(record) }">
              {{ getHealthCheckModelHint(record) }}
            </div>
          </div>
        </template>

        <template slot="healthScore" slot-scope="text">
          <div class="score-cell">
            <a-progress
              :percent="text != null ? Number(text) : 0"
              :status="text >= 80 ? 'success' : text >= 50 ? 'normal' : 'exception'"
              :stroke-width="8"
              :show-info="false"
              :stroke-color="getScoreGradient(text)"
              class="score-progress"
            />
            <span class="score-text" :class="{ good: text >= 80, warn: text >= 50 && text < 80, bad: text < 50 }">
              {{ text != null ? text : 0 }}
            </span>
          </div>
        </template>

        <template slot="failureCount" slot-scope="text">
          <a-badge
            :count="text || 0"
            :number-style="text > 0 ? { backgroundColor: '#ff3b30', color: '#fff' } : { backgroundColor: 'rgba(118, 118, 128, 0.16)', color: '#6e6e73', boxShadow: 'none' }"
            :overflow-count="99"
            show-zero
          />
        </template>

        <template slot="lastCheckTime" slot-scope="text">
          <span v-if="text" class="time-text">{{ formatDate(text) }}</span>
          <span v-else class="time-text muted">从未检查</span>
        </template>

        <template slot="action" slot-scope="text, record">
          <div class="action-group">
            <a-button
              size="small"
              :loading="record._savingModel"
              :disabled="!isHealthCheckModelDirty(record)"
              @click="handleSaveHealthCheckModel(record)"
            >
              保存
            </a-button>
            <a-button
              type="link"
              size="small"
              :loading="record._checking"
              @click="handleCheckSingle(record)"
              icon="reload"
              class="check-btn"
            >
              检查
            </a-button>
          </div>
        </template>
      </a-table>

      <div v-else class="mobile-health-list">
        <div
          v-for="record in healthList"
          :key="record.channel_id"
          class="mobile-health-card"
        >
          <div class="mobile-card-header">
            <div class="mobile-channel-info">
              <a-badge :status="record.is_healthy ? 'success' : 'error'" />
              <div class="mobile-channel-title">
                <div class="mobile-channel-name">{{ record.channel_name || '-' }}</div>
                <a-tag size="small" class="protocol-tag">{{ record.protocol_type || '-' }}</a-tag>
              </div>
            </div>
            <a-badge
              :count="record.failure_count || 0"
              :number-style="record.failure_count > 0 ? { backgroundColor: '#ff3b30', color: '#fff' } : { backgroundColor: 'rgba(118, 118, 128, 0.16)', color: '#6e6e73', boxShadow: 'none' }"
              :overflow-count="99"
              show-zero
            />
          </div>

          <div class="mobile-score-row">
            <span class="mobile-field-label">健康分数</span>
            <div class="score-cell">
              <a-progress
                :percent="record.health_score != null ? Number(record.health_score) : 0"
                :status="record.health_score >= 80 ? 'success' : record.health_score >= 50 ? 'normal' : 'exception'"
                :stroke-width="8"
                :show-info="false"
                :stroke-color="getScoreGradient(record.health_score)"
                class="score-progress"
              />
              <span class="score-text" :class="{ good: record.health_score >= 80, warn: record.health_score >= 50 && record.health_score < 80, bad: record.health_score < 50 }">
                {{ record.health_score != null ? record.health_score : 0 }}
              </span>
            </div>
          </div>

          <div class="mobile-model-editor">
            <span class="mobile-field-label">测试模型</span>
            <a-auto-complete
              :value="record._healthCheckModelDraft"
              :data-source="getChannelModelOptions(record.channel_id)"
              placeholder="输入或选择测试模型"
              class="model-editor-input"
              @change="value => handleHealthCheckModelChange(record, value)"
            />
            <div class="model-editor-hint" :class="{ 'is-dirty': isHealthCheckModelDirty(record) }">
              {{ getHealthCheckModelHint(record) }}
            </div>
          </div>

          <div class="mobile-meta-row">
            <div class="mobile-field">
              <span class="mobile-field-label">最后检查</span>
              <span v-if="record.last_check_time" class="time-text">{{ formatDate(record.last_check_time) }}</span>
              <span v-else class="time-text muted">从未检查</span>
            </div>
          </div>

          <div class="mobile-action-row">
            <a-button
              size="small"
              :loading="record._savingModel"
              :disabled="!isHealthCheckModelDirty(record)"
              @click="handleSaveHealthCheckModel(record)"
            >
              保存模型
            </a-button>
            <a-button
              type="primary"
              size="small"
              :loading="record._checking"
              @click="handleCheckSingle(record)"
              icon="reload"
            >
              检查
            </a-button>
          </div>
        </div>
      </div>
    </a-card>

    <!-- Health Logs Card -->
    <a-card class="section-card section-card-logs" :bordered="false">
      <div class="section-header">
        <div class="section-title">
          <a-icon type="file-text" class="section-title-icon" />
          检查日志
        </div>
        <a-select
          v-model="logChannelFilter"
          placeholder="筛选渠道"
          allowClear
          class="log-filter-select"
          @change="handleLogFilterChange"
        >
          <a-select-option
            v-for="item in healthList"
            :key="item.channel_id"
            :value="item.channel_id"
          >
            {{ item.channel_name }}
          </a-select-option>
        </a-select>
      </div>

      <a-table
        v-if="!isMobile"
        :columns="logColumns"
        :data-source="logList"
        :loading="logLoading"
        :pagination="logPagination"
        row-key="id"
        @change="handleLogTableChange"
        size="middle"
        :scroll="{ x: 980 }"
      >
        <template slot="status" slot-scope="text">
          <a-badge :status="text === 'success' ? 'success' : 'error'" :text="text === 'success' ? '成功' : '失败'" />
        </template>

        <template slot="responseTime" slot-scope="text">
          <span v-if="text != null" class="time-value" :class="{ slow: text > 3000 }">{{ text }} ms</span>
          <span v-else class="time-text muted">-</span>
        </template>

        <template slot="errorMessage" slot-scope="text">
          <a-tooltip v-if="text" :title="text" placement="topLeft">
            <span class="error-text">{{ text.length > 40 ? text.substring(0, 40) + '...' : text }}</span>
          </a-tooltip>
          <span v-else class="time-text muted">-</span>
        </template>

        <template slot="checkedAt" slot-scope="text">
          <span class="time-text">{{ text ? formatDate(text) : '-' }}</span>
        </template>
      </a-table>

      <div v-else class="mobile-log-list">
        <a-spin v-if="logLoading" />
        <template v-else-if="logList.length > 0">
          <div
            v-for="record in logList"
            :key="record.id"
            class="mobile-log-card"
          >
            <div class="mobile-card-header">
              <div class="mobile-log-title">
                <div class="mobile-channel-name">{{ record.channel_name || '-' }}</div>
                <div class="mobile-log-model">{{ record.model || '-' }}</div>
              </div>
              <a-badge :status="record.status === 'success' ? 'success' : 'error'" :text="record.status === 'success' ? '成功' : '失败'" />
            </div>
            <div class="mobile-log-meta">
              <span v-if="record.response_time != null" class="time-value" :class="{ slow: record.response_time > 3000 }">{{ record.response_time }} ms</span>
              <span v-else class="time-text muted">-</span>
              <span class="time-text">{{ record.checked_at ? formatDate(record.checked_at) : '-' }}</span>
            </div>
            <div v-if="record.error_message" class="mobile-log-error">{{ record.error_message }}</div>
          </div>
          <a-pagination
            class="mobile-pagination"
            simple
            :current="logPagination.current"
            :page-size="logPagination.pageSize"
            :total="logPagination.total"
            @change="handleLogMobilePageChange"
          />
        </template>
        <div v-else class="mobile-empty">暂无检查日志</div>
      </div>
    </a-card>
  </div>
</template>

<script>
import { getHealthStatus, triggerHealthCheck, checkSingleChannel, getHealthLogs } from '@/api/system'
import { updateChannelHealthCheckModel } from '@/api/channel'
import { getChannelsModels } from '@/api/chat'
import { formatDate } from '@/utils'

export default {
  name: 'HealthMonitor',
  data() {
    return {
      healthLoading: false,
      checkAllLoading: false,
      healthList: [],
      channelModelOptions: {},
      cardAnimated: false,
      autoRefresh: false,
      autoRefreshTimer: null,
      showUpdateNotification: false,
      isMobile: false,
      healthColumns: [
        { title: '渠道', dataIndex: 'channel_name', key: 'channelName', scopedSlots: { customRender: 'channelName' } },
        {
          title: '测试模型',
          dataIndex: 'health_check_model',
          key: 'healthCheckModel',
          width: 280,
          scopedSlots: { customRender: 'healthCheckModel' }
        },
        {
          title: '健康分数',
          dataIndex: 'health_score',
          key: 'healthScore',
          width: 160,
          scopedSlots: { customRender: 'healthScore' }
        },
        {
          title: '连续失败',
          dataIndex: 'failure_count',
          key: 'failureCount',
          width: 100,
          align: 'center',
          scopedSlots: { customRender: 'failureCount' }
        },
        {
          title: '最后检查',
          dataIndex: 'last_check_time',
          key: 'lastCheckTime',
          width: 170,
          scopedSlots: { customRender: 'lastCheckTime' }
        },
        {
          title: '操作',
          key: 'action',
          width: 140,
          align: 'center',
          scopedSlots: { customRender: 'action' }
        }
      ],
      logLoading: false,
      logList: [],
      logChannelFilter: undefined,
      logPagination: {
        current: 1,
        pageSize: 10,
        total: 0,
        showSizeChanger: true,
        showTotal: total => `共 ${total} 条`
      },
      logColumns: [
        { title: '渠道', dataIndex: 'channel_name', key: 'channel_name', width: 150 },
        { title: '模型', dataIndex: 'model', key: 'model', ellipsis: true },
        {
          title: '结果',
          dataIndex: 'status',
          key: 'status',
          width: 90,
          scopedSlots: { customRender: 'status' }
        },
        {
          title: '响应时间',
          dataIndex: 'response_time',
          key: 'responseTime',
          width: 110,
          scopedSlots: { customRender: 'responseTime' }
        },
        {
          title: '错误信息',
          dataIndex: 'error_message',
          key: 'errorMessage',
          ellipsis: true,
          scopedSlots: { customRender: 'errorMessage' }
        },
        {
          title: '时间',
          dataIndex: 'checked_at',
          key: 'checkedAt',
          width: 170,
          scopedSlots: { customRender: 'checkedAt' }
        }
      ]
    }
  },
  computed: {
    healthyCount() {
      return this.healthList.filter(h => h.is_healthy).length
    },
    unhealthyCount() {
      return this.healthList.filter(h => !h.is_healthy).length
    },
    avgHealthScore() {
      if (!this.healthList.length) return 0
      const sum = this.healthList.reduce((acc, h) => acc + (Number(h.health_score) || 0), 0)
      return sum / this.healthList.length
    }
  },
  mounted() {
    this.updateViewport()
    window.addEventListener('resize', this.updateViewport)
    this.fetchHealthStatus()
    this.fetchChannelModelOptions()
    this.fetchHealthLogs()
    // Trigger card animation
    setTimeout(() => {
      this.cardAnimated = true
    }, 100)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.updateViewport)
    this.clearAutoRefresh()
  },
  methods: {
    formatDate,
    updateViewport() {
      this.isMobile = window.innerWidth <= 768
    },
    normalizeHealthCheckModel(value) {
      if (value == null) return ''
      return String(value).trim()
    },
    getChannelModelOptions(channelId) {
      return this.channelModelOptions[channelId] || []
    },
    getHealthCheckModelHint(record) {
      if (this.isHealthCheckModelDirty(record)) {
        return '当前输入未保存，检查时会优先使用当前输入值'
      }
      if (record.health_check_model) {
        return '已保存渠道测试模型'
      }
      if (record.effective_health_check_model) {
        return `未单独设置，当前默认使用：${record.effective_health_check_model}`
      }
      return '未配置映射时将使用默认兜底模型'
    },
    isHealthCheckModelDirty(record) {
      return this.normalizeHealthCheckModel(record._healthCheckModelDraft) !== this.normalizeHealthCheckModel(record.health_check_model)
    },
    handleHealthCheckModelChange(record, value) {
      const index = this.healthList.findIndex(item => item.channel_id === record.channel_id)
      if (index >= 0) {
        this.$set(this.healthList[index], '_healthCheckModelDraft', value || '')
      }
    },
    getScoreGradient(score) {
      if (score >= 80) {
        return '#34c759'
      } else if (score >= 50) {
        return '#ff9500'
      } else {
        return '#ff3b30'
      }
    },
    handleAutoRefreshChange(checked) {
      if (checked) {
        this.startAutoRefresh()
      } else {
        this.clearAutoRefresh()
      }
    },
    startAutoRefresh() {
      this.clearAutoRefresh()
      this.autoRefreshTimer = setInterval(() => {
        this.fetchHealthStatus(true)
        this.fetchHealthLogs()
      }, 30000) // Refresh every 30 seconds
    },
    clearAutoRefresh() {
      if (this.autoRefreshTimer) {
        clearInterval(this.autoRefreshTimer)
        this.autoRefreshTimer = null
      }
    },
    showNotification() {
      this.showUpdateNotification = true
      setTimeout(() => {
        this.showUpdateNotification = false
      }, 2000)
    },
    async fetchHealthStatus(silent = false) {
      this.healthLoading = !silent
      try {
        const res = await getHealthStatus()
        const list = res.data || []
        const existingRows = {}
        this.healthList.forEach(item => {
          existingRows[item.channel_id] = item
        })
        this.healthList = list.map(item => {
          const previous = existingRows[item.channel_id]
          const savedModel = this.normalizeHealthCheckModel(item.health_check_model)
          const previousDraft = previous ? this.normalizeHealthCheckModel(previous._healthCheckModelDraft) : ''
          const nextDraft = previous && !previous._savingModel && previousDraft !== this.normalizeHealthCheckModel(previous.health_check_model)
            ? previous._healthCheckModelDraft
            : savedModel

          return {
            ...item,
            _checking: previous ? !!previous._checking : false,
            _savingModel: previous ? !!previous._savingModel : false,
            _healthCheckModelDraft: nextDraft
          }
        })
        if (silent) {
          this.showNotification()
        }
      } catch (err) {
        console.error('Failed to fetch health status:', err)
        if (!silent) {
          this.$message.error('获取健康状态失败')
        }
      } finally {
        this.healthLoading = false
      }
    },
    async fetchChannelModelOptions() {
      try {
        const res = await getChannelsModels()
        const channels = res.data || []
        const options = {}
        channels.forEach(channel => {
          const modelNames = (channel.models || [])
            .map(item => this.normalizeHealthCheckModel(item.actual_model_name))
            .filter(Boolean)
          options[channel.channel_id] = Array.from(new Set(modelNames))
        })
        this.channelModelOptions = options
      } catch (err) {
        console.error('Failed to fetch channel model options:', err)
      }
    },
    async handleCheckAll() {
      this.checkAllLoading = true
      try {
        await triggerHealthCheck()
        this.$message.success('已触发全部渠道健康检查')
        setTimeout(() => {
          this.fetchHealthStatus()
          this.fetchHealthLogs()
        }, 2000)
      } catch (err) {
        console.error('Failed to trigger health check:', err)
      } finally {
        this.checkAllLoading = false
      }
    },
    async handleCheckSingle(record) {
      const index = this.healthList.findIndex(h => h.channel_id === record.channel_id)
      if (index >= 0) {
        this.$set(this.healthList[index], '_checking', true)
      }
      try {
        const modelName = this.normalizeHealthCheckModel(record._healthCheckModelDraft)
        await checkSingleChannel(record.channel_id, {
          model_name: modelName || null
        })
        this.$message.success(`已触发 ${record.channel_name} 的健康检查`)
        setTimeout(() => {
          this.fetchHealthStatus()
          this.fetchHealthLogs()
        }, 2000)
      } catch (err) {
        console.error('Failed to check channel:', err)
      } finally {
        if (index >= 0) {
          this.$set(this.healthList[index], '_checking', false)
        }
      }
    },
    async handleSaveHealthCheckModel(record) {
      const index = this.healthList.findIndex(h => h.channel_id === record.channel_id)
      if (index < 0) return

      this.$set(this.healthList[index], '_savingModel', true)
      try {
        const healthCheckModel = this.normalizeHealthCheckModel(record._healthCheckModelDraft)
        await updateChannelHealthCheckModel(record.channel_id, {
          health_check_model: healthCheckModel || ''
        })
        this.$message.success(`已保存 ${record.channel_name} 的测试模型`)
        await this.fetchHealthStatus(true)
      } catch (err) {
        console.error('Failed to save channel health check model:', err)
        this.$message.error('保存测试模型失败')
      } finally {
        if (this.healthList[index]) {
          this.$set(this.healthList[index], '_savingModel', false)
        }
      }
    },
    async fetchHealthLogs() {
      this.logLoading = true
      try {
        const params = {
          page: this.logPagination.current,
          page_size: this.logPagination.pageSize
        }
        if (this.logChannelFilter) {
          params.channel_id = this.logChannelFilter
        }
        const res = await getHealthLogs(params)
        const data = res.data || {}
        this.logList = data.list || []
        this.logPagination.total = data.total || 0
      } catch (err) {
        console.error('Failed to fetch health logs:', err)
      } finally {
        this.logLoading = false
      }
    },
    handleLogFilterChange() {
      this.logPagination.current = 1
      this.fetchHealthLogs()
    },
    handleLogTableChange(pagination) {
      this.logPagination.current = pagination.current
      this.logPagination.pageSize = pagination.pageSize
      this.fetchHealthLogs()
    },
    handleLogMobilePageChange(page, pageSize) {
      this.logPagination.current = page
      this.logPagination.pageSize = pageSize
      this.fetchHealthLogs()
    }
  }
}
</script>

<style lang="less" scoped>
.health-monitor-page {
  padding: 0;

  .update-notification {
    position: fixed;
    top: 76px;
    right: 20px;
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    padding: 10px 18px;
    border-radius: 999px;
    box-shadow: var(--ios-shadow-dock);
    z-index: 1000;
    display: flex;
    align-items: center;
    font-size: 13px;
    font-weight: 500;
    color: var(--ios-blue, #007aff);
  }

  .slide-down-enter-active,
  .slide-down-leave-active {
    transition: opacity 0.22s ease, transform 0.22s ease;
  }

  .slide-down-enter,
  .slide-down-leave-to {
    transform: translateY(-12px);
    opacity: 0;
  }

  .stat-row {
    display: flex;
    flex-wrap: wrap;
    margin-bottom: 0;

    .stat-col {
      margin-bottom: 16px;
      display: flex;
    }

    .stat-card {
      width: 100%;
      border-radius: 18px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      transition: transform 0.16s ease, box-shadow 0.16s ease;

      /deep/ .ant-card-body {
        height: 100%;
        padding: 18px 20px;
        display: flex;
        flex-direction: row-reverse;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
      }

      .card-icon {
        width: 44px;
        height: 44px;
        border-radius: 13px;
        flex-shrink: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);

        &.card-icon-success {
          background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          color: var(--ios-green, #248a3d);
        }

        &.card-icon-warning {
          background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
          color: var(--ios-red, #d70015);
        }

        &.card-icon-heart {
          background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
          color: var(--ios-orange, #c96a00);
        }
      }

      &:hover {
        box-shadow: var(--card-hover-shadow), var(--ios-specular-top);
        transform: translateY(-2px);
      }

      /deep/ .ant-statistic {
        min-width: 0;
      }

      /deep/ .ant-statistic-title {
        color: var(--ios-label-tertiary, #6e6e73);
        font-size: 13px;
        font-weight: 500;
        margin-bottom: 4px;
      }

      /deep/ .ant-statistic-content {
        color: var(--ios-label-primary, #1c1c1e);
        font-size: 26px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
      }
    }
  }

  .section-card {
    border-radius: 18px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    &.section-card-logs {
      margin-top: 16px;
    }

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px 12px;
      margin-bottom: 16px;

      .section-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);
        display: flex;
        align-items: center;
        gap: 8px;

        .section-title-icon {
          color: var(--ios-blue, #007aff);
          font-size: 17px;
        }
      }

      .header-actions {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px 14px;

        .auto-refresh-control {
          display: inline-flex;
          align-items: center;
          gap: 8px;
          flex-shrink: 0;
        }

        .auto-refresh-label {
          font-size: 13.5px;
          color: var(--ios-label-secondary, #48484a);
          white-space: nowrap;
        }

        .check-all-btn {
          font-weight: 600;
        }
      }
    }

    .log-filter-select {
      width: 200px;
      max-width: 100%;
    }

    .empty-state {
      text-align: center;
      padding: 56px 20px;

      .empty-icon {
        font-size: 56px;
        color: var(--ios-label-quaternary, #8e8e93);
      }

      .empty-text {
        font-size: 15px;
        color: var(--ios-label-secondary, #48484a);
        margin-top: 14px;
        margin-bottom: 6px;
      }

      .empty-hint {
        font-size: 13px;
        color: var(--ios-label-quaternary, #8e8e93);
      }
    }
  }

  .channel-info {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;

    .channel-name {
      font-weight: 500;
      color: var(--ios-label-primary, #1c1c1e);
    }

    .protocol-tag {
      margin-right: 0;
      border-radius: 999px;
    }
  }

  .score-cell {
    display: flex;
    align-items: center;
    gap: 10px;

    .score-progress {
      width: 100px;
    }

    .score-text {
      font-weight: 600;
      font-size: 13px;
      min-width: 28px;
      text-align: right;
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;

      &.good { color: var(--ios-green, #248a3d); }
      &.warn { color: var(--ios-orange, #c96a00); }
      &.bad { color: var(--ios-red, #d70015); }
    }
  }

  .time-text {
    font-size: 13px;
    color: var(--ios-label-secondary, #48484a);
    font-variant-numeric: tabular-nums;

    &.muted {
      color: var(--ios-label-quaternary, #8e8e93);
    }
  }

  .time-value {
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    font-size: 13px;
    color: var(--ios-label-secondary, #48484a);

    &.slow {
      color: var(--ios-orange, #c96a00);
      font-weight: 600;
    }
  }

  .error-text {
    font-size: 12px;
    color: var(--ios-red, #d70015);
    cursor: pointer;
    transition: opacity 0.14s ease;

    &:hover {
      opacity: 0.78;
    }
  }

  .check-btn {
    color: var(--ios-blue, #007aff);
  }

  .model-editor {
    display: flex;
    flex-direction: column;
    gap: 5px;

    .model-editor-input {
      width: 100%;
    }

    .model-editor-hint {
      font-size: 12px;
      line-height: 1.4;
      color: var(--ios-label-quaternary, #8e8e93);

      &.is-dirty {
        color: var(--ios-orange, #c96a00);
      }
    }
  }

  .action-group {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
  }

  .mobile-health-list,
  .mobile-log-list {
    display: none;
  }

  .health-table {
    /deep/ .ant-table {
      background: transparent;

      .ant-table-thead > tr > th {
        background: rgba(242, 245, 250, 0.72);
        font-weight: 600;
        color: var(--ios-label-tertiary, #6e6e73);
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }

      .ant-table-tbody > tr {
        > td {
          border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
          transition: background-color 0.14s ease;
        }

        &:hover > td {
          background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
        }
      }
    }
  }

  /deep/ .ant-badge-status-dot {
    width: 8px;
    height: 8px;
  }

  /deep/ .ant-switch-checked {
    background-color: var(--ios-green-dot, #34c759);
  }

  @media (max-width: 768px) {
    .update-notification {
      top: 64px;
      right: 12px;
      padding: 8px 14px;
    }

    .stat-row {
      margin-bottom: 2px;

      .stat-col {
        margin-bottom: 12px;
      }

      .stat-card {
        border-radius: 16px;

        &:hover {
          transform: none;
        }

        /deep/ .ant-card-body {
          padding: 14px;
          gap: 8px;
        }

        .card-icon {
          width: 36px;
          height: 36px;
          border-radius: 10px;
          font-size: 17px;
        }

        /deep/ .ant-statistic-title {
          margin-bottom: 2px;
          font-size: 12px;
        }

        /deep/ .ant-statistic-content {
          font-size: 22px;
        }
      }
    }

    .section-card {
      border-radius: 16px;

      &.section-card-logs {
        margin-top: 14px;
      }

      /deep/ .ant-card-body {
        padding: 14px;
      }

      .section-header {
        align-items: stretch;
        flex-direction: column;
        gap: 10px;
        margin-bottom: 14px;

        .section-title {
          font-size: 15px;
        }

        .header-actions {
          width: 100%;
          justify-content: space-between;
          flex-wrap: wrap;
          gap: 10px;
        }
      }

      .log-filter-select {
        width: 100%;
      }
    }

    .health-table {
      display: none;
    }

    .mobile-health-list,
    .mobile-log-list {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .mobile-health-card,
    .mobile-log-card {
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      border-radius: 14px;
      padding: 14px;
    }

    .mobile-card-header {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px;
    }

    .mobile-channel-info {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      min-width: 0;
    }

    .mobile-channel-title,
    .mobile-log-title {
      min-width: 0;
      flex: 1;
    }

    .mobile-channel-name {
      color: var(--ios-label-primary, #1c1c1e);
      font-size: 15px;
      font-weight: 600;
      line-height: 1.35;
      overflow-wrap: anywhere;
    }

    .mobile-channel-title .protocol-tag {
      margin-top: 6px;
      margin-right: 0;
      max-width: 100%;
      white-space: normal;
      border-radius: 999px;
    }

    .mobile-field-label {
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12px;
    }

    .mobile-score-row,
    .mobile-model-editor,
    .mobile-meta-row {
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-top: 12px;
    }

    .score-cell {
      width: 100%;

      .score-progress {
        flex: 1;
        width: auto;
      }
    }

    .mobile-model-editor {
      .model-editor-input {
        width: 100%;
      }

      .model-editor-hint {
        font-size: 12px;
        line-height: 1.4;
        color: var(--ios-label-quaternary, #8e8e93);

        &.is-dirty {
          color: var(--ios-orange, #c96a00);
        }
      }
    }

    .mobile-field {
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 0;
    }

    .mobile-action-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: flex-end;
      gap: 8px;
      margin-top: 12px;
      padding-top: 12px;
      border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .mobile-log-model {
      margin-top: 4px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12px;
      font-family: var(--ios-font-mono);
      line-height: 1.4;
      overflow-wrap: anywhere;
    }

    .mobile-log-meta {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 6px 10px;
      margin-top: 10px;
      font-size: 12px;
    }

    .mobile-log-error {
      margin-top: 10px;
      padding: 8px 10px;
      color: var(--ios-red, #d70015);
      font-size: 12px;
      line-height: 1.5;
      background: var(--ios-red-tint, rgba(255, 59, 48, 0.11));
      border-radius: 10px;
      overflow-wrap: anywhere;
    }

    .mobile-pagination {
      display: flex;
      justify-content: center;
      padding: 4px 0 2px;
    }

    .mobile-empty {
      padding: 36px 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      text-align: center;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-radius: 12px;
    }
  }

  @media (max-width: 420px) {
    .stat-row .stat-col {
      width: 100%;
      flex: 0 0 100%;
      max-width: 100%;
    }

    .section-card .section-header .header-actions {
      .check-all-btn {
        width: 100%;
      }
    }
  }
}
</style>
