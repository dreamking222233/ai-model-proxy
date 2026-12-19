<template>
  <div class="usage-stats-page" :class="{ 'is-embedded': embedded }">
    <div class="page-container">
      <!-- 独立页头（仅非嵌入模式展示） -->
      <section v-if="!embedded" class="page-header-section">
        <div class="header-glass">
          <div class="header-left">
            <div class="header-badge">DATA ANALYTICS</div>
            <h1 class="page-title">用量统计分析</h1>
            <p class="page-desc">深度可视化您的模型调用轨迹，实时掌握消费趋势与资源分布。</p>
          </div>
          <div class="header-right">
            <a-radio-group v-model="days" button-style="solid" class="premium-radio-group" @change="fetchStats">
              <a-radio-button :value="1">今日</a-radio-button>
              <a-radio-button :value="7">近 7 天</a-radio-button>
              <a-radio-button :value="30">近 30 天</a-radio-button>
            </a-radio-group>
          </div>
        </div>
      </section>

      <!-- 嵌入模式精简时间范围切换栏 -->
      <div v-else class="embedded-stats-bar">
        <span class="embedded-stats-hint">按统计周期查看模型请求占比、Token 消耗与增长趋势</span>
        <a-radio-group v-model="days" button-style="solid" class="premium-radio-group" @change="fetchStats">
          <a-radio-button :value="1">今日</a-radio-button>
          <a-radio-button :value="7">近 7 天</a-radio-button>
          <a-radio-button :value="30">近 30 天</a-radio-button>
        </a-radio-group>
      </div>

      <a-spin :spinning="loading">
        <!-- Summary Dashboard -->
        <div class="stats-dashboard-grid">
          <div
            v-for="card in summaryCards"
            :key="card.title"
            class="stat-mini-card"
          >
            <div class="stat-mini-inner">
              <div class="stat-mini-icon" :style="{ background: card.iconBg, color: card.iconColor }">
                <a-icon :type="card.icon" />
              </div>
              <div class="stat-mini-info">
                <div class="stat-mini-label">{{ card.title }}</div>
                <div class="stat-mini-value">
                  <span v-if="card.prefix" class="prefix">{{ card.prefix }}</span>
                  <count-to
                    :start-val="0"
                    :end-val="card.value"
                    :duration="countDuration"
                    :decimals="card.decimals || 0"
                    class="val"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Charts Dashboard -->
        <div class="charts-layout-row">
          <!-- Pie: Distribution -->
          <div class="chart-glass-card distribution-card">
            <div class="chart-header">
              <div class="chart-header-left">
                <h3 class="chart-title"><a-icon type="pie-chart" /> 请求分布</h3>
                <p class="chart-subtitle">实时统计各模型的请求占比</p>
              </div>
              <div v-if="byModel.length > 5" class="chart-header-actions">
                <a-radio-group v-model="pieMode" size="small" button-style="solid" class="chart-switch-radio" @change="renderPieChart">
                  <a-radio-button value="top5">Top 5</a-radio-button>
                  <a-radio-button value="all">全部 ({{ byModel.length }})</a-radio-button>
                </a-radio-group>
              </div>
            </div>
            <div class="chart-wrapper">
              <div ref="pieChart" class="chart-instance"></div>
              <div v-if="byModel.length === 0" class="chart-empty-state">
                <a-empty description="暂无分布数据" />
              </div>
            </div>
          </div>

          <!-- Bar: Token Usage -->
          <div class="chart-glass-card tokens-card">
            <div class="chart-header">
              <div class="chart-header-left">
                <h3 class="chart-title"><a-icon type="bar-chart" /> Token 资源消耗</h3>
                <p class="chart-subtitle">输入与输出 Token 的对比构成</p>
              </div>
              <div v-if="byModel.length > 8" class="chart-header-actions">
                <a-radio-group v-model="barMode" size="small" button-style="solid" class="chart-switch-radio" @change="renderBarChart">
                  <a-radio-button value="top8">Top 8</a-radio-button>
                  <a-radio-button value="all">全部 ({{ byModel.length }})</a-radio-button>
                </a-radio-group>
              </div>
            </div>
            <div class="chart-wrapper">
              <div ref="barChart" class="chart-instance"></div>
              <div v-if="byModel.length === 0" class="chart-empty-state">
                <a-empty description="暂无用量明细" />
              </div>
            </div>
          </div>
        </div>

        <!-- Trend Chart: Full Width -->
        <div v-show="days > 1" class="chart-glass-card trend-full-card">
          <div class="chart-header">
            <div class="chart-header-left">
              <h3 class="chart-title"><a-icon type="line-chart" /> 周期性增长趋势</h3>
              <p class="chart-subtitle">多维度展示请求量与 Token 的时序演变</p>
            </div>
          </div>
          <div class="chart-wrapper">
            <div ref="trendChart" class="chart-instance trend-instance"></div>
            <div v-if="dailyTrend.length === 0" class="chart-empty-state">
              <a-empty description="暂无趋势数据" />
            </div>
          </div>
        </div>

        <!-- Details Table -->
        <div class="table-glass-section">
          <div class="section-header">
            <h3 class="section-title">模型明细看板 <span>DETAILED VIEW</span></h3>
          </div>
          <div class="table-container-glass">
            <a-table
              :columns="columns"
              :data-source="byModel"
              :pagination="byModel.length > 10 ? pagination : false"
              :scroll="{ x: 820 }"
              row-key="model_name"
              size="middle"
              class="premium-table"
            >
              <template slot="model_name" slot-scope="text">
                <div class="model-cell">
                  <span class="model-dot"></span>
                  <span class="model-text">{{ text }}</span>
                </div>
              </template>
              <template slot="request_count" slot-scope="text">
                <span class="num-text">{{ formatNumber(text) }}</span>
              </template>
              <template slot="success_rate" slot-scope="text, record">
                <div class="rate-box">
                  <a-progress
                    :percent="record.request_count > 0 ? Math.round(record.success_count / record.request_count * 100) : 0"
                    size="small"
                    :stroke-color="getRateColor(record)"
                    status="active"
                  />
                </div>
              </template>
              <template slot="token_usage" slot-scope="text, record">
                <div class="token-viz-cell">
                  <div class="token-bar-stacked">
                    <div class="segment input" :style="{ width: getTokenPercent(record.input_tokens, record.total_tokens) }"></div>
                    <div class="segment output" :style="{ width: getTokenPercent(record.output_tokens, record.total_tokens) }"></div>
                  </div>
                  <div class="token-labels">
                    <span class="label-item">输入 <span class="val">{{ formatNumberShort(record.input_tokens || 0) }}</span></span>
                    <span class="label-item">输出 <span class="val">{{ formatNumberShort(record.output_tokens || 0) }}</span></span>
                    <span class="label-item total">合计 <span class="val">{{ formatNumberShort(record.total_tokens || 0) }}</span></span>
                  </div>
                </div>
              </template>
            </a-table>
          </div>
        </div>
      </a-spin>
    </div>
  </div>
</template>

<script>
import { getModelUsageStats } from '@/api/user'
import CountTo from 'vue-count-to'
import * as echarts from 'echarts/core'
import { PieChart, BarChart, LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  GraphicComponent,
  DataZoomComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([
  PieChart, BarChart, LineChart,
  TitleComponent, TooltipComponent, LegendComponent, GridComponent, GraphicComponent, DataZoomComponent,
  CanvasRenderer
])

// iOS 清爽蓝色与克制语义调色板
const VIZ_COLORS = [
  '#007aff', '#34c759', '#5856d6', '#ff9500', '#32ade6',
  '#af52de', '#ff3b30', '#00c7be', '#5ac8fa', '#ffcc00',
  '#30b0c7', '#248a3d', '#0055d4', '#c96a00', '#8e8e93', '#a2845e'
]
const OTHERS_COLOR = '#aeaeb2'

export default {
  name: 'UsageStats',
  components: { CountTo },
  props: {
    embedded: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      loading: false,
      days: 7,
      byModel: [],
      dailyTrend: [],
      pieMode: 'top5', // 'top5' 聚合前5与其它, 'all' 全部
      barMode: 'top8', // 'top8' 前8模型, 'all' 全部
      summary: {
        total_requests: 0,
        total_tokens: 0,
        total_success: 0,
        total_failed: 0,
        total_cost: 0
      },
      pagination: {
        pageSize: 10,
        showSizeChanger: true,
        pageSizeOptions: ['10', '20', '50'],
        showTotal: (total) => `共 ${total} 个模型`
      },
      columns: [
        {
          title: '模型名称',
          dataIndex: 'model_name',
          key: 'model_name',
          width: 220,
          scopedSlots: { customRender: 'model_name' },
          sorter: (a, b) => (a.model_name || '').localeCompare(b.model_name || '')
        },
        {
          title: '请求总额',
          dataIndex: 'request_count',
          key: 'request_count',
          width: 120,
          align: 'right',
          scopedSlots: { customRender: 'request_count' },
          sorter: (a, b) => (a.request_count || 0) - (b.request_count || 0),
          defaultSortOrder: 'descend'
        },
        {
          title: '调用成功率',
          key: 'success_rate',
          width: 160,
          scopedSlots: { customRender: 'success_rate' },
          sorter: (a, b) => {
            const rateA = a.request_count > 0 ? a.success_count / a.request_count : 0
            const rateB = b.request_count > 0 ? b.success_count / b.request_count : 0
            return rateA - rateB
          }
        },
        {
          title: 'Token 消耗对账',
          key: 'token_usage',
          width: 320,
          scopedSlots: { customRender: 'token_usage' },
          sorter: (a, b) => (a.total_tokens || 0) - (b.total_tokens || 0)
        }
      ],
      pieInstance: null,
      barInstance: null,
      trendInstance: null,
      resizeTimer: null,
      reduceMotion: false
    }
  },
  computed: {
    summaryCards() {
      return [
        {
          title: '总请求量',
          value: this.summary.total_requests || 0,
          icon: 'thunderbolt',
          iconBg: 'rgba(0, 122, 255, 0.11)',
          iconColor: '#007aff'
        },
        {
          title: '成功会话',
          value: this.summary.total_success || 0,
          icon: 'check-circle',
          iconBg: 'rgba(52, 199, 89, 0.12)',
          iconColor: '#248a3d'
        },
        {
          title: 'Token 消耗',
          value: this.summary.total_tokens || 0,
          icon: 'fire',
          iconBg: 'rgba(88, 86, 214, 0.11)',
          iconColor: '#5856d6'
        },
        {
          title: '费用支出',
          value: this.summary.total_cost || 0,
          decimals: 3,
          prefix: '$',
          icon: 'wallet',
          iconBg: 'rgba(255, 149, 0, 0.12)',
          iconColor: '#c96a00'
        }
      ]
    },
    countDuration() {
      return this.reduceMotion ? 0 : 800
    }
  },
  mounted() {
    this.reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
    this.fetchStats()
    window.addEventListener('resize', this.handleResize)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.handleResize)
    if (this.resizeTimer) {
      clearTimeout(this.resizeTimer)
      this.resizeTimer = null
    }
    this.disposeCharts()
  },
  methods: {
    async fetchStats() {
      this.loading = true
      try {
        const res = await getModelUsageStats({ days: this.days })
        const data = res.data || {}
        this.byModel = data.by_model || []
        this.dailyTrend = data.daily_trend || []
        this.summary = data.summary || this.summary
      } catch (err) {
        this.$message.error('无法同步最新的统计数据数据')
      } finally {
        this.loading = false
        this.$nextTick(() => {
          this.renderAllCharts()
        })
      }
    },
    renderAllCharts() {
      this.renderPieChart()
      this.renderBarChart()
      if (this.days > 1) {
        setTimeout(() => { this.renderTrendChart() }, 100)
      }
    },
    disposeCharts() {
      if (this.pieInstance) this.pieInstance.dispose()
      if (this.barInstance) this.barInstance.dispose()
      if (this.trendInstance) this.trendInstance.dispose()
      this.pieInstance = null
      this.barInstance = null
      this.trendInstance = null
    },
    renderPieChart() {
      if (!this.$refs.pieChart || this.byModel.length === 0) return
      if (!this.pieInstance) this.pieInstance = echarts.init(this.$refs.pieChart)
      
      const isNarrow = window.innerWidth < 1100
      const totalRequests = this.byModel.reduce((sum, item) => sum + (item.request_count || 0), 0)

      // 数据处理：Top 5 + 其他 vs 全部
      let pieData = []
      const sortedModels = [...this.byModel].sort((a, b) => (b.request_count || 0) - (a.request_count || 0))

      if (this.pieMode === 'top5' && sortedModels.length > 5) {
        const top5 = sortedModels.slice(0, 5)
        const others = sortedModels.slice(5)
        const othersCount = others.reduce((sum, item) => sum + (item.request_count || 0), 0)

        pieData = top5.map((m, idx) => ({
          name: m.model_name,
          value: m.request_count,
          itemStyle: { color: VIZ_COLORS[idx % VIZ_COLORS.length] }
        }))

        if (othersCount > 0) {
          pieData.push({
            name: '其他模型',
            value: othersCount,
            itemStyle: { color: OTHERS_COLOR }
          })
        }
      } else {
        pieData = sortedModels.map((m, idx) => ({
          name: m.model_name,
          value: m.request_count,
          itemStyle: { color: VIZ_COLORS[idx % VIZ_COLORS.length] }
        }))
      }

      this.pieInstance.setOption({
        animation: !this.reduceMotion,
        tooltip: {
          trigger: 'item',
          backgroundColor: 'rgba(255, 255, 255, 0.96)',
          borderColor: '#edf2f7',
          borderWidth: 1,
          borderRadius: 8,
          padding: [10, 14],
          textStyle: { color: '#1a1a2e', fontSize: 12 },
          extraCssText: 'box-shadow: 0 8px 24px rgba(0,0,0,0.08);',
          formatter: (params) => {
            const percent = totalRequests > 0 ? ((params.value / totalRequests) * 100).toFixed(1) : 0
            return `
              <div style="font-weight: 700; margin-bottom: 4px; color: #1c1c1e;">${params.name}</div>
              <div style="display:flex; align-items:center; gap: 8px;">
                <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${params.color}"></span>
                <span style="color:#6e6e73">请求量:</span>
                <strong style="color:#007aff">${this.formatNumber(params.value)} 次</strong>
                <span style="color:#8e8e93">(${percent}%)</span>
              </div>
            `
          }
        },
        legend: {
          type: 'scroll',
          orient: isNarrow ? 'horizontal' : 'vertical',
          right: isNarrow ? 'center' : 12,
          left: isNarrow ? 'center' : 'auto',
          bottom: isNarrow ? 0 : 16,
          top: isNarrow ? 'auto' : 20,
          itemWidth: 8,
          itemHeight: 8,
          itemGap: isNarrow ? 8 : 10,
          pageButtonPosition: 'end',
          pageIconSize: 10,
          pageTextStyle: { color: '#8c8c8c', fontSize: 11 },
          textStyle: {
            fontSize: 11,
            color: '#595959',
            rich: {
              name: {
                width: isNarrow ? 80 : 105,
                overflow: 'truncate',
                ellipsis: '...',
                fontSize: 11,
                color: '#4a5568'
              },
              rate: {
                width: 42,
                align: 'right',
                fontSize: 10,
                color: '#8c8c8c',
                fontFamily: 'monospace'
              }
            }
          },
          formatter: (name) => {
            const target = pieData.find(d => d.name === name)
            if (!target || !totalRequests) return name
            const rate = ((target.value / totalRequests) * 100).toFixed(1) + '%'
            return `{name|${name}} {rate|${rate}}`
          }
        },
        graphic: [
          {
            type: 'group',
            left: isNarrow ? '50%' : '30%',
            top: isNarrow ? '36%' : '48%',
            children: [
              {
                type: 'text',
                z: 100,
                left: 'center',
                top: -14,
                style: {
                  text: '总请求量',
                  textAlign: 'center',
                  fill: '#8c8c8c',
                  font: '500 11px sans-serif'
                }
              },
              {
                type: 'text',
                z: 100,
                left: 'center',
                top: 2,
                style: {
                  text: this.formatNumberShort(totalRequests),
                  textAlign: 'center',
                  fill: '#1a1a2e',
                  font: 'bold 16px "MonoLisa", monospace'
                }
              }
            ]
          }
        ],
        series: [{
          type: 'pie',
          radius: isNarrow ? ['40%', '62%'] : ['48%', '72%'],
          center: isNarrow ? ['50%', '36%'] : ['30%', '48%'],
          avoidLabelOverlap: true,
          itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
          label: { show: false },
          emphasis: {
            scale: true,
            scaleSize: 6,
            label: { show: false }
          },
          data: pieData
        }]
      }, true)
    },
    renderBarChart() {
      if (!this.$refs.barChart || this.byModel.length === 0) return
      if (!this.barInstance) this.barInstance = echarts.init(this.$refs.barChart)
      
      // 按 total_tokens 降序排列
      const sortedModels = [...this.byModel].sort((a, b) => (b.total_tokens || 0) - (a.total_tokens || 0))
      const isTop8 = this.barMode === 'top8' && sortedModels.length > 8
      const displayModels = isTop8 ? sortedModels.slice(0, 8) : sortedModels

      // 使用 inverse: true 让消耗最多的模型排在上方（更符合直觉）
      const modelNames = displayModels.map(m => m.model_name)
      const inputTokens = displayModels.map(m => m.input_tokens || 0)
      const outputTokens = displayModels.map(m => m.output_tokens || 0)

      // 当显示全部且模型数量 > 8 时开启 dataZoom 滚动
      const showScroll = !isTop8 && displayModels.length > 8
      const dataZoomConfig = showScroll ? [
        {
          type: 'slider',
          show: true,
          yAxisIndex: 0,
          right: 4,
          width: 8,
          startValue: 0,
          endValue: 7, // 默认聚焦前 8 个，其余平滑滚动
          fillerColor: 'rgba(0, 122, 255, 0.22)',
          borderColor: 'transparent',
          backgroundColor: 'rgba(118, 118, 128, 0.09)',
          showDataShadow: false,
          showDetail: false,
          brushSelect: false,
          handleSize: 12,
          handleStyle: { color: '#007aff', borderColor: '#007aff' }
        },
        {
          type: 'inside',
          yAxisIndex: 0,
          zoomOnMouseWheel: false,
          moveOnMouseMove: true,
          moveOnMouseWheel: true
        }
      ] : []

      this.barInstance.setOption({
        animation: !this.reduceMotion,
        tooltip: {
          trigger: 'axis',
          backgroundColor: 'rgba(255, 255, 255, 0.96)',
          borderColor: '#edf2f7',
          borderWidth: 1,
          borderRadius: 8,
          padding: [10, 14],
          axisPointer: { type: 'shadow', shadowStyle: { color: 'rgba(0, 122, 255, 0.06)' } },
          extraCssText: 'box-shadow: 0 8px 24px rgba(0,0,0,0.08);',
          formatter: (params) => {
            if (!params || !params.length) return ''
            const modelName = params[0].name
            const inputItem = params.find(p => p.seriesName === '输入 Token')
            const outputItem = params.find(p => p.seriesName === '输出 Token')
            const inputVal = inputItem ? Number(inputItem.value) : 0
            const outputVal = outputItem ? Number(outputItem.value) : 0
            const total = inputVal + outputVal
            return `
              <div style="font-weight: 700; margin-bottom: 6px; color: #1c1c1e;">${modelName}</div>
              <div style="display:flex; justify-content:space-between; gap:16px; font-size:12px; margin-bottom:3px;">
                <span style="color:#007aff">● 输入 Token</span>
                <strong>${this.formatNumber(inputVal)}</strong>
              </div>
              <div style="display:flex; justify-content:space-between; gap:16px; font-size:12px; margin-bottom:3px;">
                <span style="color:#34c759">● 输出 Token</span>
                <strong>${this.formatNumber(outputVal)}</strong>
              </div>
              <div style="border-top:1px dashed #e5e5ea; margin-top:4px; padding-top:4px; display:flex; justify-content:space-between; gap:16px; font-size:12px;">
                <span style="color:#6e6e73">合计消耗</span>
                <strong style="color:#1c1c1e">${this.formatNumber(total)}</strong>
              </div>
            `
          }
        },
        legend: {
          data: ['输入 Token', '输出 Token'],
          top: 0,
          right: showScroll ? 24 : 0,
          itemGap: 16,
          itemWidth: 10,
          itemHeight: 10,
          textStyle: { fontSize: 11, color: '#8c8c8c' }
        },
        dataZoom: dataZoomConfig,
        grid: {
          left: 8,
          right: showScroll ? 24 : 20,
          bottom: 10,
          top: 36,
          containLabel: true
        },
        xAxis: {
          type: 'value',
          axisLabel: { color: '#8c8c8c', fontSize: 11, formatter: (v) => this.formatNumberShort(v) },
          splitLine: { lineStyle: { color: '#f1f5f9', type: 'dashed' } }
        },
        yAxis: {
          type: 'category',
          inverse: true, // 消耗最多的排在最上方
          data: modelNames,
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: {
            color: '#475569',
            fontSize: 11,
            interval: 0,
            formatter: (val) => {
              return val.length > 18 ? val.slice(0, 16) + '...' : val
            }
          }
        },
        series: [
          {
            name: '输入 Token',
            type: 'bar',
            stack: 'total',
            data: inputTokens,
            itemStyle: { color: '#007aff' },
            barMaxWidth: 16
          },
          {
            name: '输出 Token',
            type: 'bar',
            stack: 'total',
            data: outputTokens,
            itemStyle: {
              color: '#34c759',
              borderRadius: [0, 4, 4, 0]
            },
            barMaxWidth: 16
          }
        ]
      }, true)
    },
    renderTrendChart() {
      if (!this.$refs.trendChart || this.dailyTrend.length === 0) return
      if (!this.trendInstance) this.trendInstance = echarts.init(this.$refs.trendChart)
      
      const dates = this.dailyTrend.map(d => d.date)
      this.trendInstance.setOption({
        animation: !this.reduceMotion,
        tooltip: {
          trigger: 'axis',
          backgroundColor: 'rgba(255, 255, 255, 0.95)',
        },
        legend: {
          data: ['请求数轨迹', 'Token 用量趋势'],
          top: 0,
          textStyle: { color: '#8c8c8c' }
        },
        grid: { left: 20, right: 20, bottom: 20, top: 50, containLabel: true },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: dates,
          axisLabel: { color: '#8c8c8c' },
          axisLine: { lineStyle: { color: '#f1f5f9' } }
        },
        yAxis: [
          {
            type: 'value',
            name: '请求 (Requests)',
            position: 'left',
            axisLabel: { color: '#8c8c8c' },
            splitLine: { lineStyle: { color: '#f1f5f9' } }
          },
          {
            type: 'value',
            name: '消耗 (Tokens)',
            position: 'right',
            axisLabel: { color: '#8c8c8c', formatter: (v) => this.formatNumberShort(v) },
            splitLine: { show: false }
          }
        ],
        series: [
          {
            name: '请求数轨迹',
            type: 'line',
            smooth: true,
            data: this.dailyTrend.map(d => d.request_count),
            lineStyle: { width: 2.5, color: '#007aff' },
            itemStyle: { color: '#007aff' },
            showSymbol: false,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(0, 122, 255, 0.14)' },
                { offset: 1, color: 'rgba(0, 122, 255, 0)' }
              ])
            }
          },
          {
            name: 'Token 用量趋势',
            type: 'line',
            yAxisIndex: 1,
            smooth: true,
            data: this.dailyTrend.map(d => d.total_tokens),
            lineStyle: { width: 2.5, color: '#ff9500' },
            itemStyle: { color: '#ff9500' },
            showSymbol: false,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(255, 149, 0, 0.12)' },
                { offset: 1, color: 'rgba(255, 149, 0, 0)' }
              ])
            }
          }
        ]
      }, true)
    },
    handleResize() {
      if (this.resizeTimer) clearTimeout(this.resizeTimer)
      this.resizeTimer = setTimeout(() => {
        this.resizeTimer = null
        if (this.pieInstance) {
          this.renderPieChart()
          this.pieInstance.resize()
        }
        if (this.barInstance) this.barInstance.resize()
        if (this.trendInstance) this.trendInstance.resize()
      }, 120)
    },
    getRateColor(record) {
      if (record.request_count === 0) return '#e5e5ea'
      const rate = record.success_count / record.request_count
      if (rate >= 0.95) return '#34c759'
      if (rate >= 0.8) return '#ff9500'
      return '#ff3b30'
    },
    getTokenPercent(part, total) {
      if (!total || !part) return '0%'
      return Math.round((part / total) * 100) + '%'
    },
    formatNumber(n) {
      if (n == null) return '0'
      return Number(n).toLocaleString()
    },
    formatNumberShort(num) {
      if (!num) return '0'
      if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
      if (num >= 1000) return (num / 1000).toFixed(0) + 'K'
      return num.toString()
    }
  }
}
</script>

<style lang="less" scoped>
.usage-stats-page {
  position: relative;
  padding: 0;
  background: transparent;

  .page-container {
    max-width: 1280px;
    margin: 0 auto;
  }

  &.is-embedded {
    .page-container {
      max-width: none;
    }
  }

  .embedded-stats-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px 14px;
    padding: 12px 16px;
    margin-bottom: 16px;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 16px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .embedded-stats-hint {
      font-size: 13px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-weight: 500;
    }
  }

  /* ===== Page Header ===== */
  .page-header-section {
    margin-bottom: 16px;

    .header-glass {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      border-radius: 18px;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      padding: 18px 22px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px 16px;

      .header-left {
        flex: 1;
        min-width: 0;
      }

      .header-badge {
        display: inline-block;
        padding: 2px 9px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
        border-radius: 999px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
      }

      .page-title {
        font-size: 22px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        letter-spacing: -0.025em;
        line-height: 1.25;
        margin: 0 0 4px;
      }

      .page-desc {
        font-size: 13px;
        color: var(--ios-label-tertiary, #6e6e73);
        margin: 0;
      }
    }
  }

  /* iOS 分段控制器日期切换 */
  .premium-radio-group {
    display: inline-flex;
    padding: 3px;
    border-radius: 11px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));

    /deep/ .ant-radio-button-wrapper {
      height: 32px;
      line-height: 32px;
      padding: 0 14px;
      border: none !important;
      border-radius: 8px !important;
      background: transparent;
      color: var(--ios-label-secondary, #48484a);
      font-size: 13px;
      font-weight: 500;
      box-shadow: none !important;

      &::before {
        display: none;
      }

      &:hover {
        color: var(--ios-blue, #007aff);
      }
    }

    /deep/ .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled) {
      background: #ffffff !important;
      color: var(--ios-blue, #007aff) !important;
      font-weight: 600;
      box-shadow: var(--ios-shadow-thumb) !important;
    }
  }

  /* ===== Summary Dashboard ===== */
  .stats-dashboard-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin-bottom: 16px;
  }

  .stat-mini-card {
    min-width: 0;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 16px 18px;

    .stat-mini-inner {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }

    .stat-mini-icon {
      width: 42px;
      height: 42px;
      flex: 0 0 42px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 19px;
    }

    .stat-mini-info {
      flex: 1;
      min-width: 0;
    }

    .stat-mini-label {
      font-size: 12.5px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-weight: 500;
      margin-bottom: 2px;
    }

    .stat-mini-value {
      font-size: 22px;
      font-weight: 700;
      color: var(--ios-label-primary, #1c1c1e);
      letter-spacing: -0.02em;
      line-height: 1.2;
      font-variant-numeric: tabular-nums;
      word-break: break-all;

      .prefix {
        font-size: 15px;
        margin-right: 2px;
        font-weight: 600;
        color: var(--ios-label-tertiary, #6e6e73);
      }
    }
  }

  /* ===== Charts Layout ===== */
  .charts-layout-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.5fr);
    gap: 16px;
    margin-bottom: 16px;
  }

  .chart-glass-card {
    min-width: 0;
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 18px 20px;

    .chart-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      margin-bottom: 14px;
      gap: 8px 12px;

      .chart-header-left {
        flex: 1;
        min-width: 140px;
      }

      .chart-header-actions {
        flex-shrink: 0;
      }
    }

    .chart-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0 0 2px;
      display: flex;
      align-items: center;
      gap: 8px;

      .anticon {
        color: var(--ios-blue, #007aff);
      }
    }

    .chart-subtitle {
      font-size: 12px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin: 0;
    }

    .chart-wrapper {
      height: 300px;
      position: relative;
    }

    .chart-instance {
      height: 100%;
      width: 100%;
    }

    .chart-empty-state {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }

  .trend-full-card {
    margin-bottom: 16px;

    .chart-wrapper {
      height: 320px;
    }
  }

  .chart-switch-radio {
    display: inline-flex;
    padding: 2px;
    border-radius: 9px;
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));

    /deep/ .ant-radio-button-wrapper {
      height: 26px;
      line-height: 26px;
      padding: 0 10px;
      font-size: 12px;
      border: none !important;
      border-radius: 7px !important;
      background: transparent;
      color: var(--ios-label-secondary, #48484a);
      font-weight: 500;
      box-shadow: none !important;

      &::before {
        display: none;
      }

      &:hover {
        color: var(--ios-blue, #007aff);
      }
    }

    /deep/ .ant-radio-button-wrapper-checked:not(.ant-radio-button-wrapper-disabled) {
      background: #ffffff !important;
      color: var(--ios-blue, #007aff) !important;
      font-weight: 600;
      box-shadow: var(--ios-shadow-thumb) !important;
    }
  }

  /* ===== Table Section ===== */
  .table-glass-section {
    .section-header {
      margin-bottom: 12px;

      .section-title {
        margin: 0;
        font-size: 17px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;

        &::before {
          content: '';
          width: 3.5px;
          height: 16px;
          background: var(--ios-blue, #007aff);
          border-radius: 2px;
        }

        span {
          font-size: 11px;
          font-weight: 500;
          color: var(--ios-label-quaternary, #8e8e93);
          font-family: var(--ios-font-mono);
          letter-spacing: 0.05em;
        }
      }
    }

    .table-container-glass {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      border-radius: 18px;
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      padding-bottom: 6px;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;

      /deep/ .ant-pagination {
        margin: 14px 16px 8px;
      }
    }
  }

  .model-cell {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;

    .model-dot {
      width: 7px;
      height: 7px;
      flex: 0 0 7px;
      border-radius: 50%;
      background: var(--ios-blue, #007aff);
    }

    .model-text {
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      font-size: 13.5px;
      word-break: break-all;
    }
  }

  .num-text {
    font-variant-numeric: tabular-nums;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
  }

  .token-viz-cell {
    .token-bar-stacked {
      display: flex;
      height: 6px;
      border-radius: 999px;
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      overflow: hidden;
      margin-bottom: 6px;

      .segment {
        height: 100%;

        &.input {
          background: var(--ios-blue, #007aff);
        }

        &.output {
          background: var(--ios-green-dot, #34c759);
        }
      }
    }

    .token-labels {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 4px 12px;
      font-size: 11.5px;
      color: var(--ios-label-tertiary, #6e6e73);
      font-weight: 500;

      .val {
        color: var(--ios-label-primary, #1c1c1e);
        font-weight: 600;
        font-variant-numeric: tabular-nums;
      }

      .total {
        margin-left: auto;
        color: var(--ios-label-secondary, #48484a);
      }
    }
  }

  @media (max-width: 1100px) {
    .stats-dashboard-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .charts-layout-row {
      grid-template-columns: minmax(0, 1fr);
    }
  }

  @media (max-width: 768px) {
    .embedded-stats-bar {
      flex-direction: column;
      align-items: stretch;
      padding: 12px 14px;
    }

    .page-header-section .header-glass {
      flex-direction: column;
      align-items: stretch;
      padding: 16px;
      border-radius: 16px;
    }

    .header-right {
      width: 100%;
    }

    .premium-radio-group {
      width: 100%;
      display: flex;

      /deep/ .ant-radio-button-wrapper {
        flex: 1;
        text-align: center;
        padding: 0 8px;
      }
    }

    .stats-dashboard-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }

    .stat-mini-card {
      padding: 12px;
      border-radius: 16px;

      .stat-mini-inner {
        gap: 10px;
      }

      .stat-mini-icon {
        width: 34px;
        height: 34px;
        flex-basis: 34px;
        border-radius: 10px;
        font-size: 16px;
      }

      .stat-mini-label {
        font-size: 12px;
      }

      .stat-mini-value {
        font-size: 17px;

        .prefix {
          font-size: 13px;
        }
      }
    }

    .chart-glass-card {
      padding: 14px;
      border-radius: 16px;

      .chart-wrapper {
        height: 280px;
      }
    }

    .trend-full-card .chart-wrapper {
      height: 250px;
    }

    .table-container-glass {
      border-radius: 16px;
    }
  }
}
</style>
