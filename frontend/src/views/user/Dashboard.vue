<template>
  <div class="user-dashboard">
    <div class="page-container">
      <!-- Hero Header -->
      <section class="dashboard-hero">
        <div class="hero-glass">
          <div class="hero-content">
            <div class="hero-left">
              <div class="hero-badge">Overview Console</div>
              <h1 class="hero-title">欢迎回来，<span>{{ username }}</span></h1>
              <p class="hero-subtitle">集中管理额度、监控实时用量并快速接入模型服务。</p>

              <div class="hero-summary-mini">
                <div class="mini-tag">
                  <a-icon :type="userProfile.subscription_type === 'unlimited' ? 'crown' : (userProfile.subscription_type === 'quota' ? 'dashboard' : 'wallet')" />
                  <span>{{ accountModeTitle }}</span>
                </div>
                <div class="mini-tag">
                  <a-icon type="safety" />
                  <span>API 状态隔离</span>
                </div>
              </div>
            </div>
            <div class="hero-right">
              <div class="hero-quick-panel">
                <div class="hero-panel-title">极速入口 <span>Links</span></div>
                <div class="hero-quick-grid">
                  <div
                    v-for="link in quickLinks"
                    :key="link.title"
                    class="quick-card-mini hero-quick-card"
                    @click="handleQuickLink(link)"
                  >
                    <div class="mini-icon" :class="link.iconTone || 'blue'">
                      <a-icon :type="link.icon" />
                    </div>
                    <div class="mini-body">
                      <div class="mini-title">{{ link.title }}</div>
                    </div>
                    <a-icon type="right" class="mini-arrow" />
                  </div>

                  <div
                    class="quick-card-mini hero-quick-card special"
                    @click="$router.push('/user/models')"
                  >
                    <div class="mini-icon market">
                      <a-icon type="appstore" />
                    </div>
                    <div class="mini-body">
                      <div class="mini-title">模型广场</div>
                    </div>
                    <a-icon type="right" class="mini-arrow" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Stats Grid -->
      <section class="section-block">
        <div class="section-header">
          <h2 class="section-title">核心指标 <span>Stats</span></h2>
        </div>

        <a-spin :spinning="balanceLoading || usageLoading">
          <div class="stats-grid">
            <div
              v-for="card in statCards"
              :key="card.title"
              class="stat-item"
            >
              <div class="premium-stat-card">
                <div class="stat-inner">
                  <div class="stat-top-row">
                    <div class="stat-label">{{ card.title }}</div>
                    <div class="stat-icon-wrapper" :class="card.tone || 'blue'">
                      <a-icon :type="card.icon" />
                    </div>
                  </div>
                  <div class="stat-body">
                    <div class="stat-main">
                      <span v-if="card.prefix" class="symbol">{{ card.prefix }}</span>
                      <count-to
                        :start-val="0"
                        :end-val="card.value"
                        :duration="countDuration"
                        :decimals="card.decimals || 0"
                        separator=","
                        class="count-val"
                      />
                      <span v-if="card.suffix" class="unit">{{ card.suffix }}</span>
                    </div>
                    <div class="stat-footer-text">{{ card.description }}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </a-spin>
      </section>

      <!-- Main Features -->
      <div class="features-layout">
        <div class="features-main">
          <!-- Contact Section -->
          <section class="section-block">
            <div class="section-header">
              <h2 class="section-title">官方支持 <span>Support</span></h2>
            </div>
            <div class="contact-glass-card">
              <div class="contact-methods">
                <div class="contact-item">
                  <div class="c-icon wechat"><a-icon type="wechat" /></div>
                  <div class="c-info">
                    <div class="c-label">微信充值</div>
                    <div class="c-val">{{ siteConfig.support_wechat || '-' }}</div>
                  </div>
                </div>
                <div class="contact-divider"></div>
                <div class="contact-item">
                  <div class="c-icon qq"><a-icon type="qq" /></div>
                  <div class="c-info">
                    <div class="c-label">QQ 咨询</div>
                    <div class="c-val">{{ siteConfig.support_qq || '-' }}</div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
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
    statCards() {
      return [
        {
          title: '可用余额',
          value: Number(this.balance.balance || 0),
          decimals: 4,
          prefix: '$',
          icon: 'wallet',
          tone: 'blue',
          description: '当前可用于模型调用的点数额度'
        },
        {
          title: '今日请求',
          value: Number(this.usageSummary.todayRequests || 0),
          icon: 'thunderbolt',
          tone: 'green',
          description: '今日已产生的 API 请求成功次数'
        },
        {
          title: '累计消耗',
          value: Number(this.balance.total_consumed || 0),
          decimals: 4,
          prefix: '$',
          icon: 'minus-circle',
          tone: 'orange',
          description: '历史产生的模型调用累计美元消费'
        },
        {
          title: '历史用量',
          value: Number(this.usageSummary.totalTokens || 0),
          suffix: 'tok',
          icon: 'fire',
          tone: 'indigo',
          description: '账户自注册以来累计处理的 Token 数'
        }
      ]
    },
    countDuration() {
      return this.reduceMotion ? 0 : 800
    },
    quickLinks() {
      return [
        {
          title: '密钥管理',
          description: '管理 API 密钥，保障调用安全。',
          route: '/user/api-keys',
          icon: 'key',
          iconTone: 'blue'
        },
        {
          title: '账单使用',
          description: '查看请求历史与详细消耗。',
          route: '/user/balance?tab=usage',
          icon: 'bar-chart',
          iconTone: 'green'
        },
        {
          title: '接口测速',
          description: '检测 API 域名访问延迟。',
          externalUrl: this.speedTestUrl,
          icon: 'thunderbolt',
          iconTone: 'orange'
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
    quotaUnitLabel() {
      if (!this.quotaCycle) return ''
      return this.userProfile.subscription_summary && this.userProfile.subscription_summary.quota_metric === 'cost_usd'
        ? '今日剩余额度'
        : 'Token 今日剩余'
    },
    accountModeTitle() {
      if (this.userProfile.subscription_type === 'unlimited') return '时间套餐'
      if (this.userProfile.subscription_type === 'quota') return '每日限额套餐'
      return '余额模式'
    },
    accountModeDetail() {
      if (this.profileLoading) return '读取中...'
      if (this.userProfile.subscription_type === 'unlimited') {
        if (this.subscriptionStatus.isExpired) return '已过期'
        return `有效期至 ${this.formatDate(this.userProfile.subscription_expires_at)}`
      }
      if (this.userProfile.subscription_type === 'quota') {
        if (!this.quotaCycle) return '每日额度读取中'
        return `今日剩余 ${this.quotaRemainingLabel}`
      }
      return '按余额模式消费'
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
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  /* ===== Dashboard Hero ===== */
  .dashboard-hero {
    .hero-glass {
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border-radius: 18px;
      padding: 22px 24px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

      .hero-content {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(0, 380px);
        align-items: center;
        gap: 20px;
      }

      .hero-left {
        min-width: 0;
      }

      .hero-badge {
        display: inline-block;
        padding: 3px 10px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
        border-radius: 999px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.04em;
        margin-bottom: 10px;
      }

      .hero-title {
        font-size: 26px;
        font-weight: 700;
        color: var(--ios-label-primary, #1c1c1e);
        letter-spacing: -0.025em;
        line-height: 1.25;
        margin: 0 0 6px;
        word-break: break-word;

        span {
          color: var(--ios-blue, #007aff);
        }
      }

      .hero-subtitle {
        font-size: 13.5px;
        color: var(--ios-label-tertiary, #6e6e73);
        max-width: 520px;
        line-height: 1.55;
        margin: 0 0 14px;
      }

      .hero-summary-mini {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;

        .mini-tag {
          padding: 5px 11px;
          background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
          border-radius: 999px;
          font-size: 12px;
          font-weight: 500;
          color: var(--ios-label-secondary, #48484a);
          display: inline-flex;
          align-items: center;
          gap: 6px;

          .anticon {
            color: var(--ios-blue, #007aff);
            font-size: 13px;
          }
        }
      }

      .hero-right {
        min-width: 0;
      }

      .hero-quick-panel {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        border-radius: 14px;
        padding: 12px;

        .hero-panel-title {
          display: flex;
          align-items: baseline;
          gap: 6px;
          margin: 0 2px 10px;
          font-size: 13px;
          font-weight: 600;
          color: var(--ios-label-secondary, #48484a);

          span {
            font-size: 11px;
            font-weight: 500;
            color: var(--ios-label-quaternary, #8e8e93);
            font-family: var(--ios-font-mono);
            text-transform: uppercase;
          }
        }

        .hero-quick-grid {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 8px;
        }
      }
    }
  }

  /* ===== Common Block Style ===== */
  .section-block {
    margin: 0;
  }

  .section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;

    .section-title {
      margin: 0;
      font-size: 16px;
      font-weight: 700;
      color: var(--ios-label-primary, #1c1c1e);
      display: flex;
      align-items: center;
      gap: 8px;
      letter-spacing: -0.015em;

      span {
        font-size: 11px;
        font-weight: 500;
        color: var(--ios-label-quaternary, #8e8e93);
        font-family: var(--ios-font-mono);
        text-transform: uppercase;
      }

      &::before {
        content: '';
        width: 3px;
        height: 15px;
        background: var(--ios-blue, #007aff);
        border-radius: 2px;
      }
    }
  }

  /* ===== Stats Grid ===== */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;

    .stat-item {
      min-width: 0;
    }

    .premium-stat-card {
      position: relative;
      height: 100%;
      background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
      border-radius: 18px;
      padding: 16px 18px;
      border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
      box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
      transition: background-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease;

      &:hover {
        background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
        box-shadow: var(--card-hover-shadow), var(--ios-specular-top);
        transform: translateY(-1px);
      }

      .stat-inner {
        display: flex;
        flex-direction: column;
        gap: 10px;
        min-width: 0;
      }

      .stat-top-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
      }

      .stat-body {
        min-width: 0;
      }

      .stat-icon-wrapper {
        width: 32px;
        height: 32px;
        border-radius: 9px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        flex-shrink: 0;

        &.blue {
          background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
          color: var(--ios-blue, #007aff);
        }

        &.green {
          background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          color: var(--ios-green, #248a3d);
        }

        &.orange {
          background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
          color: var(--ios-orange, #c96a00);
        }

        &.indigo {
          background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
          color: var(--ios-indigo, #5856d6);
        }
      }

      .stat-label {
        font-size: 12.5px;
        color: var(--ios-label-tertiary, #6e6e73);
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .stat-main {
        display: flex;
        align-items: baseline;
        gap: 2px;
        margin-bottom: 4px;
        flex-wrap: wrap;
        font-variant-numeric: tabular-nums;

        .symbol {
          font-size: 14px;
          font-weight: 600;
          color: var(--ios-label-secondary, #48484a);
        }

        .count-val {
          font-size: 22px;
          font-weight: 700;
          color: var(--ios-label-primary, #1c1c1e);
          font-family: var(--ios-font-sans);
          font-variant-numeric: tabular-nums;
          letter-spacing: -0.025em;
          line-height: 1.2;
          word-break: break-all;
        }

        .unit {
          font-size: 11px;
          color: var(--ios-label-quaternary, #8e8e93);
          font-weight: 500;
          margin-left: 2px;
        }
      }

      .stat-footer-text {
        font-size: 11.5px;
        color: var(--ios-label-quaternary, #8e8e93);
        line-height: 1.4;
      }
    }
  }

  /* ===== Feature Layout ===== */
  .features-layout {
    display: block;
  }

  /* ===== Contact Glass Card (iOS Grouped List) ===== */
  .contact-glass-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border-radius: 18px;
    padding: 4px 18px;
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);

    .contact-methods {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 0.5px minmax(0, 1fr);
      align-items: center;
      gap: 20px;
    }

    .contact-divider {
      width: 0.5px;
      height: 36px;
      background: var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .contact-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 14px 4px;
      min-width: 0;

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
          background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
          color: var(--ios-green, #248a3d);
        }

        &.qq {
          background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
          color: var(--ios-blue, #007aff);
        }
      }

      .c-info {
        min-width: 0;
        flex: 1;
      }

      .c-label {
        font-size: 12px;
        color: var(--ios-label-tertiary, #6e6e73);
        font-weight: 500;
      }

      .c-val {
        font-size: 15px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        word-break: break-all;
      }
    }
  }

  /* ===== Quick Links ===== */
  .quick-card-mini {
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
    border-radius: 12px;
    padding: 10px 12px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    box-shadow: var(--ios-specular-top);
    transition: background-color 0.16s ease, border-color 0.16s ease, transform 0.12s ease;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    min-width: 0;

    &:hover {
      background: #ffffff;
      border-color: rgba(0, 122, 255, 0.28);
    }

    &:active {
      transform: scale(0.985);
    }

    .mini-icon {
      width: 30px;
      height: 30px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      flex-shrink: 0;

      &.blue {
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
      }

      &.green {
        background: var(--ios-green-tint, rgba(52, 199, 89, 0.12));
        color: var(--ios-green, #248a3d);
      }

      &.orange {
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        color: var(--ios-orange, #c96a00);
      }

      &.market {
        background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
        color: var(--ios-indigo, #5856d6);
      }
    }

    .mini-body {
      flex: 1;
      min-width: 0;
    }

    .mini-title {
      font-size: 13px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .mini-arrow {
      font-size: 11px;
      color: var(--ios-label-quaternary, #8e8e93);
      flex-shrink: 0;
    }

    &.special {
      border-color: rgba(0, 122, 255, 0.22);
      background: rgba(0, 122, 255, 0.04);

      &:hover {
        background: rgba(0, 122, 255, 0.08);
      }
    }
  }

  @media (max-width: 1080px) {
    .dashboard-hero .hero-glass .hero-content {
      grid-template-columns: 1fr;
    }

    .stats-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 768px) {
    .dashboard-hero .hero-glass {
      padding: 16px;
      border-radius: 16px;

      .hero-title {
        font-size: 22px;
      }

      .hero-subtitle {
        font-size: 13px;
        margin-bottom: 12px;
      }

      .hero-quick-panel {
        padding: 10px;
      }

      .hero-quick-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px;
      }
    }

    .stats-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;

      .premium-stat-card {
        padding: 14px;
        border-radius: 16px;

        .stat-icon-wrapper {
          width: 28px;
          height: 28px;
          font-size: 14px;
          border-radius: 8px;
        }

        .stat-main .count-val {
          font-size: 18px;
        }

        .stat-footer-text {
          font-size: 11px;
        }
      }
    }

    .contact-glass-card {
      padding: 4px 14px;
      border-radius: 16px;

      .contact-methods {
        grid-template-columns: 1fr;
        gap: 0;
      }

      .contact-divider {
        width: 100%;
        height: 0.5px;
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
    color: var(--ios-label-primary, #1c1c1e);
    margin-bottom: 14px;
    line-height: 1.5;
  }

  .dialog-box {
    background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
    border-radius: 12px;
    padding: 14px 16px;
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    margin-bottom: 14px;

    .box-row {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 10px;
      font-size: 13.5px;
      color: var(--ios-label-secondary, #48484a);
      line-height: 1.5;

      &:last-child {
        margin-bottom: 0;
      }

      .dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--ios-blue, #007aff);
        margin-top: 7px;
        flex-shrink: 0;
      }

      .dot.green {
        background: var(--ios-green-dot, #34c759);
      }

      &.highlight {
        color: var(--ios-green, #248a3d);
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
      background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
      padding: 6px 12px;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12.5px;
      color: var(--ios-label-secondary, #48484a);

      strong {
        font-family: var(--ios-font-mono);
        font-variant-numeric: tabular-nums;
        color: var(--ios-blue, #007aff);
        font-size: 13px;
      }
    }
  }
}
</style>
