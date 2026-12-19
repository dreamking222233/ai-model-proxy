<template>
  <div class="redemption-page">
    <div class="page-container">
      <!-- Page Header -->
      <div class="page-header-section">
        <div class="header-glass">
          <div class="header-left">
            <div class="header-badge">RECHARGE</div>
            <h1 class="page-title">兑换码充值</h1>
            <p class="page-desc">使用专属兑换码快速补充您的账户余额。</p>
          </div>
          <div class="header-right">
            <div class="wallet-icon-box">
              <a-icon type="wallet" />
            </div>
          </div>
        </div>
      </div>

      <!-- Already Redeemed Banner -->
      <div v-if="hasRedeemed" class="redeemed-banner">
        <div class="redeemed-banner-icon">
          <a-icon type="check-circle" />
        </div>
        <div class="redeemed-banner-content">
          <h3>当前兑换次数已用完</h3>
          <p>
            您已于
            <span class="highlight">{{ formatTime(redeemedInfo.redeemed_at) }}</span>
            兑换了 <span class="highlight">${{ (redeemedInfo.redeemed_amount || 0).toFixed(4) }}</span>，
            当前已使用 <span class="highlight">{{ redeemedCount }}</span> / <span class="highlight">{{ allowedRedeemCount }}</span> 次。
          </p>
          <a-button type="primary" size="small" class="go-balance-btn" @click="$router.push('/user/balance')">
            <a-icon type="wallet" /> 查看余额
          </a-button>
        </div>
      </div>

      <div class="redemption-grid">
        <!-- Redemption Card -->
        <div class="glass-card redemption-main">
          <div class="card-inner">
            <div class="redemption-icon-circle" :class="{ 'is-locked': hasRedeemed }">
              <a-icon :type="hasRedeemed ? 'lock' : 'gift'" />
            </div>
            <h3 class="redemption-title">{{ hasRedeemed ? '兑换次数已用完' : '输入兑换码' }}</h3>
            <p class="redemption-hint">
              <template v-if="hasRedeemed">当前账户暂无剩余兑换次数，如已被管理员重置请刷新后重试</template>
              <template v-else>请输入管理员提供的密钥，当前剩余 {{ remainingRedeemCount }} 次兑换机会</template>
            </p>

            <div class="form-container">
              <a-form layout="vertical">
                <a-form-item class="compact-form-item">
                  <a-input
                    v-model="code"
                    placeholder="KEY-XXXX-XXXX"
                    class="premium-input"
                    :disabled="hasRedeemed || statusLoading"
                    @pressEnter="handleRedeem"
                  >
                    <a-icon slot="prefix" type="barcode" class="input-icon" />
                  </a-input>
                </a-form-item>
                <a-form-item class="compact-form-item">
                  <a-button
                    type="primary"
                    block
                    class="submit-btn"
                    :loading="loading"
                    :disabled="hasRedeemed || statusLoading"
                    @click="handleRedeem"
                  >
                    <a-icon :type="hasRedeemed ? 'lock' : 'rocket'" />
                    {{ hasRedeemed ? '额度已用罄' : '立即激活额度' }}
                  </a-button>
                </a-form-item>
              </a-form>
            </div>

            <div v-if="!hasRedeemed" class="safety-tip">
              <a-icon type="safety-certificate" />
              <span>本次兑换成功后，剩余次数将更新为 {{ Math.max(remainingRedeemCount - 1, 0) }} 次</span>
            </div>
          </div>
        </div>

        <!-- Instructions Card -->
        <div class="glass-card instructions-side">
          <div class="card-header">
            <h3 class="side-title">使用指南 <span>GUIDE</span></h3>
          </div>
          <div class="instruction-list">
            <div class="instruction-item" v-for="(item, idx) in instructions" :key="idx">
              <div class="idx">{{ idx + 1 }}</div>
              <div class="content">
                <h4>{{ item.title }}</h4>
                <p>{{ item.desc }}</p>
              </div>
            </div>
          </div>

          <div class="warning-alert">
            <a-icon type="warning" theme="filled" />
            <div class="alert-text">每次兑换都会消耗 1 次资格，管理员重置后可再次兑换新码。</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { redeemCode, getRedemptionStatus } from '@/api/redemption'
import { formatUtcDate } from '@/utils'

export default {
  name: 'Redemption',
  data() {
    return {
      code: '',
      loading: false,
      statusLoading: true,
      hasRedeemed: false,
      redeemedCount: 0,
      allowedRedeemCount: 1,
      remainingRedeemCount: 1,
      redeemedInfo: {},
      instructions: [
        { title: '获取兑换码', desc: '向官方客服申请或通过平台限时活动获得激活码。' },
        { title: '精准输入', desc: '请在侧边输入框中填入完整的 32 位兑换令牌。' },
        { title: '秒级到账', desc: '点击激活后，系统将瞬间核销并在 1s 内更新钱包余额。' },
        { title: '查看细则', desc: '前往"账单"页面可回顾本次充值的时间与具体金额。' }
      ]
    }
  },
  created() {
    this.fetchRedemptionStatus()
  },
  methods: {
    async fetchRedemptionStatus() {
      this.statusLoading = true
      try {
        const res = await getRedemptionStatus()
        const data = res.data || {}
        this.hasRedeemed = data.has_redeemed || false
        this.redeemedCount = Number(data.redeemed_count || 0)
        this.allowedRedeemCount = Number(data.allowed_redeem_count || 1)
        this.remainingRedeemCount = Number(data.remaining_redeem_count || 0)
        this.redeemedInfo = data
      } catch (err) {
        this.hasRedeemed = false
        this.redeemedCount = 0
        this.allowedRedeemCount = 1
        this.remainingRedeemCount = 1
      } finally {
        this.statusLoading = false
      }
    },
    async handleRedeem() {
      if (this.hasRedeemed) {
        this.$message.warning('当前账户兑换次数已用完')
        return
      }
      if (!this.code || !this.code.trim()) {
        this.$message.warning('请输入兑换码')
        return
      }

      this.loading = true
      try {
        const res = await redeemCode({ code: this.code.trim() })
        this.$message.success(res.message || '激活成功！额度已同步至钱包')
        this.code = ''
        const data = res.data || {}
        this.redeemedCount = Number(data.redeemed_count || (this.redeemedCount + 1))
        this.allowedRedeemCount = Number(data.allowed_redeem_count || this.allowedRedeemCount)
        this.remainingRedeemCount = Number(data.remaining_redeem_count || 0)
        this.hasRedeemed = this.remainingRedeemCount <= 0
        this.redeemedInfo = {
          redeemed_amount: data.amount,
          redeemed_at: data.redeemed_at
        }
        setTimeout(() => {
          this.$router.push('/user/balance')
        }, 1500)
      } catch (err) {
        console.error('Failed to redeem code:', err)
      } finally {
        this.loading = false
      }
    },
    formatTime(time) {
      return formatUtcDate(time, 'YYYY/MM/DD HH:mm') || time || '-'
    }
  }
}
</script>

<style lang="less" scoped>
.redemption-page {
  position: relative;
  padding: 0;
  background: transparent;

  .page-container {
    max-width: 1040px;
    margin: 0 auto;
  }

  /* ===== Header Section ===== */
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
      gap: 12px;

      .header-left {
        min-width: 0;
        flex: 1;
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

      .wallet-icon-box {
        width: 44px;
        height: 44px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        color: var(--ios-blue, #007aff);
        flex-shrink: 0;
      }
    }
  }

  /* ===== Redemption Banner ===== */
  .redeemed-banner {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 16px;
    padding: 16px 18px;
    background: rgba(52, 199, 89, 0.08);
    border: 0.5px solid rgba(52, 199, 89, 0.25);
    border-radius: 16px;

    .redeemed-banner-icon {
      width: 40px;
      height: 40px;
      flex: 0 0 40px;
      border-radius: 12px;
      background: var(--ios-green-tint, rgba(52, 199, 89, 0.16));
      color: var(--ios-green, #248a3d);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
    }

    .redeemed-banner-content {
      flex: 1;
      min-width: 0;

      h3 {
        font-size: 15px;
        font-weight: 600;
        color: var(--ios-green, #248a3d);
        margin: 0 0 4px;
      }

      p {
        color: var(--ios-label-secondary, #48484a);
        font-size: 13px;
        line-height: 1.55;
        margin: 0 0 10px;

        .highlight {
          font-weight: 600;
          color: var(--ios-label-primary, #1c1c1e);
          font-variant-numeric: tabular-nums;
        }
      }
    }

    .go-balance-btn {
      border-radius: 8px;
      font-weight: 600;
    }
  }

  /* ===== Grid Layout ===== */
  .redemption-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
    gap: 16px;
    align-items: start;
  }

  .glass-card {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 24px;
  }

  /* ===== Redemption Main ===== */
  .redemption-main {
    text-align: center;

    .redemption-icon-circle {
      width: 56px;
      height: 56px;
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
      border-radius: 16px;
      margin: 0 auto 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      transition: background-color 0.2s ease, color 0.2s ease;

      &.is-locked {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        color: var(--ios-label-quaternary, #8e8e93);
      }
    }

    .redemption-title {
      font-size: 18px;
      font-weight: 700;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0 0 6px;
    }

    .redemption-hint {
      font-size: 13px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin: 0 auto 20px;
      max-width: 360px;
      line-height: 1.55;
    }

    .form-container {
      max-width: 380px;
      margin: 0 auto;
    }

    .compact-form-item {
      margin-bottom: 12px;
    }

    .input-icon {
      color: var(--ios-label-quaternary, #8e8e93);
    }

    .premium-input {
      /deep/ .ant-input {
        height: 40px;
        border-radius: 10px;
        font-family: var(--ios-font-mono);
        font-weight: 600;
        font-size: 14px;
      }
    }

    .submit-btn {
      height: 40px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;

      &[disabled] {
        background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
        border-color: var(--ios-hairline, rgba(60, 60, 67, 0.10));
        color: var(--ios-label-quaternary, #8e8e93);
        box-shadow: none;
      }
    }

    .safety-tip {
      margin-top: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      color: var(--ios-label-quaternary, #8e8e93);
      font-size: 12px;
      font-weight: 500;
      font-variant-numeric: tabular-nums;
    }
  }

  /* ===== Instructions Side ===== */
  .instructions-side {
    .card-header {
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

      .side-title {
        margin: 0;
        font-size: 16px;
        font-weight: 600;
        color: var(--ios-label-primary, #1c1c1e);

        span {
          font-size: 11px;
          color: var(--ios-label-quaternary, #8e8e93);
          font-family: var(--ios-font-mono);
          letter-spacing: 0.05em;
          margin-left: 6px;
          font-weight: 500;
        }
      }
    }

    .instruction-list {
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .instruction-item {
      display: flex;
      gap: 12px;
      align-items: flex-start;

      .idx {
        width: 26px;
        height: 26px;
        border-radius: 8px;
        background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
        color: var(--ios-blue, #007aff);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        font-weight: 700;
        flex-shrink: 0;
        font-variant-numeric: tabular-nums;
      }

      .content {
        min-width: 0;

        h4 {
          font-size: 14px;
          font-weight: 600;
          color: var(--ios-label-primary, #1c1c1e);
          margin: 0 0 2px;
        }

        p {
          font-size: 12.5px;
          color: var(--ios-label-tertiary, #6e6e73);
          line-height: 1.55;
          margin: 0;
        }
      }
    }

    .warning-alert {
      margin-top: 18px;
      padding: 12px 14px;
      background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
      border: 0.5px solid rgba(255, 149, 0, 0.24);
      border-radius: 12px;
      display: flex;
      gap: 10px;
      align-items: flex-start;

      .anticon {
        color: var(--ios-orange, #c96a00);
        font-size: 15px;
        margin-top: 1px;
        flex-shrink: 0;
      }

      .alert-text {
        font-size: 12.5px;
        color: var(--ios-orange, #c96a00);
        font-weight: 500;
        line-height: 1.5;
      }
    }
  }

  @media (max-width: 768px) {
    .page-header-section .header-glass {
      padding: 16px;
      border-radius: 16px;
    }

    .redeemed-banner {
      flex-direction: column;
      align-items: flex-start;
      gap: 10px;
      padding: 14px 16px;
    }

    .redemption-grid {
      grid-template-columns: minmax(0, 1fr);
      gap: 14px;
    }

    .glass-card {
      padding: 18px 16px;
      border-radius: 16px;
    }
  }
}
</style>
