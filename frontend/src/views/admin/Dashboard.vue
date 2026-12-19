<template>
  <div class="dashboard-page">
    <div class="dashboard-header">
      <h2 class="page-title">
        <a-icon type="dashboard" class="title-icon" />
        系统概览
      </h2>
      <div class="header-actions">
        <a-tooltip title="自动刷新">
          <a-switch
            v-model="autoRefresh"
            @change="toggleAutoRefresh"
            checked-children="ON"
            un-checked-children="OFF"
          />
        </a-tooltip>
        <a-button
          type="primary"
          icon="reload"
          :loading="loading"
          @click="refreshAll"
          class="refresh-btn"
        >
          刷新数据
        </a-button>
      </div>
    </div>

    <a-spin :spinning="loading" tip="加载中...">
      <a-row :gutter="16" class="stat-row">
        <a-col
          v-for="card in statCards"
          :key="card.title"
          :xs="24"
          :sm="12"
          :lg="8"
          class="stat-col"
        >
          <div class="stat-card-wrapper">
            <a-card :class="['stat-card', card.class]" @click="card.onClick">
              <div class="stat-card-content">
                <div class="stat-icon">
                  <a-icon :type="card.icon" />
                </div>
                <div class="stat-info">
                  <div class="stat-title">{{ card.title }}</div>
                  <div v-if="card.format === 'usd'" class="stat-value amount-value">
                    {{ formatUsd(card.value) }}
                  </div>
                  <div v-else class="stat-value">
                    <count-to :start-val="0" :end-val="card.value" :duration="1500" />
                  </div>
                  <div class="stat-desc">
                    <span>{{ card.desc }}</span>
                    <span v-if="card.todayIncrement !== undefined" class="stat-increment">
                      <a-icon type="rise" />
                      今日新增 {{ formatNumber(card.todayIncrement) }} 人
                    </span>
                  </div>
                </div>
              </div>
            </a-card>
          </div>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="chart-row">
        <a-col :span="24" class="chart-col">
          <a-card class="chart-card">
            <template slot="title">
              <div class="card-title-block">
                <span class="card-title-main">请求趋势（{{ currentRangeLabel }}）</span>
                <span class="card-title-sub">图表和表格使用同一统计口径</span>
              </div>
            </template>
            <template slot="extra">
              <a-radio-group
                :value="selectedRange"
                size="small"
                button-style="solid"
                @change="handleRangeChange"
              >
                <a-radio-button value="today">当天</a-radio-button>
                <a-radio-button value="7d">七天</a-radio-button>
                <a-radio-button value="30d">一个月</a-radio-button>
              </a-radio-group>
            </template>
            <div ref="requestChart" class="chart"></div>
          </a-card>
        </a-col>
      </a-row>

      <a-row :gutter="16" class="table-row">
        <a-col :span="24">
          <a-card class="table-card">
            <template slot="title">
              <div class="card-title-block">
                <span class="card-title-main">详细统计</span>
                <span class="card-title-sub">{{ tableSubtitle }}</span>
              </div>
            </template>
            <a-table
              v-if="!isMobile"
              :columns="requestStatsColumns"
              :data-source="requestStats"
              :pagination="false"
              :loading="statsLoading"
              :row-key="getRowKey"
              size="middle"
              :scroll="{ x: 920 }"
              :row-class-name="(_, index) => index % 2 === 0 ? 'table-row-light' : 'table-row-dark'"
            >
              <template slot="date" slot-scope="text">
                <a-tag :color="selectedRange === 'today' ? 'cyan' : 'blue'">{{ text }}</a-tag>
              </template>
              <template slot="total_requests" slot-scope="text">
                <a-tag class="metric-tag metric-tag-total">{{ formatNumber(text) }}</a-tag>
              </template>
              <template slot="active_users" slot-scope="text">
                <a-tag class="user-tag user-tag-active">{{ formatNumber(text) }}</a-tag>
              </template>
              <template slot="new_users" slot-scope="text">
                <a-tag class="user-tag user-tag-new">{{ formatNumber(text) }}</a-tag>
              </template>
              <template slot="total_tokens" slot-scope="text">
                <a-tag class="token-tag token-tag-total">{{ formatNumber(text) }}</a-tag>
              </template>
              <template slot="total_cost" slot-scope="text">
                <a-tag class="cost-tag">{{ formatUsd(text) }}</a-tag>
              </template>
            </a-table>

            <div v-else class="mobile-stats-list">
              <a-spin v-if="statsLoading" />
              <template v-else-if="requestStats.length">
                <div
                  v-for="record in requestStats"
                  :key="getRowKey(record)"
                  class="mobile-stat-row"
                >
                  <div class="mobile-stat-date">
                    <a-tag :color="selectedRange === 'today' ? 'cyan' : 'blue'">{{ record.label || record.date }}</a-tag>
                  </div>
                  <div class="mobile-stat-grid">
                    <div class="mobile-stat-item">
                      <span class="mobile-stat-label">请求次数</span>
                      <span class="mobile-stat-value total">{{ formatNumber(record.total_requests) }}</span>
                    </div>
                    <div class="mobile-stat-item">
                      <span class="mobile-stat-label">活跃用户</span>
                      <span class="mobile-stat-value active-user">{{ formatNumber(record.active_users) }}</span>
                    </div>
                    <div class="mobile-stat-item">
                      <span class="mobile-stat-label">新增用户</span>
                      <span class="mobile-stat-value new-user">{{ formatNumber(record.new_users) }}</span>
                    </div>
                    <div class="mobile-stat-item">
                      <span class="mobile-stat-label">使用 Token</span>
                      <span class="mobile-stat-value token">{{ formatNumber(record.total_tokens) }}</span>
                    </div>
                    <div class="mobile-stat-item full">
                      <span class="mobile-stat-label">消耗金额</span>
                      <span class="mobile-stat-value cost">{{ formatUsd(record.total_cost) }}</span>
                    </div>
                  </div>
                </div>
              </template>
              <div v-else class="mobile-empty">暂无统计数据</div>
            </div>
          </a-card>
        </a-col>
      </a-row>
    </a-spin>
  </div>
</template>

<script>
import { getDashboardStats, getRequestStats } from '@/api/system'
import CountTo from 'vue-count-to'

const RANGE_LABEL_MAP = {
  today: '当天',
  '7d': '近 7 天',
  '30d': '近 30 天'
}

export default {
  name: 'Dashboard',
  components: {
    CountTo
  },
  data() {
    return {
      loading: false,
      statsLoading: false,
      autoRefresh: false,
      refreshTimer: null,
      resizeHandler: null,
      isMobile: false,
      selectedRange: '7d',
      stats: {},
      requestStats: [],
      requestStatsColumns: [
        {
          title: '时间',
          dataIndex: 'label',
          key: 'label',
          scopedSlots: { customRender: 'date' }
        },
        {
          title: '请求次数',
          dataIndex: 'total_requests',
          key: 'total_requests',
          scopedSlots: { customRender: 'total_requests' }
        },
        {
          title: '活跃用户',
          dataIndex: 'active_users',
          key: 'active_users',
          scopedSlots: { customRender: 'active_users' }
        },
        {
          title: '新增用户',
          dataIndex: 'new_users',
          key: 'new_users',
          scopedSlots: { customRender: 'new_users' }
        },
        {
          title: '使用 Token',
          dataIndex: 'total_tokens',
          key: 'total_tokens',
          scopedSlots: { customRender: 'total_tokens' }
        },
        {
          title: '消耗金额',
          dataIndex: 'total_cost',
          key: 'total_cost',
          scopedSlots: { customRender: 'total_cost' }
        }
      ],
      requestChart: null
    }
  },
  computed: {
    statCards() {
      return [
        {
          title: '用户总数',
          value: this.stats.user_total || 0,
          icon: 'team',
          gradient: 'linear-gradient(135deg, #7c3aed 0%, #a855f7 100%)',
          class: 'users-card',
          desc: '当前注册用户',
          todayIncrement: this.stats.today_new_users || 0,
          onClick: () => this.$router.push('/admin/users')
        },
        {
          title: '今日活跃用户',
          value: this.stats.today_active_users || 0,
          icon: 'usergroup-add',
          gradient: 'linear-gradient(135deg, #db2777 0%, #f472b6 100%)',
          class: 'active-users-card',
          desc: '今日至少使用一次',
          onClick: () => this.$router.push('/admin/logs')
        },
        {
          title: '模型总数',
          value: this.stats.model_total || 0,
          icon: 'appstore',
          gradient: 'linear-gradient(135deg, #0f766e 0%, #14b8a6 100%)',
          class: 'models-card',
          desc: '当前已配置模型',
          onClick: () => this.$router.push('/admin/models')
        },
        {
          title: '今日请求次数',
          value: this.stats.today_requests || 0,
          icon: 'thunderbolt',
          gradient: 'linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%)',
          class: 'requests-card',
          desc: '今日累计调用',
          onClick: () => this.$router.push('/admin/logs')
        },
        {
          title: '今日使用 Token',
          value: this.stats.today_tokens || 0,
          icon: 'code',
          gradient: 'linear-gradient(135deg, #10b981 0%, #14b8a6 100%)',
          class: 'tokens-card',
          desc: '今日累计 Token',
          onClick: () => this.$router.push('/admin/logs')
        },
        {
          title: '今日使用金额',
          value: this.stats.today_cost || 0,
          icon: 'dollar',
          gradient: 'linear-gradient(135deg, #f97316 0%, #fb7185 100%)',
          class: 'cost-card',
          desc: '今日累计 USD',
          format: 'usd',
          onClick: () => this.$router.push('/admin/logs')
        }
      ]
    },
    currentRangeLabel() {
      return RANGE_LABEL_MAP[this.selectedRange] || RANGE_LABEL_MAP['7d']
    },
    tableSubtitle() {
      return this.selectedRange === 'today'
        ? '按当天每 2 小时聚合'
        : `按${this.currentRangeLabel.replace('近 ', '')}每日聚合`
    }
  },
  mounted() {
    this.updateViewport()
    this.initCharts()
    this.refreshAll()
  },
  beforeDestroy() {
    if (this.refreshTimer) {
      clearInterval(this.refreshTimer)
    }
    if (this.resizeHandler) {
      window.removeEventListener('resize', this.resizeHandler)
    }
    if (this.requestChart) {
      this.requestChart.dispose()
    }
  },
  methods: {
    updateViewport() {
      this.isMobile = window.innerWidth <= 767
    },
    formatNumber(value) {
      return Number(value || 0).toLocaleString('zh-CN')
    },
    formatUsd(value) {
      const amount = Number(value || 0)
      return `$${amount.toLocaleString('en-US', {
        minimumFractionDigits: 6,
        maximumFractionDigits: 6
      })}`
    },
    getRowKey(record) {
      return record.bucket_key || record.date || record.label
    },
    async fetchDashboardStats() {
      this.loading = true
      try {
        const res = await getDashboardStats(this.selectedRange)
        this.stats = res.data || {}
      } catch (err) {
        this.$message.error('获取统计数据失败')
        console.error('Failed to fetch dashboard stats:', err)
      } finally {
        this.loading = false
      }
    },
    async fetchRequestStats() {
      this.statsLoading = true
      try {
        const res = await getRequestStats(this.selectedRange)
        this.requestStats = res.data || []
        this.updateRequestChart()
      } catch (err) {
        console.error('Failed to fetch request stats:', err)
      } finally {
        this.statsLoading = false
      }
    },
    async refreshAll() {
      await Promise.all([this.fetchDashboardStats(), this.fetchRequestStats()])
    },
    handleRangeChange(event) {
      const nextRange = event && event.target ? event.target.value : event
      if (!nextRange || nextRange === this.selectedRange) {
        return
      }
      this.selectedRange = nextRange
      this.refreshAll()
    },
    toggleAutoRefresh(checked) {
      if (checked) {
        this.refreshTimer = setInterval(() => {
          this.refreshAll()
        }, 30000)
        this.$message.success('已开启自动刷新（30秒）')
      } else {
        if (this.refreshTimer) {
          clearInterval(this.refreshTimer)
          this.refreshTimer = null
        }
        this.$message.info('已关闭自动刷新')
      }
    },
    initCharts() {
      import('echarts').then(echarts => {
        if (this.$refs.requestChart && !this.requestChart) {
          this.requestChart = echarts.init(this.$refs.requestChart)
        }

        this.updateRequestChart()

        if (!this.resizeHandler) {
          this.resizeHandler = () => {
            const previous = this.isMobile
            this.updateViewport()
            if (previous !== this.isMobile) {
              this.updateRequestChart()
            }
            this.requestChart && this.requestChart.resize()
          }
          window.addEventListener('resize', this.resizeHandler)
        }
      })
    },
    updateRequestChart() {
      if (!this.requestChart) {
        return
      }

      const labels = this.requestStats.map(item => item.label || item.date)
      const requests = this.requestStats.map(item => Number(item.total_requests || 0))
      const tokens = this.requestStats.map(item => Number(item.total_tokens || 0))
      const costs = this.requestStats.map(item => Number(item.total_cost || 0))

      this.requestChart.setOption({
        tooltip: {
          trigger: 'axis',
          axisPointer: { type: 'shadow' },
          formatter: params => {
            return params.map(item => {
              const value = item.seriesName === '消耗金额'
                ? this.formatUsd(item.value)
                : this.formatNumber(item.value)
              return `${item.marker}${item.seriesName}：${value}`
            }).join('<br/>')
          }
        },
        legend: {
          top: 0,
          left: this.isMobile ? 0 : 'center',
          itemWidth: this.isMobile ? 12 : 25,
          itemHeight: this.isMobile ? 8 : 14,
          textStyle: {
            fontSize: this.isMobile ? 11 : 12
          },
          data: ['请求次数', '使用 Token', '消耗金额']
        },
        grid: {
          left: this.isMobile ? 4 : 84,
          right: this.isMobile ? 8 : 176,
          bottom: this.isMobile ? 36 : '3%',
          top: this.isMobile ? 64 : 48,
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: labels,
          axisLine: { lineStyle: { color: 'rgba(60, 60, 67, 0.16)' } },
          axisTick: { alignWithLabel: true },
          axisLabel: {
            color: '#6e6e73',
            interval: this.isMobile ? 'auto' : 0,
            rotate: this.isMobile ? 35 : (this.selectedRange === '30d' ? 35 : 0)
          }
        },
        yAxis: [
          {
            type: 'value',
            name: this.isMobile ? '' : '请求次数',
            position: 'left',
            nameTextStyle: { color: '#007aff' },
            axisLine: { show: false },
            splitLine: { lineStyle: { color: 'rgba(60, 60, 67, 0.08)' } },
            axisLabel: {
              show: !this.isMobile,
              color: '#007aff',
              formatter: value => this.formatNumber(value)
            }
          },
          {
            type: 'value',
            name: this.isMobile ? '' : 'Token',
            position: 'right',
            nameTextStyle: { color: '#248a3d' },
            axisLine: { show: false },
            splitLine: { show: false },
            axisLabel: {
              show: !this.isMobile,
              color: '#248a3d',
              formatter: value => this.formatNumber(value)
            }
          },
          {
            type: 'value',
            name: this.isMobile ? '' : 'USD',
            position: 'right',
            offset: 104,
            nameTextStyle: { color: '#c96a00' },
            axisLine: { show: false },
            splitLine: { show: false },
            axisLabel: {
              show: !this.isMobile,
              color: '#c96a00',
              formatter: value => `$${Number(value || 0).toFixed(4)}`
            }
          }
        ],
        series: [
          {
            name: '请求次数',
            type: 'bar',
            yAxisIndex: 0,
            barMaxWidth: 24,
            data: requests,
            itemStyle: { color: '#007aff', borderRadius: [6, 6, 0, 0] }
          },
          {
            name: '使用 Token',
            type: 'bar',
            yAxisIndex: 1,
            barMaxWidth: 24,
            data: tokens,
            itemStyle: { color: '#34c759', borderRadius: [6, 6, 0, 0] }
          },
          {
            name: '消耗金额',
            type: 'bar',
            yAxisIndex: 2,
            barMaxWidth: 24,
            data: costs,
            itemStyle: { color: '#ff9500', borderRadius: [6, 6, 0, 0] }
          }
        ]
      })
    }
  }
}
</script>

<style lang="less" scoped>
.dashboard-page {
  padding: 0;
  background: transparent;

  .dashboard-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px 12px;
    margin-bottom: 16px;
    padding: 16px 20px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border-radius: 18px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .page-title {
      margin: 0;
      font-size: 22px;
      font-weight: 700;
      letter-spacing: -0.025em;
      color: var(--ios-label-primary, #1c1c1e);
      line-height: 1.25;
      display: flex;
      align-items: center;

      .title-icon {
        margin-right: 10px;
        color: var(--ios-blue, #007aff);
        font-size: 22px;
      }
    }

    .header-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px 12px;
      align-items: center;
    }
  }

  .stat-row {
    display: flex;
    flex-wrap: wrap;
    margin-bottom: 0;

    .stat-col {
      margin-bottom: 16px;
      display: flex;
    }

    .stat-card-wrapper {
      width: 100%;
      display: flex;
    }

    .stat-card {
      width: 100%;
      min-height: 120px;
      border-radius: 18px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      transition: transform 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;
      cursor: pointer;

      /deep/ .ant-card-body {
        height: 100%;
        padding: 18px 20px;
        display: flex;
        align-items: center;
      }

      &:hover {
        background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
        box-shadow: var(--card-hover-shadow), var(--ios-specular-top);
        transform: translateY(-2px);
      }

      .stat-card-content {
        width: 100%;
        display: flex;
        align-items: center;
        gap: 14px;
        min-width: 0;

        .stat-icon {
          width: 48px;
          height: 48px;
          border-radius: 14px;
          flex-shrink: 0;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 22px;
          background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
          color: var(--ios-blue, #007aff);
        }

        .stat-info {
          flex: 1;
          min-width: 0;

          .stat-title {
            color: var(--ios-label-tertiary, #6e6e73);
            font-size: 13px;
            font-weight: 500;
            margin-bottom: 4px;
            line-height: 1.3;
          }

          .stat-value {
            color: var(--ios-label-primary, #1c1c1e);
            font-size: 28px;
            font-weight: 700;
            letter-spacing: -0.02em;
            line-height: 1.2;
            margin-bottom: 4px;
            font-family: var(--ios-font-sans);
            font-variant-numeric: tabular-nums;
            overflow-wrap: anywhere;

            &.amount-value {
              color: var(--ios-orange, #c96a00);
              font-size: 22px;
              font-family: var(--ios-font-mono);
            }
          }

          .stat-desc {
            color: var(--ios-label-quaternary, #8e8e93);
            font-size: 12px;
            font-weight: 400;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 4px 8px;
            line-height: 1.4;

            .stat-increment {
              display: inline-flex;
              align-items: center;
              gap: 3px;
              padding: 1px 8px;
              border-radius: 999px;
              background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
              color: var(--ios-green, #248a3d);
              font-size: 11px;
              font-weight: 600;
              font-variant-numeric: tabular-nums;
              white-space: nowrap;
            }
          }
        }
      }

      &.tokens-card .stat-icon {
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
        color: var(--ios-green, #248a3d);
      }

      &.cost-card .stat-icon {
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        color: var(--ios-orange, #c96a00);
      }
    }
  }

  .chart-row,
  .table-row {
    margin-top: 16px;
  }

  .chart-row {
    margin-top: 0;

    .chart-col {
      display: flex;
      align-items: stretch;
      min-width: 0;
    }
  }

  .chart-card,
  .table-card {
    border-radius: 18px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    height: 100%;
    width: 100%;

    /deep/ .ant-card-head {
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      padding: 0 20px;
      min-height: 58px;
      display: flex;
      align-items: center;

      .ant-card-head-wrapper {
        width: 100%;
        flex-wrap: wrap;
        gap: 10px 12px;
      }

      .ant-card-head-title {
        padding: 12px 0;
      }
    }

    /deep/ .ant-card-extra {
      padding: 10px 0;
    }

    /deep/ .ant-card-body {
      padding: 18px 20px;
    }
  }

  .chart-row {
    .chart-card {
      min-height: 416px;

      /deep/ .ant-card-body {
        display: flex;
        flex-direction: column;
      }
    }
  }

  .card-title-block {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .card-title-main {
    font-size: 16px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .card-title-sub {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
    font-weight: 400;
  }

  .chart {
    width: 100%;
    height: 320px;
  }

  .table-card {
    /deep/ .ant-table {
      background: transparent;

      .ant-table-thead > tr > th {
        background: rgba(242, 245, 250, 0.72);
        color: var(--ios-label-tertiary, #6e6e73);
        font-weight: 600;
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }

      .ant-table-tbody > tr > td {
        border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }

      .ant-table-tbody > tr:hover > td {
        background: var(--ios-hover-bg, rgba(118, 118, 128, 0.065)) !important;
      }
    }

    .table-number {
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
    }

    .metric-tag,
    .token-tag,
    .cost-tag,
    .user-tag {
      min-width: 68px;
      text-align: center;
      border-radius: 999px;
      border: none;
      font-weight: 600;
      padding: 2px 10px;
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
    }

    .metric-tag-total {
      color: var(--ios-blue, #007aff);
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    }

    .token-tag {
      min-width: 92px;
    }

    .token-tag-total {
      color: var(--ios-label-primary, #1c1c1e);
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    }

    .cost-tag {
      min-width: 108px;
      color: var(--ios-orange, #c96a00);
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
    }

    .user-tag-active {
      color: var(--ios-indigo, #5856d6);
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
    }

    .user-tag-new {
      color: var(--ios-green, #248a3d);
      background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
    }
  }

  .mobile-stats-list {
    display: none;
  }
}

@media (max-width: 1199px) {
  .dashboard-page {
    .chart {
      height: 300px;
    }
  }
}

@media (max-width: 767px) {
  .dashboard-page {
    padding: 0;

    .dashboard-header {
      margin-bottom: 14px;
      padding: 14px;
      border-radius: 16px;

      .page-title {
        font-size: 20px;

        .title-icon {
          margin-right: 8px;
          font-size: 20px;
        }
      }

      .header-actions {
        width: 100%;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;

        .refresh-btn {
          flex: 1 1 140px;
        }
      }
    }

    .stat-row {
      margin-bottom: 2px;

      .stat-col {
        margin-bottom: 12px;
      }

      .stat-card {
        min-height: 92px;
        border-radius: 16px;

        &:hover {
          transform: none;
        }

        /deep/ .ant-card-body {
          padding: 14px;
        }

        .stat-card-content {
          align-items: center;
          flex-direction: row;
          gap: 12px;
        }

        .stat-icon {
          width: 42px;
          height: 42px;
          border-radius: 12px;
          font-size: 19px;
        }

        .stat-info {
          .stat-title {
            margin-bottom: 2px;
            font-size: 12.5px;
          }

          .stat-value {
            margin-bottom: 3px;
            font-size: 24px;

            &.amount-value {
              font-size: 19px;
            }
          }

          .stat-desc {
            font-size: 11.5px;
            gap: 4px 6px;
          }
        }
      }
    }

    .chart-card,
    .table-card {
      border-radius: 16px;

      /deep/ .ant-card-head {
        min-height: auto;
        padding: 12px 14px;
        align-items: flex-start;
      }

      /deep/ .ant-card-head-wrapper {
        flex-direction: column;
        align-items: flex-start;
        gap: 10px;
        width: 100%;
      }

      /deep/ .ant-card-head-title {
        padding: 0;
      }

      /deep/ .ant-card-extra {
        width: 100%;
        padding: 0;
        margin-left: 0;

        .ant-radio-group {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          width: 100%;

          .ant-radio-button-wrapper {
            padding: 0 6px;
            text-align: center;
          }
        }
      }

      /deep/ .ant-card-body {
        padding: 14px;
      }
    }

    .table-row {
      margin-top: 14px;
    }

    .chart-row .chart-card {
      min-height: 332px;
    }

    .chart {
      height: 260px;
    }

    .card-title-main {
      font-size: 15px;
    }

    .card-title-sub {
      font-size: 11.5px;
    }

    .mobile-stats-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .mobile-stat-row {
      padding: 12px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      border-radius: 12px;
    }

    .mobile-stat-date {
      margin-bottom: 10px;
    }

    .mobile-stat-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }

    .mobile-stat-item {
      display: flex;
      flex-direction: column;
      gap: 3px;
      min-width: 0;

      &.full {
        grid-column: 1 / -1;
        padding-top: 8px;
        border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
      }
    }

    .mobile-stat-label {
      color: var(--ios-label-tertiary, #6e6e73);
      font-size: 12px;
    }

    .mobile-stat-value {
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 14px;
      font-weight: 600;
      overflow-wrap: anywhere;

      &.total {
        color: var(--ios-blue, #007aff);
      }

      &.active-user {
        color: var(--ios-indigo, #5856d6);
      }

      &.new-user {
        color: var(--ios-green, #248a3d);
      }

      &.token {
        color: var(--ios-label-primary, #1c1c1e);
      }

      &.cost {
        color: var(--ios-orange, #c96a00);
      }
    }

    .mobile-empty {
      padding: 36px 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      text-align: center;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      border-radius: 12px;
    }
  }
}

@media (max-width: 380px) {
  .dashboard-page {
    .stat-row .stat-card {
      .stat-info .stat-value {
        font-size: 22px;

        &.amount-value {
          font-size: 17px;
        }
      }
    }
  }
}
</style>
