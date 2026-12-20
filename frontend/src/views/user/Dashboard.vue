<template>
  <div class="user-dashboard">
    <div class="page-container">
      <!-- Top Hero: Carbon-Sapphire Main Card + 2x2 Clean Typographic KPI Matrix -->
      <section class="hero-grid">
        <!-- Left: Signature Carbon-Sapphire Balance & Gateway Card -->
        <div class="tech-carbon-card hero-carbon">
          <div class="carbon-top-row">
            <div class="carbon-greeting-meta">
              <span class="carbon-live-pill">
                <i class="live-dot"></i>
                网关在线
              </span>
              <span class="carbon-mode-pill">{{ accountModeTitle }}</span>
              <span class="carbon-mode-pill">API 状态隔离</span>
            </div>
          </div>

          <div class="carbon-title-block">
            <h1 class="carbon-title">欢迎回来，{{ username }}</h1>
            <p class="carbon-sub">统一 OpenAI / Anthropic 兼容协议，实时毫秒级计费与全链路监控。</p>
          </div>

          <div class="carbon-balance-row">
            <div class="carbon-balance-block">
              <div class="carbon-label">可用余额 (USD)</div>
              <div class="carbon-balance-val">
                <span class="currency">$</span>
                <count-to
                  :start-val="0"
                  :end-val="Number(balance.balance || 0)"
                  :duration="countDuration"
                  :decimals="4"
                  separator=","
                  class="amount"
                />
              </div>
            </div>
            <div v-if="userProfile.image_credit_balance != null" class="carbon-credit-block">
              <div class="carbon-label">图片积分</div>
              <div class="carbon-credit-val">{{ formatNumber(userProfile.image_credit_balance || 0) }} <small>积分</small></div>
            </div>
          </div>

          <!-- Base URL 一键复制条 -->
          <div class="carbon-endpoint-bar">
            <span class="endpoint-label">BASE URL</span>
            <code class="endpoint-url">{{ apiBaseUrl }}</code>
            <button type="button" class="endpoint-copy-btn" @click="copyBaseUrl">
              <a-icon type="copy" />
              <span>复制</span>
            </button>
          </div>

          <!-- 快捷操作按钮 -->
          <div class="carbon-actions">
            <button type="button" class="carbon-btn primary" @click="$router.push('/user/api-keys')">
              <a-icon type="key" />
              <span>管理 API 密钥</span>
            </button>
            <button type="button" class="carbon-btn ghost" @click="$router.push('/user/balance')">
              <a-icon type="bar-chart" />
              <span>账单与用量</span>
            </button>
            <button
              v-if="siteConfig.online_recharge_enabled"
              type="button"
              class="carbon-btn ghost"
              @click="$router.push('/user/recharge')"
            >
              <a-icon type="plus-circle" />
              <span>充值额度</span>
            </button>
          </div>
        </div>

        <!-- Right: 2x2 Clean Typographic KPI Matrix -->
        <a-spin :spinning="balanceLoading || usageLoading" class="kpi-spin-wrap">
          <div class="kpi-matrix-card">
            <div class="kpi-cell">
              <div class="kpi-cell-head">
                <span class="kpi-label">今日请求</span>
                <a class="kpi-link" @click="$router.push('/user/balance')">调用明细 →</a>
              </div>
              <div class="kpi-val">
                <count-to
                  :start-val="0"
                  :end-val="Number(usageSummary.todayRequests || 0)"
                  :duration="countDuration"
                  separator=","
                />
                <span class="kpi-unit">次</span>
              </div>
              <div class="kpi-desc">今日已产生的 API 请求总次数</div>
            </div>

            <div class="kpi-cell">
              <div class="kpi-cell-head">
                <span class="kpi-label">累计消耗</span>
                <a class="kpi-link" @click="$router.push('/user/balance?tab=stats')">消耗统计 →</a>
              </div>
              <div class="kpi-val">
                <span class="kpi-prefix">$</span>
                <count-to
                  :start-val="0"
                  :end-val="Number(balance.total_consumed || 0)"
                  :duration="countDuration"
                  :decimals="4"
                  separator=","
                />
              </div>
              <div class="kpi-desc">历史模型调用累计美元消费</div>
            </div>

            <div class="kpi-cell">
              <div class="kpi-cell-head">
                <span class="kpi-label">历史总用量</span>
                <span class="kpi-meta-badge">Tokens</span>
              </div>
              <div class="kpi-val">
                <count-to
                  :start-val="0"
                  :end-val="Number(usageSummary.totalTokens || 0)"
                  :duration="countDuration"
                  separator=","
                />
                <span class="kpi-unit">tok</span>
              </div>
              <div class="kpi-desc">账户自注册以来累计处理 Token 数</div>
            </div>

            <div class="kpi-cell">
              <div class="kpi-cell-head">
                <span class="kpi-label">计费方案</span>
                <a class="kpi-link" @click="$router.push('/user/models')">模型广场 →</a>
              </div>
              <div class="kpi-val kpi-val--text">{{ accountModeTitle }}</div>
              <div class="kpi-desc">{{ accountModeDetail }}</div>
            </div>
          </div>
        </a-spin>
      </section>

      <!-- Quick Entry Row -->
      <section class="section-block">
        <div class="section-header">
          <h2 class="section-title">常用入口</h2>
        </div>
        <div class="quick-links-grid">
          <div
            v-for="link in quickLinks"
            :key="link.title"
            class="quick-entry-card"
            @click="handleQuickLink(link)"
          >
            <div class="qe-icon">
              <a-icon :type="link.icon" />
            </div>
            <div class="qe-body">
              <div class="qe-title">{{ link.title }}</div>
              <div class="qe-desc">{{ link.description }}</div>
            </div>
            <a-icon type="right" class="qe-arrow" />
          </div>

          <div class="quick-entry-card is-highlight" @click="$router.push('/user/models')">
            <div class="qe-icon">
              <a-icon type="appstore" />
            </div>
            <div class="qe-body">
              <div class="qe-title">模型广场</div>
              <div class="qe-desc">浏览可用模型列表、定价与上下文参数。</div>
            </div>
            <a-icon type="right" class="qe-arrow" />
          </div>
        </div>
      </section>

      <!-- Official Support Strip -->
      <section class="section-block">
        <div class="section-header">
          <h2 class="section-title">官方支持</h2>
        </div>
        <div class="contact-glass-card">
          <div class="contact-methods">
            <div class="contact-item" @click="copySupport(siteConfig.support_wechat, '微信号')">
              <div class="c-icon wechat"><a-icon type="wechat" /></div>
              <div class="c-info">
                <div class="c-label">微信充值与客服</div>
                <div class="c-val">{{ siteConfig.support_wechat || '-' }}</div>
              </div>
              <span v-if="siteConfig.support_wechat" class="c-copy-hint">点击复制</span>
            </div>
            <div class="contact-divider"></div>
            <div class="contact-item" @click="copySupport(siteConfig.support_qq, 'QQ 号')">
              <div class="c-icon qq"><a-icon type="qq" /></div>
              <div class="c-info">
                <div class="c-label">QQ 咨询</div>
                <div class="c-val">{{ siteConfig.support_qq || '-' }}</div>
              </div>
              <span v-if="siteConfig.support_qq" class="c-copy-hint">点击复制</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import CountTo from 'vue-count-to'
import { getAnnouncements, getBalance, getUsageLogs, getProfile, getSiteConfig } from '@/api/user'
import { getUser } from '@/utils/auth'
import { formatDate } from '@/utils'
import { isOnboardingActive, shouldStartOnboarding } from '@/utils/onboarding'

export default {
  name: 'UserDashboard',
  components: {
    CountTo
  },
  data() {
    return {
      balanceLoading: false,
      usageLoading: false,
      profileLoading: false,
      balance: {},
      userProfile: {},
      usageSummary: {
        todayRequests: 0,
        totalTokens: 0
      },
      siteConfig: {},
      announcements: [],
      speedTestUrl: 'https://www.tcptest.cn/http/https://api.xiaoleai.team',
      reduceMotion: false
    }
  },
  computed: {
    username() {
      const user = getUser()
      return user ? user.username : '用户'
    },
    apiBaseUrl() {
      if (this.siteConfig && this.siteConfig.api_base_url) {
        return this.siteConfig.api_base_url
      }
      if (typeof window !== 'undefined' && window.location && window.location.origin) {
        return `${window.location.origin}/v1`
      }
      return 'https://api.xiaoleai.team/v1'
    },
    subscriptionStatus() {
      if (!this.userProfile.subscription_expires_at) {
        return { isExpired: true, daysRemaining: 0 }
      }
      const expireDate = new Date(this.userProfile.subscription_expires_at)
      if (Number.isNaN(expireDate.getTime())) {
        return { isExpired: true, daysRemaining: 0 }
      }
      const now = new Date()
      const diffMs = expireDate - now
      const diffDays = Math.ceil(diffMs / (1000 * 60 * 60 * 24))
      return {
        isExpired: diffDays < 0,
        daysRemaining: diffDays > 0 ? diffDays : 0
      }
    },
    countDuration() {
      return this.reduceMotion ? 0 : 700
    },
    quickLinks() {
      return [
        {
          title: '密钥管理',
          description: '创建与管理 API 密钥，保障调用安全。',
          route: '/user/api-keys',
          icon: 'key'
        },
        {
          title: '账单与用量',
          description: '查看实时扣费明细、缓存命中与费用趋势。',
          route: '/user/balance',
          icon: 'bar-chart'
        },
        {
          title: '接口测速',
          description: '检测 API 网关节点访问延迟。',
          externalUrl: this.speedTestUrl,
          icon: 'thunderbolt'
        }
      ]
    },
    quotaCycle() {
      return this.userProfile.subscription_summary && this.userProfile.subscription_summary.current_cycle
        ? this.userProfile.subscription_summary.current_cycle
        : null
    },
    quotaRemainingLabel() {
      if (!this.quotaCycle) return '0'
      if (this.userProfile.subscription_summary && this.userProfile.subscription_summary.quota_metric === 'cost_usd') {
        return `$${Number(this.quotaCycle.remaining_amount || 0).toFixed(2)}`
      }
      return Number(this.quotaCycle.remaining_amount || 0).toLocaleString('zh-CN')
    },
    accountModeTitle() {
      if (this.userProfile.subscription_type === 'unlimited') return '时间套餐'
      if (this.userProfile.subscription_type === 'quota') return '每日限额套餐'
      return '余额模式'
    },
    accountModeDetail() {
      if (this.profileLoading) return '读取中...'
      if (this.userProfile.subscription_type === 'unlimited') {
        if (this.subscriptionStatus.isExpired) return '套餐已过期'
        return `有效期至 ${this.formatDate(this.userProfile.subscription_expires_at)}`
      }
      if (this.userProfile.subscription_type === 'quota') {
        if (!this.quotaCycle) return '每日额度读取中'
        return `今日剩余 ${this.quotaRemainingLabel}`
      }
      return '按实际 Token 用量实时结算'
    }
  },
  created() {
    this.refreshData()
  },
  async mounted() {
    this.reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
    await this.fetchSiteConfig()
    await this.fetchAnnouncements()
    const user = getUser()
    if (!shouldStartOnboarding(user) && !isOnboardingActive()) {
      this.showAnnouncementQueue()
    }
  },
  methods: {
    formatDate,
    formatNumber(n) {
      if (n == null) return '0'
      return Number(n).toLocaleString()
    },
    copyBaseUrl() {
      this.copyText(this.apiBaseUrl, 'Base URL')
    },
    copySupport(val, label) {
      if (!val || val === '-') return
      this.copyText(val, label)
    },
    copyText(text, label) {
      if (!text) return
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text)
          .then(() => this.$message.success(`${label}已复制`))
          .catch(() => this.$message.error('复制失败'))
      }
    },
    openSpeedTest() {
      window.open(this.speedTestUrl, '_blank', 'noopener,noreferrer')
    },
    handleQuickLink(link) {
      if (link.externalUrl) {
        window.open(link.externalUrl, '_blank', 'noopener,noreferrer')
        return
      }
      this.$router.push(link.route)
    },
    refreshData() {
      this.fetchProfile()
      this.fetchBalance()
      this.fetchUsageSummary()
      this.fetchSiteConfig()
    },
    showAnnouncementQueue(startIndex = 0) {
      const popupItems = this.announcements.filter(item => item.popup !== false && item.show_popup !== false && item.content)
      const nextIndex = popupItems.findIndex((item, index) => {
        return index >= startIndex && !sessionStorage.getItem(this.announcementStorageKey(item))
      })
      if (nextIndex < 0) return
      this.showAnnouncementModal(popupItems[nextIndex], () => {
        this.showAnnouncementQueue(nextIndex + 1)
      })
    },
    announcementStorageKey(item) {
      return `announcement-shown:${item.id}`
    },
    showAnnouncementModal(item, onDone) {
      const title = item.title || '平台公告'
      const contentText = item.content || '尊敬的用户，欢迎使用 AI 模型中转平台！'
      const lines = String(contentText).split('\n').filter(Boolean)
      const supportWechat = item.support_wechat || ''
      const supportQq = item.support_qq || ''
      this.$info({
        title,
        width: 600,
        centered: true,
        maskClosable: false,
        content: (h) => {
          return h('div', { class: 'announcement-dialog' }, [
            h('p', { class: 'dialog-intro' }, lines[0] || contentText),
            h('div', { class: 'dialog-box' }, [
              ...lines.slice(1).map((line, index) => h('div', { class: `box-row${index === 1 ? ' highlight' : ''}` }, [
                h('span', { class: `dot${index === 1 ? ' green' : ''}` }),
                h('span', line)
              ]))
            ]),
            supportWechat || supportQq
              ? h('div', { class: 'dialog-contact' }, [
                supportWechat ? h('div', { class: 'contact-pill' }, [
                  h('span', { class: 'icon' }, '微信'),
                  h('span', '微信: '),
                  h('strong', supportWechat)
                ]) : null,
                supportQq ? h('div', { class: 'contact-pill' }, [
                  h('span', { class: 'icon' }, 'QQ'),
                  h('span', 'QQ: '),
                  h('strong', supportQq)
                ]) : null
              ]) : null
          ])
        },
        okText: '好的，去体验',
        onOk: () => {
          sessionStorage.setItem(this.announcementStorageKey(item), 'true')
          if (typeof onDone === 'function') {
            this.$nextTick(onDone)
          }
        }
      })
    },
    async fetchProfile() {
      this.profileLoading = true
      try {
        const res = await getProfile()
        this.userProfile = res.data || {}
        this.usageSummary.totalTokens = this.userProfile.total_tokens || this.userProfile.totalTokens || 0
      } catch (e) {
        console.error('Fetch profile failed:', e)
      } finally {
        this.profileLoading = false
      }
    },
    async fetchSiteConfig() {
      try {
        const res = await getSiteConfig()
        this.siteConfig = res.data || {}
      } catch (e) {
        this.siteConfig = {}
      }
    },
    async fetchAnnouncements() {
      try {
        const res = await getAnnouncements()
        this.announcements = Array.isArray(res.data) ? res.data : []
      } catch (e) {
        this.announcements = []
      }
    },
    async fetchBalance() {
      this.balanceLoading = true
      try {
        const res = await getBalance()
        this.balance = res.data || {}
      } catch (e) {
        console.error('Fetch balance failed:', e)
      } finally {
        this.balanceLoading = false
      }
    },
    async fetchUsageSummary() {
      this.usageLoading = true
      try {
        const today = new Date()
        const dateStr = today.getFullYear() + '-' +
          String(today.getMonth() + 1).padStart(2, '0') + '-' +
          String(today.getDate()).padStart(2, '0')

        const res = await getUsageLogs({ page: 1, page_size: 1, start_date: dateStr })
        const data = res.data || {}
        this.usageSummary.todayRequests = data.total || 0
      } catch (e) {
        console.error('Fetch usage summary failed:', e)
      } finally {
        this.usageLoading = false
      }
    }
  }
}
</script>

<style lang="less" scoped>
.user-dashboard {
  position: relative;
  padding: 0;
  background: transparent;

  .page-container {
    position: relative;
    z-index: 1;
    max-width: 1280px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  /* ===== Hero Grid: Carbon Card + 2x2 Typographic KPI Matrix ===== */
  .hero-grid {
    display: grid;
    grid-template-columns: minmax(340px, 1.15fr) minmax(360px, 1fr);
    gap: 16px;
    align-items: stretch;
  }

  .hero-carbon {
    padding: 22px 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 16px;
  }

  .carbon-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .carbon-greeting-meta {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }

  .carbon-live-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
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
      box-shadow: 0 0 8px rgba(16, 185, 129, 0.8);
    }
  }

  .carbon-mode-pill {
    padding: 3px 10px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.10);
    color: rgba(226, 232, 240, 0.88);
    font-size: 11.5px;
    font-weight: 500;
    white-space: nowrap;
  }

  .carbon-title-block {
    .carbon-title {
      margin: 0 0 4px;
      font-size: 24px;
      font-weight: 700;
      color: #F8FAFC;
      letter-spacing: -0.025em;
      line-height: 1.25;
      word-break: break-word;
    }

    .carbon-sub {
      margin: 0;
      font-size: 13px;
      color: rgba(203, 213, 225, 0.78);
      line-height: 1.5;
    }
  }

  .carbon-balance-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 14px 20px;
    padding: 14px 0 4px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
  }

  .carbon-label {
    font-size: 11.5px;
    color: rgba(148, 163, 184, 0.92);
    font-weight: 500;
    margin-bottom: 4px;
  }

  .carbon-balance-val {
    display: flex;
    align-items: baseline;
    gap: 4px;
    font-variant-numeric: tabular-nums;

    .currency {
      font-size: 18px;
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
    }
  }

  .carbon-credit-block {
    text-align: right;
  }

  .carbon-credit-val {
    font-size: 18px;
    font-weight: 700;
    color: #38BDF8;
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;

    small {
      font-size: 11.5px;
      font-weight: 500;
      color: rgba(148, 163, 184, 0.9);
      font-family: var(--ios-font-sans);
    }
  }

  .carbon-endpoint-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px 8px 12px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.10);
    min-width: 0;

    .endpoint-label {
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.06em;
      color: rgba(148, 163, 184, 0.95);
      font-family: var(--ios-font-mono);
      flex-shrink: 0;
    }

    .endpoint-url {
      flex: 1;
      min-width: 0;
      font-size: 12.5px;
      font-family: var(--ios-font-mono);
      color: #E2E8F0;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .endpoint-copy-btn {
      appearance: none;
      border: 1px solid rgba(255, 255, 255, 0.14);
      background: rgba(255, 255, 255, 0.08);
      color: #F8FAFC;
      height: 26px;
      padding: 0 10px;
      border-radius: 7px;
      font-size: 11.5px;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      cursor: pointer;
      white-space: nowrap;
      flex-shrink: 0;
      transition: background-color 0.15s ease, border-color 0.15s ease;

      &:hover {
        background: rgba(41, 151, 255, 0.28);
        border-color: rgba(41, 151, 255, 0.5);
      }
    }
  }

  .carbon-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .carbon-btn {
    appearance: none;
    height: 36px;
    padding: 0 15px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    white-space: nowrap;
    transition: background-color 0.15s ease, border-color 0.15s ease, transform 0.12s ease;

    &:active {
      transform: scale(0.98);
    }

    &.primary {
      border: 1px solid #0071E3;
      background: #0071E3;
      color: #FFFFFF;
      box-shadow: 0 4px 14px -4px rgba(0, 113, 227, 0.55);

      &:hover {
        background: #1682F0;
        border-color: #1682F0;
      }
    }

    &.ghost {
      border: 1px solid rgba(255, 255, 255, 0.14);
      background: rgba(255, 255, 255, 0.06);
      color: #E2E8F0;

      &:hover {
        background: rgba(255, 255, 255, 0.12);
        color: #FFFFFF;
      }
    }
  }

  /* ===== 2x2 Clean Typographic KPI Matrix ===== */
  .kpi-spin-wrap {
    display: flex;
    flex-direction: column;

    /deep/ .ant-spin-container {
      height: 100%;
      display: flex;
      flex-direction: column;
    }
  }

  .kpi-matrix-card {
    flex: 1;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    background: var(--ios-card-bg);
    border: 1px solid var(--ios-glass-rim);
    border-radius: var(--ios-radius-card);
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    overflow: hidden;
  }

  .kpi-cell {
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
    min-width: 0;
    border-right: 1px solid var(--ios-hairline);
    border-bottom: 1px solid var(--ios-hairline);

    &:nth-child(2n) {
      border-right: none;
    }

    &:nth-last-child(-n+2) {
      border-bottom: none;
    }
  }

  .kpi-cell-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .kpi-label {
    font-size: 12.5px;
    font-weight: 500;
    color: var(--ios-label-tertiary);
    white-space: nowrap;
  }

  .kpi-link {
    font-size: 12px;
    font-weight: 500;
    color: var(--ios-blue);
    white-space: nowrap;

    &:hover {
      color: var(--ios-blue-hover);
      text-decoration: underline;
    }
  }

  .kpi-meta-badge {
    font-size: 10.5px;
    font-weight: 600;
    font-family: var(--ios-font-mono);
    color: var(--ios-label-tertiary);
    background: var(--ios-recessed-bg);
    padding: 1px 7px;
    border-radius: 999px;
  }

  .kpi-val {
    font-size: 24px;
    font-weight: 700;
    color: var(--ios-label-primary);
    font-family: var(--ios-font-mono);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.025em;
    line-height: 1.2;
    word-break: break-all;

    &.kpi-val--text {
      font-family: var(--ios-font-sans);
      font-size: 20px;
      letter-spacing: -0.02em;
    }

    .kpi-prefix {
      font-size: 16px;
      font-weight: 600;
      color: var(--ios-label-secondary);
      margin-right: 1px;
    }

    .kpi-unit {
      font-size: 12px;
      font-weight: 500;
      color: var(--ios-label-quaternary);
      font-family: var(--ios-font-sans);
      margin-left: 4px;
    }
  }

  .kpi-desc {
    font-size: 12px;
    color: var(--ios-label-quaternary);
    line-height: 1.45;
  }

  /* ===== Section Headers ===== */
  .section-block {
    margin: 0;
  }

  .section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;

    .section-title {
      margin: 0;
      font-size: 15px;
      font-weight: 600;
      color: var(--ios-label-primary);
      letter-spacing: -0.015em;
    }
  }

  /* ===== Quick Links Row ===== */
  .quick-links-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
  }

  .quick-entry-card {
    background: var(--ios-card-bg);
    border: 1px solid var(--ios-glass-rim);
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    display: flex;
    align-items: center;
    gap: 12px;
    cursor: pointer;
    min-width: 0;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.14s ease;

    &:hover {
      border-color: rgba(0, 113, 227, 0.32);
      box-shadow: var(--card-hover-shadow);
      transform: translateY(-1px);

      .qe-icon {
        background: var(--ios-blue-tint);
        color: var(--ios-blue);
      }

      .qe-arrow {
        color: var(--ios-blue);
      }
    }

    &.is-highlight {
      border-color: rgba(0, 113, 227, 0.22);

      .qe-icon {
        background: var(--ios-blue-tint);
        color: var(--ios-blue);
      }
    }

    .qe-icon {
      width: 34px;
      height: 34px;
      border-radius: 10px;
      background: var(--ios-recessed-bg);
      color: var(--ios-label-secondary);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 15px;
      flex-shrink: 0;
      transition: background-color 0.15s ease, color 0.15s ease;
    }

    .qe-body {
      flex: 1;
      min-width: 0;
    }

    .qe-title {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ios-label-primary);
      line-height: 1.3;
    }

    .qe-desc {
      margin-top: 2px;
      font-size: 11.5px;
      color: var(--ios-label-tertiary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .qe-arrow {
      font-size: 11px;
      color: var(--ios-label-quaternary);
      flex-shrink: 0;
      transition: color 0.15s ease;
    }
  }

  /* ===== Official Support Card ===== */
  .contact-glass-card {
    background: var(--ios-card-bg);
    border-radius: var(--ios-radius-card);
    padding: 4px 20px;
    border: 1px solid var(--ios-glass-rim);
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .contact-methods {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 1px minmax(0, 1fr);
      align-items: center;
      gap: 20px;
    }

    .contact-divider {
      width: 1px;
      height: 34px;
      background: var(--ios-hairline);
    }

    .contact-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 14px 4px;
      min-width: 0;
      cursor: pointer;
      transition: opacity 0.15s ease;

      &:hover {
        .c-copy-hint {
          opacity: 1;
          color: var(--ios-blue);
        }
      }

      .c-icon {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        flex-shrink: 0;

        &.wechat {
          background: var(--ios-green-tint);
          color: var(--ios-green);
        }

        &.qq {
          background: var(--ios-blue-tint);
          color: var(--ios-blue);
        }
      }

      .c-info {
        min-width: 0;
        flex: 1;
      }

      .c-label {
        font-size: 12px;
        color: var(--ios-label-tertiary);
        font-weight: 500;
      }

      .c-val {
        font-size: 15px;
        font-weight: 600;
        color: var(--ios-label-primary);
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        word-break: break-all;
      }

      .c-copy-hint {
        font-size: 11.5px;
        color: var(--ios-label-quaternary);
        opacity: 0.7;
        white-space: nowrap;
        flex-shrink: 0;
        transition: opacity 0.15s ease, color 0.15s ease;
      }
    }
  }

  @media (max-width: 1120px) {
    .hero-grid {
      grid-template-columns: 1fr;
    }

    .quick-links-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 768px) {
    .hero-carbon {
      padding: 18px 16px;
    }

    .carbon-title-block .carbon-title {
      font-size: 21px;
    }

    .carbon-balance-val .amount {
      font-size: 26px;
    }

    .kpi-cell {
      padding: 14px 16px;
    }

    .kpi-val {
      font-size: 19px;
    }

    .quick-links-grid {
      grid-template-columns: 1fr;
      gap: 10px;
    }

    .contact-glass-card {
      padding: 4px 14px;

      .contact-methods {
        grid-template-columns: 1fr;
        gap: 0;
      }

      .contact-divider {
        width: 100%;
        height: 1px;
      }

      .contact-item {
        padding: 12px 2px;
      }
    }
  }
}

/* Announcement Dialog Styling */
/deep/ .announcement-dialog {
  .dialog-intro {
    font-size: 15px;
    font-weight: 600;
    color: var(--ios-label-primary);
    margin-bottom: 14px;
    line-height: 1.5;
  }

  .dialog-box {
    background: var(--ios-recessed-bg);
    border-radius: 12px;
    padding: 14px 16px;
    border: 1px solid var(--ios-hairline);
    margin-bottom: 14px;

    .box-row {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 10px;
      font-size: 13.5px;
      color: var(--ios-label-secondary);
      line-height: 1.5;

      &:last-child {
        margin-bottom: 0;
      }

      .dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--ios-blue);
        margin-top: 7px;
        flex-shrink: 0;
      }

      .dot.green {
        background: var(--ios-green-dot);
      }

      &.highlight {
        color: var(--ios-green);
        font-weight: 600;
      }
    }
  }

  .dialog-contact {
    display: flex;
    justify-content: flex-start;
    gap: 10px;
    flex-wrap: wrap;

    .contact-pill {
      background: var(--ios-recessed-bg);
      padding: 6px 12px;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12.5px;
      color: var(--ios-label-secondary);

      strong {
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        color: var(--ios-blue);
        font-size: 13px;
      }
    }
  }
}
</style>
