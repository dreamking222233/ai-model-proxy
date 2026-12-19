<template>
  <div class="profile-page">
    <div class="page-container">
      <div class="ios-page-header">
        <div>
          <h1>个人中心</h1>
          <p>查看账户基础信息与登录安全设置。</p>
        </div>
      </div>

      <div class="profile-layout-grid">
        <!-- Left: Identity & Info -->
        <div class="info-column">
          <section class="identity-card-glass">
            <a-spin :spinning="loading">
              <div class="id-card-content">
                <div class="identity-header">
                  <div class="avatar-box">
                    <a-avatar :size="68" class="main-avatar">
                      {{ (userInfo.username || '?').charAt(0).toUpperCase() }}
                    </a-avatar>
                    <div class="status-indicator" :class="{ active: userInfo.status === 1 }"></div>
                  </div>
                  <div class="user-meta">
                    <h2 class="username-title">{{ userInfo.username || '-' }}</h2>
                    <div class="role-badge-wrap">
                      <span class="role-badge" :class="userInfo.role">
                        <a-icon :type="userInfo.role === 'admin' ? 'crown' : 'user'" />
                        {{ userInfo.role === 'admin' ? 'SYSTEM ADMIN' : 'DEVELOPER' }}
                      </span>
                    </div>
                  </div>
                </div>

                <div class="detail-grid">
                  <div class="detail-item">
                    <div class="d-label-group">
                      <span class="d-icon"><a-icon type="mail" /></span>
                      <span class="d-label">电子邮箱</span>
                    </div>
                    <div class="d-val">{{ userInfo.email || '-' }}</div>
                  </div>
                  <div class="detail-item">
                    <div class="d-label-group">
                      <span class="d-icon is-orange"><a-icon type="wallet" /></span>
                      <span class="d-label">可用余额</span>
                    </div>
                    <div class="d-val balance-text">$ {{ userInfo.balance != null ? parseFloat(userInfo.balance).toFixed(4) : '0.0000' }}</div>
                  </div>
                  <div class="detail-item">
                    <div class="d-label-group">
                      <span class="d-icon is-indigo"><a-icon :type="userInfo.subscription_summary && userInfo.subscription_summary.plan_kind === 'daily_quota' ? 'dashboard' : 'crown'" /></span>
                      <span class="d-label">当前套餐</span>
                    </div>
                    <div class="d-val">{{ subscriptionTitle }}</div>
                  </div>
                  <div class="detail-item">
                    <div class="d-label-group">
                      <span class="d-icon"><a-icon type="clock-circle" /></span>
                      <span class="d-label">最后活跃</span>
                    </div>
                    <div class="d-val">{{ userInfo.last_login_at ? formatUtcTime(userInfo.last_login_at) : '从未' }}</div>
                  </div>
                  <div class="detail-item">
                    <div class="d-label-group">
                      <span class="d-icon"><a-icon type="calendar" /></span>
                      <span class="d-label">集成日期</span>
                    </div>
                    <div class="d-val">{{ userInfo.created_at ? formatTime(userInfo.created_at) : '-' }}</div>
                  </div>
                </div>
              </div>
            </a-spin>
          </section>
        </div>

        <!-- Right: Actions & Security -->
        <div class="action-column">
          <section class="security-card-glass">
            <div class="card-header-premium">
              <div class="h-icon"><a-icon type="safety-certificate" /></div>
              <div class="h-text">
                <h3 class="h-title">账户安全管理</h3>
                <p class="h-subtitle">定期更换密码有助于保障您的 API 调用与账户资产安全。</p>
              </div>
            </div>

            <div class="password-form-wrap">
              <a-form :form="form" @submit="handleChangePassword" layout="vertical">
                <a-form-item label="当前登录密码" class="premium-form-item">
                  <a-input-password
                    v-decorator="['old_password', { rules: [{ required: true, message: '验证身份必填' }] }]"
                    placeholder="请输入当前密码"
                    class="glass-input"
                  >
                    <a-icon slot="prefix" type="lock" class="input-prefix-icon" />
                  </a-input-password>
                </a-form-item>

                <div class="form-row-split">
                  <a-form-item label="设置新密码" class="premium-form-item">
                    <a-input-password
                      v-decorator="['new_password', { rules: [{ required: true, message: '密码不能为空' }, { min: 6, message: '至少 6 位' }] }]"
                      placeholder="新登录密码"
                      class="glass-input"
                    />
                  </a-form-item>
                  <a-form-item label="重复确认" class="premium-form-item">
                    <a-input-password
                      v-decorator="['confirm_password', { rules: [{ required: true, message: '请再次输入' }, { validator: comparePasswords }] }]"
                      placeholder="再次输入"
                      class="glass-input"
                    />
                  </a-form-item>
                </div>

                <div class="form-footer">
                  <a-button type="primary" html-type="submit" :loading="changingPassword" class="premium-submit-btn">
                    <a-icon v-if="!changingPassword" type="check-square" />
                    <span>{{ changingPassword ? '正在安全更新...' : '保存秘密设置' }}</span>
                  </a-button>
                </div>
              </a-form>
            </div>
          </section>

          <!-- Extra Hint Card -->
          <div class="hint-card-glass">
            <div class="hint-icon"><a-icon type="info-circle" /></div>
            <div class="hint-text">
              <strong>提示：</strong> 修改密码后，所有已登录的设备会话将保持有效，直到您手动退出或 Token 过期。为了安全，建议在公共设备修改后重新登录。
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { getProfile, changePassword } from '@/api/user'
import { formatDate, formatUtcDate } from '@/utils'

export default {
  name: 'Profile',
  data() {
    return {
      loading: false,
      changingPassword: false,
      userInfo: {}
    }
  },
  beforeCreate() {
    this.form = this.$form.createForm(this, { name: 'change_password' })
  },
  created() {
    this.fetchProfile()
  },
  methods: {
    async fetchProfile() {
      this.loading = true
      try {
        const res = await getProfile()
        this.userInfo = res.data || {}
      } catch (e) {
        console.error('Fetch profile failed:', e)
      } finally {
        this.loading = false
      }
    },
    comparePasswords(rule, value, callback) {
      if (value && value !== this.form.getFieldValue('new_password')) {
        callback('两次输入的密码不一致')
      } else {
        callback()
      }
    },
    handleChangePassword(e) {
      e.preventDefault()
      this.form.validateFields(async (err, values) => {
        if (err) return
        this.changingPassword = true
        try {
          await changePassword({
            old_password: values.old_password,
            new_password: values.new_password
          })
          this.$message.success('账户安全密匙已成功更新')
          this.form.resetFields()
        } catch (error) {
          const msg =
            (error.response && error.response.data && error.response.data.message) ||
            error.message ||
            '密码修改失败'
          this.$message.error(msg)
        } finally {
          this.changingPassword = false
        }
      })
    },
    formatTime(time) {
      return formatDate(time) || time || '-'
    },
    formatUtcTime(time) {
      return formatUtcDate(time) || time || '-'
    }
  },
  computed: {
    subscriptionTitle() {
      const summary = this.userInfo.subscription_summary || {}
      if (!summary.subscription_type || summary.subscription_type === 'balance') return '按量余额模式'
      if (summary.current_cycle) {
        return `${summary.plan_name || '每日限额套餐'} / 今日剩余 ${Number(summary.current_cycle.remaining_amount || 0).toLocaleString('zh-CN')} ${summary.quota_metric === 'cost_usd' ? '美元' : 'Token'}`
      }
      return summary.plan_name || '时间套餐'
    }
  }
}
</script>

<style lang="less" scoped>
.profile-page {
  position: relative;
  padding: 0;
  background: transparent;

  .page-container {
    max-width: 1020px;
    margin: 0 auto;
  }

  .profile-layout-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr);
    gap: 16px;
    align-items: start;
  }

  /* ===== Identity Card ===== */
  .identity-card-glass {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 20px;
  }

  .identity-header {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 18px;
  }

  .avatar-box {
    position: relative;
    width: 68px;
    height: 68px;
    flex: 0 0 68px;

    .main-avatar {
      width: 68px;
      height: 68px;
      font-size: 28px;
      font-weight: 700;
      background: var(--ios-blue, #007aff);
      display: flex;
      align-items: center;
      justify-content: center;
      color: #ffffff;
    }

    .status-indicator {
      position: absolute;
      bottom: 2px;
      right: 2px;
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: var(--ios-label-quaternary, #8e8e93);
      border: 2.5px solid #ffffff;

      &.active {
        background: var(--ios-green-dot, #34c759);
      }
    }
  }

  .user-meta {
    min-width: 0;
    flex: 1;
  }

  .username-title {
    margin: 0 0 6px;
    font-size: 20px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    letter-spacing: -0.02em;
    line-height: 1.25;
    word-break: break-all;
  }

  .role-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.04em;

    &.admin {
      background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
      color: var(--ios-indigo, #5856d6);
    }

    &.user {
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
    }
  }

  /* 经典 iOS 分组信息列表 */
  .detail-grid {
    background: var(--ios-grouped-bg, rgba(255, 255, 255, 0.88));
    border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    border-radius: 14px;
    overflow: hidden;
  }

  .detail-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 14px;

    & + .detail-item {
      border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));
    }

    .d-label-group {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-shrink: 0;
    }

    .d-icon {
      width: 28px;
      height: 28px;
      border-radius: 8px;
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;

      &.is-orange {
        background: var(--ios-orange-tint, rgba(255, 149, 0, 0.12));
        color: var(--ios-orange, #c96a00);
      }

      &.is-indigo {
        background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));
        color: var(--ios-indigo, #5856d6);
      }
    }

    .d-label {
      font-size: 13px;
      color: var(--ios-label-secondary, #48484a);
      font-weight: 500;
    }

    .d-val {
      min-width: 0;
      text-align: right;
      font-size: 13px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      font-variant-numeric: tabular-nums;
      word-break: break-all;
    }

    .balance-text {
      color: var(--ios-orange, #c96a00);
    }
  }

  /* ===== Security Card ===== */
  .security-card-glass {
    background: var(--ios-card-bg, rgba(255, 255, 255, 0.80));
    border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.90));
    border-radius: 18px;
    box-shadow: var(--ios-shadow-card), var(--ios-specular-top);
    padding: 20px 22px;
    margin-bottom: 16px;
  }

  .card-header-premium {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
    padding-bottom: 14px;
    border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.10));

    .h-icon {
      width: 40px;
      height: 40px;
      flex: 0 0 40px;
      border-radius: 11px;
      background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
      color: var(--ios-blue, #007aff);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
    }

    .h-text {
      min-width: 0;
    }

    .h-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--ios-label-primary, #1c1c1e);
      margin: 0 0 2px;
    }

    .h-subtitle {
      font-size: 12.5px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin: 0;
      line-height: 1.45;
    }
  }

  .premium-form-item {
    margin-bottom: 14px;

    /deep/ .ant-form-item-label {
      padding-bottom: 6px;
    }

    /deep/ .ant-form-item-label > label {
      font-size: 13px;
      font-weight: 600;
      color: var(--ios-label-secondary, #48484a);
    }
  }

  .input-prefix-icon {
    color: var(--ios-label-quaternary, #8e8e93);
  }

  .glass-input {
    /deep/ .ant-input {
      height: 40px;
      border-radius: 10px;
    }
  }

  .form-row-split {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
  }

  .form-footer {
    margin-top: 6px;
  }

  .premium-submit-btn {
    width: 100%;
    height: 40px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }

  /* ===== Hint Card ===== */
  .hint-card-glass {
    background: rgba(0, 122, 255, 0.07);
    border: 0.5px solid rgba(0, 122, 255, 0.18);
    border-radius: 14px;
    padding: 14px 16px;
    display: flex;
    gap: 10px;
    align-items: flex-start;

    .hint-icon {
      font-size: 16px;
      color: var(--ios-blue, #007aff);
      margin-top: 2px;
      flex-shrink: 0;
    }

    .hint-text {
      font-size: 12.5px;
      color: var(--ios-label-secondary, #48484a);
      line-height: 1.6;
    }
  }

  @media (max-width: 850px) {
    .profile-layout-grid {
      grid-template-columns: minmax(0, 1fr);
    }

    .form-row-split {
      grid-template-columns: minmax(0, 1fr);
      gap: 0;
    }
  }

  @media (max-width: 768px) {
    .identity-card-glass,
    .security-card-glass {
      padding: 16px;
      border-radius: 16px;
    }

    .detail-item {
      align-items: flex-start;
      flex-direction: column;
      gap: 4px;

      .d-val {
        text-align: left;
        padding-left: 38px;
      }
    }
  }
}
</style>
