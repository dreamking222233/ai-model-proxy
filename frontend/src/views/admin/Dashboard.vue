<template>
  <div class="dashboard-page">
    <!-- Signature Carbon-Sapphire Admin Hero Header -->
    <div class="tech-carbon-card dashboard-hero">
      <div class="hero-left">
        <div class="hero-status-row">
          <span class="hero-live-pill">
            <i class="live-dot"></i>
            实时监控
          </span>
          <span class="hero-range-pill">统计口径：{{ currentRangeLabel }}</span>
        </div>
        <h2 class="page-title">系统概览</h2>
        <p class="page-subtitle">实时聚合平台请求量、活跃用户、Token 吞吐与计费流水。</p>
      </div>
      <div class="header-actions">
        <label class="auto-refresh-pill">
          <span>30s 自动刷新</span>
          <a-switch
            v-model="autoRefresh"
            size="small"
            @change="toggleAutoRefresh"
          />
        </label>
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
      <!-- Clean Typographic KPI Grid -->
      <div class="kpi-grid">
        <div
          v-for="card in statCards"
          :key="card.title"
          class="kpi-tile"
          :class="card.class"
          @click="card.onClick"
        >
          <div class="kpi-tile-head">
            <span class="kpi-tile-title">{{ card.title }}</span>
            <span class="kpi-tile-icon">
              <a-icon :type="card.icon" />
            </span>
          </div>
          <div v-if="card.format === 'usd'" class="kpi-tile-value amount-value">
            {{ formatUsd(card.value) }}
          </div>
          <div v-else class="kpi-tile-value">
            <count-to :start-val="0" :end-val="card.value" :duration="900" separator="," />
          </div>
          <div class="kpi-tile-foot">
            <span class="kpi-tile-desc">{{ card.desc }}</span>
            <span v-if="card.todayIncrement !== undefined" class="stat-increment">
              <a-icon type="rise" />
              今日 +{{ formatNumber(card.todayIncrement) }}
            </span>
          </div>
        </div>
      </div>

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
          class: 'users-card',
          desc: '当前注册用户',
          todayIncrement: this.stats.today_new_users || 0,
          onClick: () => this.$router.push('/admin/users')
        },
        {
          title: '今日活跃用户',
          value: this.stats.today_active_users || 0,
          icon: 'usergroup-add',
          class: 'active-users-card',
          desc: '今日至少使用一次',
          onClick: () => this.$router.push('/admin/logs')
        },
        {
          title: '模型总数',
          value: this.stats.model_total || 0,
          icon: 'appstore',
          class: 'models-card',
          desc: '当前已配置模型',
          onClick: () => this.$router.push('/admin/models')
        },
        {
          title: '今日请求次数',
          value: this.stats.today_requests || 0,
          icon: 'thunderbolt',
          class: 'requests-card',
          desc: '今日累计调用',
          onClick: () => this.$router.push('/admin/logs')
        },
        {
          title: '今日使用 Token',
          value: this.stats.today_tokens || 0,
          icon: 'code',
          class: 'tokens-card',
          desc: '今日累计 Token',
          onClick: () => this.$router.push('/admin/logs')
        },
        {
          title: '今日使用金额',
          value: this.stats.today_cost || 0,
          icon: 'dollar',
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
          itemWidth: this.isMobile ? 12 : 18,
          itemHeight: this.isMobile ? 8 : 10,
          textStyle: {
            fontSize: this.isMobile ? 11 : 12,
            color: '#64748B'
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
          axisLine: { lineStyle: { color: 'rgba(100, 116, 139, 0.22)' } },
          axisTick: { alignWithLabel: true },
          axisLabel: {
            color: '#64748B',
            interval: this.isMobile ? 'auto' : 0,
            rotate: this.isMobile ? 35 : (this.selectedRange === '30d' ? 35 : 0)
          }
        },
        yAxis: [
          {
            type: 'value',
            name: this.isMobile ? '' : '请求次数',
            position: 'left',
            nameTextStyle: { color: '#0071E3' },
            axisLine: { show: false },
            splitLine: { lineStyle: { color: 'rgba(100, 116, 139, 0.12)' } },
            axisLabel: {
              show: !this.isMobile,
              color: '#0071E3',
              formatter: value => this.formatNumber(value)
            }
          },
          {
            type: 'value',
            name: this.isMobile ? '' : 'Token',
            position: 'right',
            nameTextStyle: { color: '#059669' },
            axisLine: { show: false },
            splitLine: { show: false },
            axisLabel: {
              show: !this.isMobile,
              color: '#059669',
              formatter: value => this.formatNumber(value)
            }
          },
          {
            type: 'value',
            name: this.isMobile ? '' : 'USD',
            position: 'right',
            offset: 104,
            nameTextStyle: { color: '#D97706' },
            axisLine: { show: false },
            splitLine: { show: false },
            axisLabel: {
              show: !this.isMobile,
              color: '#D97706',
              formatter: value => `$${Number(value || 0).toFixed(4)}`
            }
          }
        ],
        series: [
          {
            name: '请求次数',
            type: 'bar',
            yAxisIndex: 0,
            barMaxWidth: 22,
            data: requests,
            itemStyle: { color: '#0071E3', borderRadius: [5, 5, 0, 0] }
          },
          {
            name: '使用 Token',
            type: 'bar',
            yAxisIndex: 1,
            barMaxWidth: 22,
            data: tokens,
            itemStyle: { color: '#10B981', borderRadius: [5, 5, 0, 0] }
          },
          {
            name: '消耗金额',
            type: 'bar',
            yAxisIndex: 2,
            barMaxWidth: 22,
            data: costs,
            itemStyle: { color: '#F59E0B', borderRadius: [5, 5, 0, 0] }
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
  max-width: 1360px;
  margin: 0 auto;
  background: transparent;

  /* ===== Carbon-Sapphire Admin Hero ===== */
  .dashboard-hero {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px 20px;
    margin-bottom: 16px;
    padding: 20px 24px;

    .hero-left {
      min-width: 0;
    }

    .hero-status-row {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 8px;
    }

    .hero-live-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 2px 10px;
      border-radius: 999px;
      background: rgba(16, 185, 129, 0.16);
      border: 1px solid rgba(16, 185, 129, 0.28);
      color: #6EE7B7;
      font-size: 11.5px;
      font-weight: 600;
      white-space: nowrap;

      .live-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #10B981;
      }
    }

    .hero-range-pill {
      padding: 2px 10px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.10);
      color: rgba(226, 232, 240, 0.88);
      font-size: 11.5px;
      font-weight: 500;
      white-space: nowrap;
    }

    .page-title {
      margin: 0 0 4px;
      font-size: 22px;
      font-weight: 700;
      letter-spacing: -0.025em;
      color: #F8FAFC;
      line-height: 1.25;
    }

    .page-subtitle {
      margin: 0;
      font-size: 13px;
      color: rgba(203, 213, 225, 0.78);
    }

    .header-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      flex-shrink: 0;
    }

    .auto-refresh-pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      height: 34px;
      padding: 0 12px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: #E2E8F0;
      font-size: 12.5px;
      font-weight: 500;
      white-space: nowrap;
      cursor: pointer;
    }
  }

  /* ===== Clean Typographic 6-KPI Grid ===== */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 16px;
  }

  .kpi-tile {
    background: var(--ios-card-bg);
    border: 1px solid var(--ios-glass-rim);
    border-radius: var(--ios-radius-card);
    padding: 18px 20px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 8px;
    min-width: 0;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.14s ease;

    &:hover {
      border-color: rgba(0, 113, 227, 0.34);
      box-shadow: var(--card-hover-shadow);
      transform: translateY(-1px);

      .kpi-tile-icon {
        background: var(--ios-blue-tint);
        color: var(--ios-blue);
      }
    }

    &.tokens-card:hover .kpi-tile-icon {
      background: var(--ios-green-tint);
      color: var(--ios-green);
    }

    &.cost-card:hover .kpi-tile-icon {
      background: var(--ios-orange-tint);
      color: var(--ios-orange);
    }
  }

  .kpi-tile-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .kpi-tile-title {
    font-size: 13px;
    font-weight: 500;
    color: var(--ios-label-tertiary);
  }

  .kpi-tile-icon {
    width: 30px;
    height: 30px;
    border-radius: 8px;
    background: var(--ios-recessed-bg);
    color: var(--ios-label-secondary);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    flex-shrink: 0;
    transition: background-color 0.15s ease, color 0.15s ease;
  }

  .kpi-tile-value {
    font-size: 26px;
    font-weight: 700;
    color: var(--ios-label-primary);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.025em;
    line-height: 1.2;
    overflow-wrap: anywhere;

    &.amount-value {
      color: var(--ios-orange);
      font-size: 23px;
    }
  }

  .kpi-tile-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 6px;
    font-size: 12px;
    color: var(--ios-label-quaternary);

    .stat-increment {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      padding: 1px 8px;
      border-radius: 999px;
      background: var(--ios-green-tint);
      color: var(--ios-green);
      font-size: 11px;
      font-weight: 600;
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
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
    border-radius: var(--ios-radius-card);
    border: 1px solid var(--ios-glass-rim);
    background: var(--ios-card-bg);
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    height: 100%;
    width: 100%;

    /deep/ .ant-card-head {
      border-bottom: 1px solid var(--ios-hairline);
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
    font-size: 15.5px;
    font-weight: 600;
    color: var(--ios-label-primary);
  }

  .card-title-sub {
    font-size: 12px;
    color: var(--ios-label-tertiary);
    font-weight: 400;
  }

  .chart {
    width: 100%;
    height: 320px;
  }

  .table-card {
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
      color: var(--ios-blue);
      background: var(--ios-blue-tint);
    }

    .token-tag {
      min-width: 92px;
    }

    .token-tag-total {
      color: var(--ios-label-primary);
      background: var(--ios-recessed-bg);
    }

    .cost-tag {
      min-width: 108px;
      color: var(--ios-orange);
      background: var(--ios-orange-tint);
    }

    .user-tag-active {
      color: var(--ios-indigo);
      background: var(--ios-indigo-tint);
    }

    .user-tag-new {
      color: var(--ios-green);
      background: var(--ios-green-tint);
    }
  }

  .mobile-stats-list {
    display: none;
  }
}

@media (max-width: 1199px) {
  .dashboard-page {
    .kpi-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .chart {
      height: 300px;
    }
  }
}

@media (max-width: 767px) {
  .dashboard-page {
    .dashboard-hero {
      padding: 16px;
      margin-bottom: 14px;

      .page-title {
        font-size: 20px;
      }

      .header-actions {
        width: 100%;
        justify-content: space-between;
      }
    }

    .kpi-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }

    .kpi-tile {
      padding: 14px;

      .kpi-tile-value {
        font-size: 20px;

        &.amount-value {
          font-size: 17px;
        }
      }
    }

    .chart-card,
    .table-card {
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

    .mobile-stats-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .mobile-stat-row {
      padding: 12px;
      background: var(--ios-recessed-bg);
      border: 1px solid var(--ios-hairline);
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
        border-top: 1px solid var(--ios-hairline);
      }
    }

    .mobile-stat-label {
      color: var(--ios-label-tertiary);
      font-size: 12px;
    }

    .mobile-stat-value {
      font-family: var(--ios-font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 14px;
      font-weight: 600;
      overflow-wrap: anywhere;

      &.total {
        color: var(--ios-blue);
      }

      &.active-user {
        color: var(--ios-indigo);
      }

      &.new-user {
        color: var(--ios-green);
      }

      &.token {
        color: var(--ios-label-primary);
      }

      &.cost {
        color: var(--ios-orange);
      }
    }

    .mobile-empty {
      padding: 36px 12px;
      color: var(--ios-label-tertiary);
      text-align: center;
      background: var(--ios-recessed-bg);
      border-radius: 12px;
    }
  }
}
</style>
