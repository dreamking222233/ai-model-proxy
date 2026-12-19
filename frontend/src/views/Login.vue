<template>
  <div class="auth-page">
    <!-- 静态浅色环境光背景（零动画开销） -->
    <div class="bg-layer" aria-hidden="true">
      <div class="ambient-glow glow-blue"></div>
      <div class="ambient-glow glow-indigo"></div>
      <div class="ambient-glow glow-cyan"></div>
    </div>

    <!-- 主容器：左右分栏毛玻璃卡片 -->
    <div class="auth-container">
      <!-- 左侧品牌区 -->
      <div class="brand-panel">
        <div class="brand-content">
          <div class="brand-header">
            <div class="brand-logo">
              <div class="logo-badge">
                <a-icon type="thunderbolt" />
              </div>
            </div>
            <div class="brand-heading">
              <h1 class="brand-title">{{ siteConfig.site_name || 'AI 模型中转平台' }}</h1>
              <p class="brand-subtitle">{{ siteConfig.site_subtitle || '一站式 AI 模型调用服务，让智能触手可及' }}</p>
            </div>
          </div>

          <!-- 特性列表 -->
          <div class="features">
            <div class="feature-item" v-for="(feat, idx) in features" :key="idx">
              <div class="feature-icon" :class="`tone-${idx}`">
                <a-icon :type="feat.icon" />
              </div>
              <div class="feature-text">
                <h3>{{ feat.title }}</h3>
                <p>{{ feat.desc }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- 底部版权 -->
        <div class="brand-footer">
          <span>© 2026 {{ siteConfig.site_name || '小乐AI' }}</span>
        </div>
      </div>

      <!-- 右侧表单区 -->
      <div class="form-panel">
        <div class="form-wrapper">
          <!-- iOS 分段切换标签 -->
          <div class="auth-tabs" :class="{ 'is-single': isAgentLogin }">
            <button
              type="button"
              class="tab-btn"
              :class="{ active: mode === 'login' }"
              @click="switchMode('login')"
            >
              {{ isAgentLogin ? '代理登录' : '登录' }}
            </button>
            <button
              v-if="!isAgentLogin"
              type="button"
              class="tab-btn"
              :class="{ active: mode === 'register' }"
              @click="switchMode('register')"
            >
              注册
            </button>
            <div class="tab-indicator" :class="{ 'at-register': mode === 'register', 'is-single': isAgentLogin }"></div>
          </div>

          <!-- 欢迎文字 -->
          <transition name="text-fade" mode="out-in">
            <div class="welcome-text" :key="mode">
              <h2>{{ welcomeTitle }}</h2>
              <p>{{ welcomeSubtitle }}</p>
            </div>
          </transition>

          <!-- 登录表单 -->
          <transition name="form-slide" mode="out-in">
            <a-form
              v-if="mode === 'login'"
              :form="loginForm"
              @submit="handleLogin"
              key="login-form"
              class="auth-form"
            >
              <div class="input-group" :class="{ focused: focusedField === 'l-username', filled: loginValues.username }">
                <label class="field-label">用户名</label>
                <a-form-item>
                  <a-input
                    v-decorator="['username', { rules: [{ required: true, message: '请输入用户名' }] }]"
                    placeholder="请输入用户名"
                    autocomplete="username"
                    @focus="focusedField = 'l-username'"
                    @blur="handleBlur('l-username', 'login', 'username')"
                    @change="e => loginValues.username = e.target.value"
                    size="large"
                  >
                    <a-icon slot="prefix" type="user" class="input-icon" />
                  </a-input>
                </a-form-item>
              </div>

              <div class="input-group" :class="{ focused: focusedField === 'l-password', filled: loginValues.password }">
                <label class="field-label">密码</label>
                <a-form-item>
                  <a-input-password
                    v-decorator="['password', { rules: [{ required: true, message: '请输入密码' }] }]"
                    placeholder="请输入登录密码"
                    autocomplete="current-password"
                    @focus="focusedField = 'l-password'"
                    @blur="handleBlur('l-password', 'login', 'password')"
                    @change="e => loginValues.password = e.target.value"
                    size="large"
                  >
                    <a-icon slot="prefix" type="lock" class="input-icon" />
                  </a-input-password>
                </a-form-item>
              </div>

              <div v-if="!isAgentLogin" class="login-actions">
                <a @click.prevent="openForgotPassword">忘记密码？</a>
              </div>

              <a-form-item>
                <a-button
                  type="primary"
                  html-type="submit"
                  :loading="loading"
                  block
                  size="large"
                  class="submit-btn"
                  :class="{ 'btn-loading': loading }"
                >
                  <span v-if="!loading" class="btn-content">
                    <span>登 录</span>
                    <a-icon type="arrow-right" class="btn-arrow" />
                  </span>
                </a-button>
              </a-form-item>

              <div v-if="!isAgentLogin" class="form-footer">
                <span>还没有账户？</span>
                <a @click.prevent="switchMode('register')">立即注册</a>
              </div>
            </a-form>

            <!-- 注册表单 -->
            <a-form
              v-else
              :form="registerForm"
              @submit="handleRegister"
              key="register-form"
              class="auth-form"
            >
              <div class="input-group" :class="{ focused: focusedField === 'r-username', filled: registerValues.username }">
                <label class="field-label">用户名</label>
                <a-form-item>
                  <a-input
                    v-decorator="['username', { rules: [{ required: true, message: '请输入用户名' }, { min: 3, max: 20, message: '用户名长度为 3-20 个字符' }] }]"
                    placeholder="3-20 个字符"
                    autocomplete="username"
                    @focus="focusedField = 'r-username'"
                    @blur="handleBlur('r-username', 'register', 'username')"
                    @change="e => registerValues.username = e.target.value"
                    size="large"
                  >
                    <a-icon slot="prefix" type="user" class="input-icon" />
                  </a-input>
                </a-form-item>
              </div>

              <div class="input-group" :class="{ focused: focusedField === 'r-email', filled: registerValues.email }">
                <label class="field-label">邮箱</label>
                <a-form-item>
                  <a-input
                    v-decorator="['email', { rules: [{ required: true, message: '请输入邮箱' }, { type: 'email', message: '请输入有效的邮箱地址' }] }]"
                    placeholder="请输入常用邮箱"
                    autocomplete="email"
                    @focus="focusedField = 'r-email'"
                    @blur="handleBlur('r-email', 'register', 'email')"
                    @change="e => registerValues.email = e.target.value"
                    size="large"
                  >
                    <a-icon slot="prefix" type="mail" class="input-icon" />
                  </a-input>
                </a-form-item>
              </div>

              <div v-if="emailVerificationRequired" class="input-group code-group" :class="{ focused: focusedField === 'r-emailCode', filled: registerValues.emailCode }">
                <label class="field-label">邮箱验证码</label>
                <a-form-item>
                  <a-input
                    v-decorator="['email_code', { rules: emailCodeRules }]"
                    placeholder="请输入邮箱验证码"
                    @focus="focusedField = 'r-emailCode'"
                    @blur="handleBlur('r-emailCode', 'register', 'emailCode')"
                    @change="e => registerValues.emailCode = e.target.value"
                    size="large"
                  >
                    <a-icon slot="prefix" type="safety-certificate" class="input-icon" />
                    <a-button
                      slot="suffix"
                      type="link"
                      class="code-btn"
                      :disabled="emailCodeCountdown > 0 || sendingEmailCode"
                      :loading="sendingEmailCode"
                      @click.stop.prevent="sendRegisterEmailCode"
                    >
                      {{ emailCodeCountdown > 0 ? emailCodeCountdown + 's' : '获取验证码' }}
                    </a-button>
                  </a-input>
                </a-form-item>
              </div>

              <div class="input-group" :class="{ focused: focusedField === 'r-password', filled: registerValues.password }">
                <label class="field-label">密码</label>
                <a-form-item>
                  <a-input-password
                    v-decorator="['password', { rules: [{ required: true, message: '请输入密码' }, { min: 6, message: '密码至少 6 个字符' }, { validator: validateToNextPassword }] }]"
                    placeholder="至少 6 个字符"
                    autocomplete="new-password"
                    @focus="focusedField = 'r-password'"
                    @blur="handleBlur('r-password', 'register', 'password')"
                    @change="handlePasswordChange"
                    size="large"
                  >
                    <a-icon slot="prefix" type="lock" class="input-icon" />
                  </a-input-password>
                </a-form-item>
                <!-- 密码强度指示器 -->
                <div class="password-strength" v-if="registerValues.password">
                  <div class="strength-bars">
                    <span class="bar" :class="{ active: passwordStrength >= 1, weak: passwordStrength === 1, medium: passwordStrength === 2, strong: passwordStrength >= 3 }"></span>
                    <span class="bar" :class="{ active: passwordStrength >= 2, medium: passwordStrength === 2, strong: passwordStrength >= 3 }"></span>
                    <span class="bar" :class="{ active: passwordStrength >= 3, strong: passwordStrength >= 3 }"></span>
                  </div>
                  <span class="strength-text" :class="{ weak: passwordStrength === 1, medium: passwordStrength === 2, strong: passwordStrength >= 3 }">
                    强度：{{ strengthLabel }}
                  </span>
                </div>
              </div>

              <div class="input-group" :class="{ focused: focusedField === 'r-confirm', filled: registerValues.confirmPassword }">
                <label class="field-label">确认密码</label>
                <a-form-item>
                  <a-input-password
                    v-decorator="['confirmPassword', { rules: [{ required: true, message: '请确认密码' }, { validator: compareToFirstPassword }] }]"
                    placeholder="请再次输入密码"
                    autocomplete="new-password"
                    @focus="focusedField = 'r-confirm'"
                    @blur="handleConfirmBlur"
                    @change="e => registerValues.confirmPassword = e.target.value"
                    size="large"
                  >
                    <a-icon slot="prefix" type="safety-certificate" class="input-icon" />
                  </a-input-password>
                </a-form-item>
              </div>

              <a-form-item>
                <a-button
                  type="primary"
                  html-type="submit"
                  :loading="loading"
                  block
                  size="large"
                  class="submit-btn"
                  :class="{ 'btn-loading': loading }"
                >
                  <span v-if="!loading" class="btn-content">
                    <span>注 册</span>
                    <a-icon type="arrow-right" class="btn-arrow" />
                  </span>
                </a-button>
              </a-form-item>

              <div class="form-footer">
                <span>已有账户？</span>
                <a @click.prevent="switchMode('login')">立即登录</a>
              </div>
            </a-form>
          </transition>
        </div>
      </div>
    </div>

    <a-modal
      title="找回密码"
      :visible="forgotVisible"
      :confirm-loading="forgotLoading"
      :ok-text="forgotStep === 'identity' ? '下一步' : '重置密码'"
      cancel-text="取消"
      :mask-closable="false"
      :closable="!forgotLoading"
      centered
      wrapClassName="forgot-password-modal"
      @ok="handleForgotPassword"
      @cancel="closeForgotPassword"
    >
      <a-form :form="forgotForm" layout="vertical" class="forgot-form">
        <div class="forgot-step-tip">
          <span v-if="forgotStep === 'identity'">请输入账号和绑定邮箱以验证身份</span>
          <span v-else>请向绑定邮箱发送验证码，再输入验证码和新密码</span>
          <a v-if="forgotStep === 'reset'" @click.prevent="resetForgotIdentityStep">修改账号或邮箱</a>
        </div>
        <a-form-item label="账号">
          <a-input
            v-decorator="['username', { rules: [{ required: true, message: '请输入账号' }] }]"
            placeholder="请输入注册账号"
            size="large"
            :disabled="forgotStep === 'reset'"
          >
            <a-icon slot="prefix" type="user" />
          </a-input>
        </a-form-item>
        <a-form-item label="邮箱">
          <a-input
            v-decorator="['email', { rules: [{ required: true, message: '请输入邮箱' }, { type: 'email', message: '请输入有效的邮箱地址' }] }]"
            placeholder="请输入注册邮箱"
            size="large"
            :disabled="forgotStep === 'reset'"
          >
            <a-icon slot="prefix" type="mail" />
          </a-input>
        </a-form-item>
        <a-form-item v-if="forgotStep === 'reset'" label="邮箱验证码">
          <a-input
            v-decorator="['email_code', { rules: [{ required: true, pattern: /^[0-9]{6}$/, message: '请输入六位数字验证码' }] }]"
            placeholder="请输入六位数字验证码"
            size="large"
          >
            <a-icon slot="prefix" type="safety-certificate" />
            <a-button
              slot="suffix"
              type="link"
              class="forgot-code-btn"
              :disabled="forgotEmailCodeCountdown > 0 || sendingForgotEmailCode"
              :loading="sendingForgotEmailCode"
              @click.stop.prevent="sendForgotEmailCode"
            >
              {{ forgotEmailCodeCountdown > 0 ? forgotEmailCodeCountdown + 's' : '获取验证码' }}
            </a-button>
          </a-input>
        </a-form-item>
        <a-form-item v-if="forgotStep === 'reset'" label="新密码">
          <a-input-password
            v-decorator="['new_password', { rules: [{ required: true, message: '请输入新密码' }, { min: 6, message: '密码至少 6 个字符' }, { validator: validateForgotPassword }] }]"
            placeholder="请输入新的登录密码（至少 6 位）"
            size="large"
            @change="handleForgotPasswordChange"
          >
            <a-icon slot="prefix" type="lock" />
          </a-input-password>
        </a-form-item>
        <a-form-item v-if="forgotStep === 'reset'" label="确认新密码">
          <a-input-password
            v-decorator="['confirm_password', { rules: [{ required: true, message: '请再次输入新密码' }, { validator: compareForgotPassword }] }]"
            placeholder="请再次输入新的登录密码"
            size="large"
            @blur="handleForgotConfirmBlur"
          >
            <a-icon slot="prefix" type="safety-certificate" />
          </a-input-password>
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script>
import { getPublicSiteConfig } from '@/api/public'
import { forgotPassword, sendEmailCode, sendPasswordResetEmailCode, verifyForgotPasswordIdentity } from '@/api/auth'

export default {
  name: 'Login',
  data() {
    return {
      mode: 'login', // 'login' 或 'register'
      loading: false,
      forgotLoading: false,
      forgotVisible: false,
      forgotStep: 'identity',
      focusedField: null,
      confirmDirty: false,
      forgotConfirmDirty: false,
      loginValues: { username: '', password: '' },
      registerValues: { username: '', email: '', emailCode: '', password: '', confirmPassword: '' },
      forgotValues: { username: '', email: '', newPassword: '', confirmPassword: '' },
      sendingEmailCode: false,
      emailCodeCountdown: 0,
      emailCodeTimer: null,
      sendingForgotEmailCode: false,
      forgotEmailCodeCountdown: 0,
      forgotEmailCodeTimer: null,
      // 品牌区特性列表
      features: [
        { icon: 'api', title: '多模型支持', desc: '接入 GPT、Claude、Gemini 等主流模型' },
        { icon: 'dashboard', title: '智能路由', desc: '自动负载均衡，智能故障转移' },
        { icon: 'safety-certificate', title: '安全可靠', desc: '企业级安全防护，数据加密传输' }
      ],
      siteConfig: {}
    }
  },
  computed: {
    /** 计算密码强度 (1=弱, 2=中, 3=强) */
    passwordStrength() {
      const pwd = this.registerValues.password
      if (!pwd) return 0
      let score = 0
      if (pwd.length >= 6) score++
      if (/[A-Z]/.test(pwd) && /[a-z]/.test(pwd)) score++
      if (/[0-9]/.test(pwd) && /[^A-Za-z0-9]/.test(pwd)) score++
      return score
    },
    strengthLabel() {
      const labels = { 0: '', 1: '弱', 2: '中', 3: '强' }
      return labels[this.passwordStrength] || ''
    },
    isAgentLogin() {
      return this.$route.path === '/agents/login'
    },
    welcomeTitle() {
      if (this.isAgentLogin) return '代理后台登录'
      return this.mode === 'login' ? '欢迎回来' : '创建账户'
    },
    welcomeSubtitle() {
      if (this.isAgentLogin) return '登录代理账号以管理用户、套餐和站点配置'
      return this.mode === 'login' ? '登录您的账户以继续使用服务' : '注册新账户，开始您的 AI 之旅'
    },
    emailVerificationRequired() {
      return this.siteConfig.email_verification_required !== false
    },
    emailCodeRules() {
      if (!this.emailVerificationRequired) return []
      return [
        { required: true, message: '请输入邮箱验证码' },
        { min: 4, max: 12, message: '验证码格式不正确' }
      ]
    }
  },
  beforeCreate() {
    this.loginForm = this.$form.createForm(this, { name: 'login' })
    this.registerForm = this.$form.createForm(this, { name: 'register' })
    this.forgotForm = this.$form.createForm(this, { name: 'forgot_password' })
  },
  mounted() {
    // 根据路由判断初始模式
    if (this.$route.path === '/register' && !this.isAgentLogin) {
      this.mode = 'register'
    } else {
      this.mode = 'login'
    }
    this.fetchSiteConfig()
  },
  beforeDestroy() {
    if (this.emailCodeTimer) {
      clearInterval(this.emailCodeTimer)
    }
    if (this.forgotEmailCodeTimer) {
      clearInterval(this.forgotEmailCodeTimer)
    }
  },
  methods: {
    /** 切换登录/注册模式 */
    switchMode(newMode) {
      if (this.isAgentLogin && newMode !== 'login') return
      if (this.mode === newMode) return
      this.mode = newMode
      this.focusedField = null
      // 更新路由路径（不刷新页面）
      const targetPath = newMode === 'login' ? '/login' : '/register'
      if (this.$route.path !== targetPath) {
        this.$router.replace({ path: targetPath, query: this.$route.query })
      }
    },
    handleBlur(fieldKey, formType, fieldName) {
      const form = formType === 'login' ? this.loginForm : this.registerForm
      const values = formType === 'login' ? this.loginValues : this.registerValues
      const val = form.getFieldValue(fieldName)
      values[fieldName] = val || ''
      if (this.focusedField === fieldKey) {
        this.focusedField = null
      }
    },
    handleConfirmBlur(e) {
      const value = e.target.value
      this.confirmDirty = this.confirmDirty || !!value
      this.registerValues.confirmPassword = value || ''
      if (this.focusedField === 'r-confirm') {
        this.focusedField = null
      }
    },
    handlePasswordChange(e) {
      this.registerValues.password = e.target.value
    },
    sendRegisterEmailCode() {
      this.registerForm.validateFields(['email'], (err, values) => {
        if (err) return
        this.sendingEmailCode = true
        sendEmailCode(values.email)
          .then(() => {
            this.$message.success('验证码已发送')
            this.emailCodeCountdown = 60
            if (this.emailCodeTimer) clearInterval(this.emailCodeTimer)
            this.emailCodeTimer = setInterval(() => {
              this.emailCodeCountdown -= 1
              if (this.emailCodeCountdown <= 0) {
                clearInterval(this.emailCodeTimer)
                this.emailCodeTimer = null
              }
            }, 1000)
          })
          .catch((error) => {
            const msg =
              (error.response && error.response.data && error.response.data.message) ||
              error.message ||
              '验证码发送失败'
            this.$message.error(msg)
          })
          .finally(() => {
            this.sendingEmailCode = false
          })
      })
    },
    validateToNextPassword(rule, value, callback) {
      if (value && this.confirmDirty) {
        this.registerForm.validateFields(['confirmPassword'], { force: true })
      }
      callback()
    },
    compareToFirstPassword(rule, value, callback) {
      if (value && value !== this.registerForm.getFieldValue('password')) {
        callback('两次输入的密码不一致')
      } else {
        callback()
      }
    },
    handleForgotPasswordChange(e) {
      this.forgotValues.newPassword = e.target.value
    },
    handleForgotConfirmBlur(e) {
      const value = e.target.value
      this.forgotConfirmDirty = this.forgotConfirmDirty || !!value
      this.forgotValues.confirmPassword = value || ''
    },
    validateForgotPassword(rule, value, callback) {
      if (value && this.forgotConfirmDirty) {
        this.forgotForm.validateFields(['confirm_password'], { force: true })
      }
      callback()
    },
    compareForgotPassword(rule, value, callback) {
      if (value && value !== this.forgotForm.getFieldValue('new_password')) {
        callback('两次输入的密码不一致')
      } else {
        callback()
      }
    },
    openForgotPassword() {
      this.forgotVisible = true
      this.forgotStep = 'identity'
      this.$nextTick(() => {
        const username = this.loginForm.getFieldValue('username') || this.loginValues.username || ''
        this.forgotForm.setFieldsValue({ username })
      })
    },
    resetForgotIdentityStep() {
      this.forgotStep = 'identity'
      this.forgotConfirmDirty = false
      this.forgotValues.newPassword = ''
      this.forgotValues.confirmPassword = ''
      this.forgotEmailCodeCountdown = 0
      if (this.forgotEmailCodeTimer) {
        clearInterval(this.forgotEmailCodeTimer)
        this.forgotEmailCodeTimer = null
      }
      this.$nextTick(() => {
        this.forgotForm.setFieldsValue({
          email_code: undefined,
          new_password: undefined,
          confirm_password: undefined
        })
      })
    },
    closeForgotPassword() {
      if (this.forgotLoading) return
      this.forgotVisible = false
      this.forgotStep = 'identity'
      this.forgotConfirmDirty = false
      this.forgotEmailCodeCountdown = 0
      if (this.forgotEmailCodeTimer) {
        clearInterval(this.forgotEmailCodeTimer)
        this.forgotEmailCodeTimer = null
      }
      this.forgotValues = { username: '', email: '', newPassword: '', confirmPassword: '' }
      this.forgotForm.resetFields()
    },
    sendForgotEmailCode() {
      const email = this.forgotForm.getFieldValue('email') || this.forgotValues.email
      const username = this.forgotForm.getFieldValue('username') || this.forgotValues.username
      if (!username) {
        this.$message.error('请先填写账号')
        return
      }
      if (!email) {
        this.$message.error('请先填写邮箱')
        return
      }
      this.sendingForgotEmailCode = true
      sendPasswordResetEmailCode(username, email)
        .then(() => {
          this.$message.success('如果账号与绑定邮箱匹配，您将收到验证码')
          this.forgotEmailCodeCountdown = 60
          if (this.forgotEmailCodeTimer) clearInterval(this.forgotEmailCodeTimer)
          this.forgotEmailCodeTimer = setInterval(() => {
            this.forgotEmailCodeCountdown -= 1
            if (this.forgotEmailCodeCountdown <= 0) {
              clearInterval(this.forgotEmailCodeTimer)
              this.forgotEmailCodeTimer = null
            }
          }, 1000)
        })
        .catch((error) => {
          const msg =
            (error.response && error.response.data && error.response.data.message) ||
            error.message ||
            '验证码发送失败'
          this.$message.error(msg)
        })
        .finally(() => {
          this.sendingForgotEmailCode = false
        })
    },
    handleForgotPassword() {
      this.forgotForm.validateFields((err, values) => {
        if (err) return
        this.forgotLoading = true
        const action = this.forgotStep === 'identity'
          ? verifyForgotPasswordIdentity({
            username: values.username,
            email: values.email
          })
          : forgotPassword({
            username: values.username,
            email: values.email,
            email_code: values.email_code,
            new_password: values.new_password
          })
        action
          .then(() => {
            if (this.forgotStep === 'identity') {
              this.forgotValues.username = values.username || ''
              this.forgotValues.email = values.email || ''
              this.forgotStep = 'reset'
              this.$message.info('请发送并填写邮箱验证码')
              return
            }
            this.$message.success('密码已重置，请使用新密码登录')
            this.loginForm.setFieldsValue({
              username: values.username,
              password: ''
            })
            this.loginValues.username = values.username || ''
            this.loginValues.password = ''
            this.forgotVisible = false
            this.forgotStep = 'identity'
            this.forgotConfirmDirty = false
            this.forgotEmailCodeCountdown = 0
            if (this.forgotEmailCodeTimer) {
              clearInterval(this.forgotEmailCodeTimer)
              this.forgotEmailCodeTimer = null
            }
            this.forgotValues = { username: '', email: '', newPassword: '', confirmPassword: '' }
            this.forgotForm.resetFields()
            this.switchMode('login')
          })
          .catch((error) => {
            const msg =
              (error.response && error.response.data && error.response.data.message) ||
              error.message ||
              (this.forgotStep === 'identity' ? '身份校验失败，请重试' : '密码找回失败，请重试')
            this.$message.error(msg)
          })
          .finally(() => {
            this.forgotLoading = false
          })
      })
    },

    /** 登录提交 */
    handleLogin(e) {
      e.preventDefault()
      this.loginForm.validateFields((err, values) => {
        if (err) return
        this.loading = true
        this.$store
          .dispatch('login', values)
          .then(() => {
            const user = this.$store.state.user
            if (this.isAgentLogin && (!user || user.role !== 'agent')) {
              this.$store.dispatch('logout')
              this.$message.error('当前账号不是代理账号')
              return
            }
            this.$message.success('登录成功')
            const redirect = this.$route.query.redirect
            if (user && user.role === 'admin') {
              this.$router.push(redirect || '/admin/dashboard')
            } else if (user && user.role === 'agent') {
              this.$router.push(redirect || '/agent/workbench')
            } else {
              this.$router.push(redirect || '/user/dashboard')
            }
          })
          .catch((error) => {
            const msg =
              (error.response && error.response.data && error.response.data.message) ||
              error.message ||
              '登录失败，请重试'
            this.$message.error(msg)
          })
          .finally(() => {
            this.loading = false
          })
      })
    },

    /** 注册提交 */
    handleRegister(e) {
      e.preventDefault()
      this.registerForm.validateFields((err, values) => {
        if (err) return
        this.loading = true
        const payload = {
          username: values.username,
          email: values.email,
          password: values.password
        }
        if (this.emailVerificationRequired) {
          payload.email_code = values.email_code
        }
        if (this.$route.query && this.$route.query.invite_code) {
          payload.invite_code = this.$route.query.invite_code
        }
        this.$store
          .dispatch('register', payload)
          .then(() => {
            this.$message.success('注册成功！请登录。')
            this.switchMode('login')
          })
          .catch((error) => {
            const msg =
              (error.response && error.response.data && error.response.data.message) ||
              error.message ||
              '注册失败，请重试'
            this.$message.error(msg)
          })
          .finally(() => {
            this.loading = false
          })
      })
    },
    async fetchSiteConfig() {
      try {
        const res = await getPublicSiteConfig()
        this.siteConfig = res.data || {}
      } catch (e) {
        this.siteConfig = {}
      }
    }
  }
}
</script>

<style lang="less" scoped>
/* =============================================
   全局页面：Apple iOS 静谧浅色毛玻璃登录画布
   ============================================= */
.auth-page {
  width: 100%;
  min-height: 100vh;
  min-height: 100dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 28px 20px;
  padding-top: ~"max(28px, env(safe-area-inset-top))";
  padding-bottom: ~"max(28px, env(safe-area-inset-bottom))";
  background: var(--ios-canvas-bg, #eef2f7);
  overflow-y: auto;
  overflow-x: hidden;
  position: relative;
  font-family: var(--ios-font-sans, -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'PingFang SC', 'Helvetica Neue', sans-serif);
  -webkit-font-smoothing: antialiased;
}

/* 静态环境光弥散层（纯 radial-gradient，零 GPU 动画开销） */
.bg-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
  background:
    radial-gradient(62% 54% at 12% 10%, rgba(0, 122, 255, 0.14) 0%, rgba(0, 122, 255, 0) 70%),
    radial-gradient(56% 52% at 90% 88%, rgba(88, 86, 214, 0.12) 0%, rgba(88, 86, 214, 0) 70%),
    radial-gradient(48% 44% at 84% 12%, rgba(50, 173, 230, 0.10) 0%, rgba(50, 173, 230, 0) 68%),
    linear-gradient(160deg, #f5f7fb 0%, #eaf0f8 52%, #edf1f8 100%);
}

.ambient-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.glow-blue {
  width: 560px;
  height: 560px;
  top: -180px;
  left: -140px;
  background: radial-gradient(circle, rgba(0, 122, 255, 0.16) 0%, rgba(0, 122, 255, 0) 68%);
}

.glow-indigo {
  width: 520px;
  height: 520px;
  bottom: -180px;
  right: -120px;
  background: radial-gradient(circle, rgba(88, 86, 214, 0.13) 0%, rgba(88, 86, 214, 0) 68%);
}

.glow-cyan {
  width: 400px;
  height: 400px;
  top: 28%;
  left: 52%;
  background: radial-gradient(circle, rgba(50, 173, 230, 0.09) 0%, rgba(50, 173, 230, 0) 70%);
}

/* =============================================
   主容器 — 双栏轻量毛玻璃面板（页面唯一 blur 表面）
   ============================================= */
.auth-container {
  position: relative;
  z-index: 1;
  display: flex;
  width: 100%;
  max-width: 900px;
  min-height: 568px;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(16px) saturate(165%);
  -webkit-backdrop-filter: blur(16px) saturate(165%);
  border: 1px solid rgba(255, 255, 255, 0.92);
  border-radius: 26px;
  box-shadow:
    0 24px 60px -24px rgba(15, 23, 42, 0.16),
    0 4px 16px -4px rgba(15, 23, 42, 0.06),
    inset 0 1px 0 rgba(255, 255, 255, 0.95);
  overflow: hidden;
  animation: container-enter 0.36s cubic-bezier(0.22, 1, 0.36, 1) both;
}

/* =============================================
   左侧品牌面板
   ============================================= */
.brand-panel {
  flex: 0 0 384px;
  padding: 42px 36px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  background: linear-gradient(165deg, rgba(240, 246, 255, 0.85) 0%, rgba(248, 250, 253, 0.72) 55%, rgba(242, 245, 252, 0.82) 100%);
  border-right: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.12));
}

.brand-content {
  position: relative;
  z-index: 1;
}

.brand-header {
  margin-bottom: 32px;
}

.brand-logo {
  margin-bottom: 20px;
}

.logo-badge {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  background: linear-gradient(180deg, #1a8cff 0%, #007aff 100%);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.36),
    0 10px 24px -8px rgba(0, 122, 255, 0.48);

  /deep/ .anticon {
    font-size: 26px;
    color: #ffffff;
  }
}

.brand-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--ios-label-primary, #1c1c1e);
  margin: 0 0 8px;
  letter-spacing: -0.02em;
  line-height: 1.25;
}

.brand-subtitle {
  font-size: 13.5px;
  color: var(--ios-label-tertiary, #6e6e73);
  margin: 0;
  line-height: 1.65;
}

/* 特性列表：iOS 白瓷内嵌分组卡 */
.features {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.feature-item {
  display: flex;
  align-items: flex-start;
  gap: 13px;
  padding: 13px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.78);
  border: 0.5px solid rgba(60, 60, 67, 0.08);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9), 0 2px 8px -4px rgba(15, 23, 42, 0.05);
  transition: transform 0.18s ease, background-color 0.18s ease, border-color 0.18s ease;

  &:hover {
    background: rgba(255, 255, 255, 0.96);
    border-color: rgba(0, 122, 255, 0.18);
    transform: translateY(-1px);
  }
}

.feature-icon {
  flex-shrink: 0;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));

  /deep/ .anticon {
    font-size: 16px;
    color: var(--ios-blue, #007aff);
  }

  &.tone-1 {
    background: var(--ios-green-tint, rgba(52, 199, 89, 0.13));

    /deep/ .anticon {
      color: var(--ios-green, #248a3d);
    }
  }

  &.tone-2 {
    background: var(--ios-indigo-tint, rgba(88, 86, 214, 0.11));

    /deep/ .anticon {
      color: var(--ios-indigo, #5856d6);
    }
  }
}

.feature-text {
  min-width: 0;

  h3 {
    font-size: 13.5px;
    font-weight: 600;
    color: var(--ios-label-primary, #1c1c1e);
    margin: 0 0 2px;
    line-height: 1.4;
  }

  p {
    font-size: 12px;
    color: var(--ios-label-tertiary, #6e6e73);
    margin: 0;
    line-height: 1.5;
  }
}

.brand-footer {
  position: relative;
  z-index: 1;
  margin-top: 24px;
  font-size: 12px;
  color: var(--ios-label-quaternary, #8e8e93);
}

/* =============================================
   右侧表单面板
   ============================================= */
.form-panel {
  flex: 1;
  min-width: 0;
  padding: 40px 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.52);
}

.form-wrapper {
  width: 100%;
  max-width: 368px;
}

/* =============================================
   原生 iOS 分段控制器（Segmented Control）
   ============================================= */
.auth-tabs {
  position: relative;
  display: flex;
  margin-bottom: 26px;
  background: rgba(118, 118, 128, 0.12);
  border-radius: 11px;
  padding: 3px;
}

.tab-btn {
  flex: 1;
  height: 36px;
  padding: 0 12px;
  background: transparent;
  border: none;
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  position: relative;
  z-index: 1;
  transition: color 0.2s ease;
  outline: none;

  &.active {
    color: var(--ios-label-primary, #1c1c1e);
    font-weight: 600;
  }

  &:hover:not(.active) {
    color: var(--ios-label-secondary, #3a3a3c);
  }
}

.tab-indicator {
  position: absolute;
  top: 3px;
  left: 3px;
  width: ~"calc(50% - 3px)";
  height: ~"calc(100% - 6px)";
  background: #ffffff;
  border-radius: 8.5px;
  transition: transform 0.26s cubic-bezier(0.32, 0.72, 0, 1);
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.10), 0 0 0 0.5px rgba(15, 23, 42, 0.05);

  &.at-register {
    transform: translateX(100%);
  }

  &.is-single {
    width: ~"calc(100% - 6px)";
    transform: none;
  }
}

/* =============================================
   欢迎文字
   ============================================= */
.welcome-text {
  margin-bottom: 22px;

  h2 {
    font-size: 22px;
    font-weight: 700;
    color: var(--ios-label-primary, #1c1c1e);
    margin: 0 0 6px;
    letter-spacing: -0.02em;
  }

  p {
    font-size: 13px;
    color: var(--ios-label-tertiary, #6e6e73);
    margin: 0;
    line-height: 1.5;
  }
}

/* =============================================
   表单字段（静态顶部标签，杜绝自动填充与校验文字重叠）
   ============================================= */
.auth-form {
  /deep/ .ant-form-item {
    margin-bottom: 0;
  }
}

.input-group {
  margin-bottom: 16px;

  .field-label {
    display: block;
    margin-bottom: 6px;
    font-size: 12.5px;
    font-weight: 500;
    color: var(--ios-label-secondary, #3a3a3c);
    transition: color 0.18s ease;
  }

  &.focused .field-label {
    color: var(--ios-blue, #007aff);
  }

  /deep/ .ant-input,
  /deep/ .ant-input-password .ant-input {
    background: rgba(255, 255, 255, 0.90);
    border: 1px solid rgba(60, 60, 67, 0.15);
    border-radius: 12px !important;
    color: var(--ios-label-primary, #1c1c1e);
    height: 44px;
    padding: 0 14px 0 38px;
    font-size: 14px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8);
    transition: border-color 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;

    &::placeholder {
      color: var(--ios-label-quaternary, #8e8e93);
    }

    &:hover {
      border-color: rgba(60, 60, 67, 0.28);
      background: #ffffff;
    }

    &:focus,
    &.ant-input-focused {
      background: #ffffff;
      border-color: var(--ios-blue, #007aff);
      box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.14);
    }
  }

  .input-icon {
    color: var(--ios-label-quaternary, #8e8e93);
    font-size: 15px;
    transition: color 0.18s ease;
  }

  &.focused .input-icon {
    color: var(--ios-blue, #007aff);
  }

  /deep/ .ant-input-prefix {
    left: 13px;
  }

  /deep/ .ant-input-suffix {
    right: 12px;
    color: var(--ios-label-quaternary, #8e8e93);

    .anticon {
      color: var(--ios-label-quaternary, #8e8e93);

      &:hover {
        color: var(--ios-label-secondary, #3a3a3c);
      }
    }
  }

  &.code-group /deep/ .ant-input {
    padding-right: 98px;
  }

  .code-btn {
    height: 28px;
    padding: 0 6px;
    color: var(--ios-blue, #007aff);
    font-size: 12.5px;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
    border-radius: 6px;

    &:hover:not(:disabled) {
      background: rgba(0, 122, 255, 0.08);
      color: var(--ios-blue-hover, #0066d6);
    }

    &:disabled {
      color: var(--ios-label-quaternary, #8e8e93);
    }
  }

  /deep/ .ant-form-explain {
    color: var(--ios-red, #d70015);
    font-size: 12px;
    margin-top: 5px;
    padding-left: 2px;
    line-height: 1.4;
  }
}

/* =============================================
   密码强度指示器
   ============================================= */
.password-strength {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
  padding-left: 2px;
}

.strength-bars {
  display: flex;
  gap: 4px;
}

.bar {
  width: 36px;
  height: 3.5px;
  border-radius: 999px;
  background: rgba(60, 60, 67, 0.12);
  transition: background-color 0.2s ease;

  &.active.weak {
    background: #ff3b30;
  }
  &.active.medium {
    background: #ff9500;
  }
  &.active.strong {
    background: #34c759;
  }
}

.strength-text {
  font-size: 11.5px;
  font-weight: 500;

  &.weak { color: #d70015; }
  &.medium { color: #c96a00; }
  &.strong { color: #248a3d; }
}

/* =============================================
   登录辅助操作
   ============================================= */
.login-actions {
  display: flex;
  justify-content: flex-end;
  margin: -6px 0 18px;

  a {
    color: var(--ios-blue, #007aff);
    font-size: 13px;
    font-weight: 500;
    text-decoration: none;
    transition: color 0.16s ease;

    &:hover {
      color: var(--ios-blue-hover, #0066d6);
    }
  }
}

/* =============================================
   提交按钮（Apple 系统蓝主操作按钮）
   ============================================= */
.submit-btn {
  margin-top: 4px;
  height: 46px !important;
  border-radius: 12px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  border: none !important;
  background: var(--ios-blue, #007aff) !important;
  color: #ffffff !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 8px 20px -8px rgba(0, 122, 255, 0.55) !important;
  transition: background-color 0.18s ease, box-shadow 0.18s ease, transform 0.14s ease !important;

  .btn-content {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    letter-spacing: 2px;
  }

  .btn-arrow {
    font-size: 14px;
    transition: transform 0.18s ease;
  }

  &:hover {
    background: var(--ios-blue-hover, #0066d6) !important;
    transform: translateY(-1px);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 12px 26px -8px rgba(0, 122, 255, 0.62) !important;

    .btn-arrow {
      transform: translateX(3px);
    }
  }

  &:active {
    transform: scale(0.985);
    box-shadow: 0 4px 12px -4px rgba(0, 122, 255, 0.45) !important;
  }

  &.btn-loading {
    opacity: 0.88;
  }
}

/* =============================================
   表单底部切换链接
   ============================================= */
.form-footer {
  text-align: center;
  margin-top: 20px;
  font-size: 13px;
  color: var(--ios-label-tertiary, #6e6e73);

  a {
    color: var(--ios-blue, #007aff);
    font-weight: 600;
    margin-left: 4px;
    cursor: pointer;
    text-decoration: none;
    transition: color 0.16s ease;

    &:hover {
      color: var(--ios-blue-hover, #0066d6);
    }
  }
}

/* =============================================
   找回密码弹窗内样式（外框由全局 iOS 主题统一接管）
   ============================================= */
.forgot-step-tip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.08));
  color: var(--ios-label-secondary, #3a3a3c);
  font-size: 13px;
  line-height: 1.5;

  a {
    flex-shrink: 0;
    color: var(--ios-blue, #007aff);
    font-weight: 500;
    text-decoration: none;

    &:hover {
      color: var(--ios-blue-hover, #0066d6);
    }
  }
}

.forgot-form {
  /deep/ .ant-form-item {
    margin-bottom: 14px;
  }

  /deep/ .ant-form-item-label {
    padding-bottom: 4px;

    > label {
      font-size: 12.5px;
      font-weight: 500;
      color: var(--ios-label-secondary, #3a3a3c);
    }
  }

  .forgot-code-btn {
    height: 28px;
    padding: 0 6px;
    color: var(--ios-blue, #007aff);
    font-size: 12.5px;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
  }
}

/* =============================================
   轻量过渡动画
   ============================================= */
.text-fade-enter-active,
.text-fade-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}
.text-fade-enter {
  opacity: 0;
  transform: translateY(-4px);
}
.text-fade-leave-to {
  opacity: 0;
  transform: translateY(4px);
}

.form-slide-enter-active {
  transition: opacity 0.22s ease, transform 0.22s cubic-bezier(0.22, 1, 0.36, 1);
}
.form-slide-leave-active {
  transition: opacity 0.14s ease;
}
.form-slide-enter {
  opacity: 0;
  transform: translateY(8px);
}
.form-slide-leave-to {
  opacity: 0;
}

@keyframes container-enter {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.985);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

/* =============================================
   响应式与移动端适配
   ============================================= */
@media (max-width: 900px) {
  .auth-page {
    align-items: flex-start;
    padding: 20px 14px;
    padding-top: ~"max(24px, env(safe-area-inset-top))";
    padding-bottom: ~"max(28px, env(safe-area-inset-bottom))";
  }

  .auth-container {
    flex-direction: column;
    max-width: 440px;
    min-height: auto;
    margin: auto 0;
    border-radius: 22px;
  }

  .brand-panel {
    flex: none;
    padding: 22px 22px 18px;
    border-right: none;
    border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.12));
  }

  .brand-header {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 0;
  }

  .brand-logo {
    margin-bottom: 0;
    flex-shrink: 0;
  }

  .logo-badge {
    width: 46px;
    height: 46px;
    border-radius: 13px;

    /deep/ .anticon {
      font-size: 22px;
    }
  }

  .brand-title {
    font-size: 19px;
    margin-bottom: 3px;
  }

  .brand-subtitle {
    font-size: 12.5px;
    line-height: 1.45;
  }

  .features,
  .brand-footer {
    display: none;
  }

  .form-panel {
    padding: 22px 22px 26px;
    background: rgba(255, 255, 255, 0.68);
  }

  .form-wrapper {
    max-width: 100%;
  }

  .auth-tabs {
    margin-bottom: 20px;
  }

  .welcome-text {
    margin-bottom: 18px;

    h2 {
      font-size: 20px;
    }
  }
}

@media (max-width: 480px) {
  .auth-page {
    padding: 14px 12px;
    padding-top: ~"max(18px, env(safe-area-inset-top))";
    padding-bottom: ~"max(24px, env(safe-area-inset-bottom))";
  }

  .auth-container {
    border-radius: 20px;
  }

  .brand-panel {
    padding: 18px 18px 16px;
  }

  .form-panel {
    padding: 18px 18px 24px;
  }

  /* 防止 iOS Safari 聚焦输入框时触发页面自动缩放 */
  .input-group /deep/ .ant-input,
  .input-group /deep/ .ant-input-password .ant-input {
    font-size: 16px;
    height: 44px;
  }

  .forgot-step-tip {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .auth-container,
  .tab-indicator,
  .feature-item,
  .submit-btn,
  .text-fade-enter-active,
  .text-fade-leave-active,
  .form-slide-enter-active,
  .form-slide-leave-active {
    animation: none !important;
    transition: none !important;
  }
}
</style>
