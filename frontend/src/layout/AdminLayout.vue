<template>
  <a-layout id="admin-layout" class="ios-layout">
    <!-- 桌面端：光学瓷白毛玻璃侧栏（24 项菜单按业务清晰分为 6 组） -->
    <a-layout-sider
      v-if="!isMobile"
      v-model="collapsed"
      collapsible
      :trigger="null"
      :width="248"
      :collapsed-width="76"
      class="ios-sider"
    >
      <!-- Logo 区域 -->
      <div class="sider-brand" :class="{ 'is-collapsed': collapsed }" @click="handleMenuClick({ key: '/admin/dashboard' })">
        <div class="brand-icon-wrap">
          <img :src="require('@/assets/brand-logo.png')" class="brand-img" alt="logo" />
        </div>
        <div v-if="!collapsed" class="brand-text-wrap">
          <div class="brand-text-col">
            <span class="brand-name">AI 模型中转</span>
            <span class="brand-sub">Control Plane</span>
          </div>
          <span class="admin-pill">ADMIN</span>
        </div>
      </div>

      <!-- ⌘K 快速跳转触发器（24 项管理页面一键直达） -->
      <div v-if="!collapsed" class="sider-search-wrap">
        <button type="button" class="sider-search-btn" @click="openQuickJump">
          <span class="sider-search-left">
            <a-icon type="search" />
            <span>快速检索菜单...</span>
          </span>
          <kbd class="sider-kbd">⌘K</kbd>
        </button>
      </div>

      <!-- 菜单区域 -->
      <div class="sider-menu-scroll">
        <a-menu
          theme="light"
          mode="inline"
          :selectedKeys="selectedKeys"
          @click="handleMenuClick"
          class="ios-menu"
        >
          <a-menu-item-group v-if="!collapsed" key="ag-overview" title="概览与工具">
            <a-menu-item key="/admin/dashboard"><a-icon type="dashboard" /><span>仪表盘</span></a-menu-item>
            <a-menu-item key="/admin/chat"><a-icon type="robot" /><span>AI 对话</span></a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/admin/dashboard"><a-icon type="dashboard" /><span>仪表盘</span></a-menu-item>
            <a-menu-item key="/admin/chat"><a-icon type="robot" /><span>AI 对话</span></a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="ag-routing" title="模型与路由">
            <a-menu-item key="/admin/channels"><a-icon type="cloud-server" /><span>渠道管理</span></a-menu-item>
            <a-menu-item key="/admin/models"><a-icon type="api" /><span>模型管理</span></a-menu-item>
            <a-menu-item key="/admin/model-groups"><a-icon type="branches" /><span>模型分组</span></a-menu-item>
            <a-menu-item key="/admin/health"><a-icon type="heart" /><span>健康监控</span></a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/admin/channels"><a-icon type="cloud-server" /><span>渠道管理</span></a-menu-item>
            <a-menu-item key="/admin/models"><a-icon type="api" /><span>模型管理</span></a-menu-item>
            <a-menu-item key="/admin/model-groups"><a-icon type="branches" /><span>模型分组</span></a-menu-item>
            <a-menu-item key="/admin/health"><a-icon type="heart" /><span>健康监控</span></a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="ag-users" title="用户与代理">
            <a-menu-item key="/admin/users"><a-icon type="team" /><span>用户管理</span></a-menu-item>
            <a-menu-item key="/admin/agents"><a-icon type="apartment" /><span>代理管理</span></a-menu-item>
            <a-menu-item key="/admin/agent-assets"><a-icon type="wallet" /><span>代理资产</span></a-menu-item>
            <a-menu-item key="/admin/agent-settlements"><a-icon type="account-book" /><span>代理结算</span></a-menu-item>
            <a-menu-item key="/admin/agent-cash"><a-icon type="bank" /><span>代理提现</span></a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/admin/users"><a-icon type="team" /><span>用户管理</span></a-menu-item>
            <a-menu-item key="/admin/agents"><a-icon type="apartment" /><span>代理管理</span></a-menu-item>
            <a-menu-item key="/admin/agent-assets"><a-icon type="wallet" /><span>代理资产</span></a-menu-item>
            <a-menu-item key="/admin/agent-settlements"><a-icon type="account-book" /><span>代理结算</span></a-menu-item>
            <a-menu-item key="/admin/agent-cash"><a-icon type="bank" /><span>代理提现</span></a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="ag-commerce" title="商业与套餐">
            <a-menu-item key="/admin/payment-orders"><a-icon type="transaction" /><span>支付明细</span></a-menu-item>
            <a-menu-item key="/admin/subscription"><a-icon type="crown" /><span>套餐管理</span></a-menu-item>
            <a-menu-item key="/admin/subscription-sales"><a-icon type="pay-circle" /><span>套餐销售</span></a-menu-item>
            <a-menu-item key="/admin/redemption"><a-icon type="gift" /><span>兑换码管理</span></a-menu-item>
            <a-menu-item key="/admin/promotions"><a-icon type="share-alt" /><span>推广记录</span></a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/admin/payment-orders"><a-icon type="transaction" /><span>支付明细</span></a-menu-item>
            <a-menu-item key="/admin/subscription"><a-icon type="crown" /><span>套餐管理</span></a-menu-item>
            <a-menu-item key="/admin/subscription-sales"><a-icon type="pay-circle" /><span>套餐销售</span></a-menu-item>
            <a-menu-item key="/admin/redemption"><a-icon type="gift" /><span>兑换码管理</span></a-menu-item>
            <a-menu-item key="/admin/promotions"><a-icon type="share-alt" /><span>推广记录</span></a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="ag-audit" title="日志与风控">
            <a-menu-item key="/admin/logs"><a-icon type="file-text" /><span>请求日志</span></a-menu-item>
            <a-menu-item key="/admin/agent-logs"><a-icon type="cluster" /><span>代理日志</span></a-menu-item>
            <a-menu-item key="/admin/cache-simulation"><a-icon type="thunderbolt" /><span>模拟缓存</span></a-menu-item>
            <a-menu-item key="/admin/security-risks"><a-icon type="safety" /><span>安全风控</span></a-menu-item>
            <a-menu-item key="/admin/ranking"><a-icon type="trophy" /><span>使用排行</span></a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/admin/logs"><a-icon type="file-text" /><span>请求日志</span></a-menu-item>
            <a-menu-item key="/admin/agent-logs"><a-icon type="cluster" /><span>代理日志</span></a-menu-item>
            <a-menu-item key="/admin/cache-simulation"><a-icon type="thunderbolt" /><span>模拟缓存</span></a-menu-item>
            <a-menu-item key="/admin/security-risks"><a-icon type="safety" /><span>安全风控</span></a-menu-item>
            <a-menu-item key="/admin/ranking"><a-icon type="trophy" /><span>使用排行</span></a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="ag-system" title="系统运营">
            <a-menu-item key="/admin/config"><a-icon type="setting" /><span>系统配置</span></a-menu-item>
            <a-menu-item key="/admin/price-adjustments"><a-icon type="dollar" /><span>价格调控</span></a-menu-item>
            <a-menu-item key="/admin/announcements"><a-icon type="notification" /><span>公告管理</span></a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/admin/config"><a-icon type="setting" /><span>系统配置</span></a-menu-item>
            <a-menu-item key="/admin/price-adjustments"><a-icon type="dollar" /><span>价格调控</span></a-menu-item>
            <a-menu-item key="/admin/announcements"><a-icon type="notification" /><span>公告管理</span></a-menu-item>
          </template>
        </a-menu>
      </div>

      <!-- 底部管理员信息 -->
      <div class="sider-footer" v-if="!collapsed">
        <div class="sider-user-card" @click="$router.push('/admin/profile')">
          <div class="sider-avatar-wrap">
            <a-avatar size="small" icon="user" class="ios-avatar-admin" />
            <span class="sider-online-dot"></span>
          </div>
          <div class="sider-user-meta">
            <div class="sider-username">{{ username }}</div>
            <div class="sider-user-sub">平台管理员</div>
          </div>
          <a-icon type="right" class="sider-arrow" />
        </div>
      </div>
    </a-layout-sider>

    <!-- 手机端：侧滑抽屉 -->
    <a-drawer
      v-if="isMobile"
      placement="left"
      :width="284"
      :visible="mobileDrawerVisible"
      :closable="false"
      :bodyStyle="{ padding: 0, height: '100%', display: 'flex', flexDirection: 'column' }"
      wrapClassName="ios-mobile-nav-drawer"
      @close="mobileDrawerVisible = false"
    >
      <div class="drawer-brand-bar">
        <div class="drawer-brand-left">
          <div class="brand-icon-wrap">
            <img :src="require('@/assets/brand-logo.png')" class="brand-img" alt="logo" />
          </div>
          <span class="brand-name">管理后台</span>
          <span class="admin-pill">ADMIN</span>
        </div>
        <button type="button" class="drawer-close-btn" aria-label="关闭菜单" @click="mobileDrawerVisible = false">
          <a-icon type="close" />
        </button>
      </div>

      <div class="sider-menu-scroll">
        <a-menu
          theme="light"
          mode="inline"
          :selectedKeys="selectedKeys"
          @click="handleMenuClick"
          class="ios-menu"
        >
          <a-menu-item-group key="mag-overview" title="概览与工具">
            <a-menu-item key="/admin/dashboard"><a-icon type="dashboard" /><span>仪表盘</span></a-menu-item>
            <a-menu-item key="/admin/chat"><a-icon type="robot" /><span>AI 对话</span></a-menu-item>
          </a-menu-item-group>
          <a-menu-item-group key="mag-routing" title="模型与路由">
            <a-menu-item key="/admin/channels"><a-icon type="cloud-server" /><span>渠道管理</span></a-menu-item>
            <a-menu-item key="/admin/models"><a-icon type="api" /><span>模型管理</span></a-menu-item>
            <a-menu-item key="/admin/model-groups"><a-icon type="branches" /><span>模型分组</span></a-menu-item>
            <a-menu-item key="/admin/health"><a-icon type="heart" /><span>健康监控</span></a-menu-item>
          </a-menu-item-group>
          <a-menu-item-group key="mag-users" title="用户与代理">
            <a-menu-item key="/admin/users"><a-icon type="team" /><span>用户管理</span></a-menu-item>
            <a-menu-item key="/admin/agents"><a-icon type="apartment" /><span>代理管理</span></a-menu-item>
            <a-menu-item key="/admin/agent-assets"><a-icon type="wallet" /><span>代理资产</span></a-menu-item>
            <a-menu-item key="/admin/agent-settlements"><a-icon type="account-book" /><span>代理结算</span></a-menu-item>
            <a-menu-item key="/admin/agent-cash"><a-icon type="bank" /><span>代理提现</span></a-menu-item>
          </a-menu-item-group>
          <a-menu-item-group key="mag-commerce" title="商业与套餐">
            <a-menu-item key="/admin/payment-orders"><a-icon type="transaction" /><span>支付明细</span></a-menu-item>
            <a-menu-item key="/admin/subscription"><a-icon type="crown" /><span>套餐管理</span></a-menu-item>
            <a-menu-item key="/admin/subscription-sales"><a-icon type="pay-circle" /><span>套餐销售</span></a-menu-item>
            <a-menu-item key="/admin/redemption"><a-icon type="gift" /><span>兑换码管理</span></a-menu-item>
            <a-menu-item key="/admin/promotions"><a-icon type="share-alt" /><span>推广记录</span></a-menu-item>
          </a-menu-item-group>
          <a-menu-item-group key="mag-audit" title="日志与风控">
            <a-menu-item key="/admin/logs"><a-icon type="file-text" /><span>请求日志</span></a-menu-item>
            <a-menu-item key="/admin/agent-logs"><a-icon type="cluster" /><span>代理日志</span></a-menu-item>
            <a-menu-item key="/admin/cache-simulation"><a-icon type="thunderbolt" /><span>模拟缓存</span></a-menu-item>
            <a-menu-item key="/admin/security-risks"><a-icon type="safety" /><span>安全风控</span></a-menu-item>
            <a-menu-item key="/admin/ranking"><a-icon type="trophy" /><span>使用排行</span></a-menu-item>
          </a-menu-item-group>
          <a-menu-item-group key="mag-system" title="系统运营">
            <a-menu-item key="/admin/config"><a-icon type="setting" /><span>系统配置</span></a-menu-item>
            <a-menu-item key="/admin/price-adjustments"><a-icon type="dollar" /><span>价格调控</span></a-menu-item>
            <a-menu-item key="/admin/announcements"><a-icon type="notification" /><span>公告管理</span></a-menu-item>
          </a-menu-item-group>
        </a-menu>
      </div>

      <div class="sider-footer">
        <div class="sider-user-card" @click="goProfileFromDrawer">
          <div class="sider-avatar-wrap">
            <a-avatar size="small" icon="user" class="ios-avatar-admin" />
            <span class="sider-online-dot"></span>
          </div>
          <div class="sider-user-meta">
            <div class="sider-username">{{ username }}</div>
            <div class="sider-user-sub">平台管理员</div>
          </div>
          <a-icon type="right" class="sider-arrow" />
        </div>
      </div>
    </a-drawer>

    <!-- 主内容区域 -->
    <a-layout class="main-layout" :style="{ marginLeft: mainLayoutMarginLeft }">
      <!-- 顶部毛玻璃导航条 -->
      <a-layout-header class="ios-header">
        <div class="header-left">
          <button
            type="button"
            class="header-trigger-btn"
            :aria-label="isMobile ? '打开后台菜单' : (collapsed ? '展开侧边栏' : '收起侧边栏')"
            @click="handleToggleNav"
          >
            <a-icon :type="isMobile ? 'menu' : (collapsed ? 'menu-unfold' : 'menu-fold')" />
          </button>
          <span class="header-page-title">{{ currentPageTitle }}</span>
          <span v-if="!isMobile" class="header-scope-tag">管理后台</span>
        </div>

        <div class="header-right">
          <a-tooltip v-if="!isMobile" title="快速跳转 (⌘K)">
            <button class="header-icon-btn" type="button" aria-label="快速跳转" @click="openQuickJump">
              <a-icon type="search" />
            </button>
          </a-tooltip>

          <a-tooltip :title="isDark ? '切换浅色模式' : '切换暗色模式'">
            <button
              class="header-icon-btn"
              type="button"
              :aria-label="isDark ? '切换浅色模式' : '切换暗色模式'"
              @click="toggleTheme"
            >
              <a-icon :type="isDark ? 'bulb' : 'eye'" />
            </button>
          </a-tooltip>

          <a-dropdown>
            <span class="user-dropdown">
              <a-avatar size="small" icon="user" class="ios-avatar-admin" />
              <span class="header-username">{{ username }}</span>
            </span>
            <a-menu slot="overlay" @click="handleUserMenuClick">
              <a-menu-item key="profile">
                <a-icon type="user" />
                <span>个人信息</span>
              </a-menu-item>
              <a-menu-divider />
              <a-menu-item key="logout">
                <a-icon type="logout" />
                <span>退出登录</span>
              </a-menu-item>
            </a-menu>
          </a-dropdown>
        </div>
      </a-layout-header>

      <!-- 内容滚动区 -->
      <a-layout-content class="admin-content" :class="{ 'admin-content--fullscreen': isFullscreen }">
        <router-view />
      </a-layout-content>
    </a-layout>

    <!-- ⌘K 管理后台快速跳转弹窗 -->
    <a-modal
      v-model="quickJumpVisible"
      :footer="null"
      :closable="false"
      :width="500"
      wrapClassName="quick-jump-modal"
      @cancel="quickJumpVisible = false"
    >
      <div class="quick-jump-search-bar">
        <a-icon type="search" class="qj-search-icon" />
        <input
          ref="quickJumpInput"
          v-model="quickJumpQuery"
          type="text"
          class="qj-input"
          placeholder="搜索管理菜单（如：渠道、日志、用户、风控），回车跳转..."
          @keydown.down.prevent="moveQuickJump(1)"
          @keydown.up.prevent="moveQuickJump(-1)"
          @keydown.enter.prevent="confirmQuickJump"
        />
        <span class="qj-esc-kbd">ESC</span>
      </div>
      <div class="quick-jump-list">
        <button
          v-for="(item, idx) in filteredQuickRoutes"
          :key="item.path"
          type="button"
          class="quick-jump-item"
          :class="{ 'is-active': idx === quickJumpIndex }"
          @mouseenter="quickJumpIndex = idx"
          @click="navigateQuickJump(item)"
        >
          <span class="qj-item-left">
            <a-icon :type="item.icon" class="qj-item-icon" />
            <span class="qj-item-title">{{ item.title }}</span>
          </span>
          <span class="qj-item-group">{{ item.group }}</span>
        </button>
        <div v-if="!filteredQuickRoutes.length" class="quick-jump-empty">未找到匹配的管理页面</div>
      </div>
    </a-modal>
  </a-layout>
</template>

<script>
import { getUser, clearSiteClientCache } from '@/utils/auth'
import { logout as logoutApi } from '@/api/auth'

const ADMIN_QUICK_ROUTES = [
  { path: '/admin/dashboard', title: '仪表盘', group: '概览与工具', icon: 'dashboard', keywords: 'dashboard 概览 首页' },
  { path: '/admin/chat', title: 'AI 对话', group: '概览与工具', icon: 'robot', keywords: 'chat 对话 调试' },
  { path: '/admin/channels', title: '渠道管理', group: '模型与路由', icon: 'cloud-server', keywords: 'channels 渠道 上游' },
  { path: '/admin/models', title: '模型管理', group: '模型与路由', icon: 'api', keywords: 'models 模型 价格' },
  { path: '/admin/model-groups', title: '模型分组', group: '模型与路由', icon: 'branches', keywords: 'groups 分组 路由' },
  { path: '/admin/health', title: '健康监控', group: '模型与路由', icon: 'heart', keywords: 'health 监控 状态' },
  { path: '/admin/users', title: '用户管理', group: '用户与代理', icon: 'team', keywords: 'users 用户 账户 余额' },
  { path: '/admin/agents', title: '代理管理', group: '用户与代理', icon: 'apartment', keywords: 'agents 代理' },
  { path: '/admin/agent-assets', title: '代理资产', group: '用户与代理', icon: 'wallet', keywords: 'agent assets 资产' },
  { path: '/admin/agent-settlements', title: '代理结算', group: '用户与代理', icon: 'account-book', keywords: 'settlements 结算' },
  { path: '/admin/agent-cash', title: '代理提现', group: '用户与代理', icon: 'bank', keywords: 'cash 提现' },
  { path: '/admin/payment-orders', title: '支付明细', group: '商业与套餐', icon: 'transaction', keywords: 'payment orders 支付 订单 充值' },
  { path: '/admin/subscription', title: '套餐管理', group: '商业与套餐', icon: 'crown', keywords: 'subscription 套餐 订阅' },
  { path: '/admin/subscription-sales', title: '套餐销售', group: '商业与套餐', icon: 'pay-circle', keywords: 'sales 销售' },
  { path: '/admin/redemption', title: '兑换码管理', group: '商业与套餐', icon: 'gift', keywords: 'redemption 兑换码' },
  { path: '/admin/promotions', title: '推广记录', group: '商业与套餐', icon: 'share-alt', keywords: 'promotions 推广 邀请' },
  { path: '/admin/logs', title: '请求日志', group: '日志与风控', icon: 'file-text', keywords: 'logs 日志 账单' },
  { path: '/admin/agent-logs', title: '代理日志', group: '日志与风控', icon: 'cluster', keywords: 'agent logs 代理日志' },
  { path: '/admin/cache-simulation', title: '模拟缓存', group: '日志与风控', icon: 'thunderbolt', keywords: 'cache 缓存' },
  { path: '/admin/security-risks', title: '安全风控', group: '日志与风控', icon: 'safety', keywords: 'security risk 风控 安全' },
  { path: '/admin/ranking', title: '使用排行', group: '日志与风控', icon: 'trophy', keywords: 'ranking 排行' },
  { path: '/admin/config', title: '系统配置', group: '系统运营', icon: 'setting', keywords: 'config setting 系统 配置' },
  { path: '/admin/price-adjustments', title: '价格调控', group: '系统运营', icon: 'dollar', keywords: 'price 价格 调控 倍率' },
  { path: '/admin/announcements', title: '公告管理', group: '系统运营', icon: 'notification', keywords: 'announcements 公告' },
  { path: '/admin/profile', title: '个人信息', group: '账号', icon: 'user', keywords: 'profile 个人 密码' }
]

export default {
  name: 'AdminLayout',
  data() {
    return {
      collapsed: false,
      isMobile: false,
      mobileDrawerVisible: false,
      isDark: false,
      quickJumpVisible: false,
      quickJumpQuery: '',
      quickJumpIndex: 0
    }
  },
  computed: {
    selectedKeys() {
      return [this.$route.path]
    },
    username() {
      const user = getUser()
      return user ? user.username : '管理员'
    },
    isFullscreen() {
      return this.$route.meta && this.$route.meta.fullscreen === true
    },
    currentPageTitle() {
      return (this.$route.meta && this.$route.meta.title) || '管理后台'
    },
    mainLayoutMarginLeft() {
      if (this.isMobile) {
        return '0'
      }
      return this.collapsed ? '76px' : '248px'
    },
    filteredQuickRoutes() {
      const q = (this.quickJumpQuery || '').trim().toLowerCase()
      if (!q) return ADMIN_QUICK_ROUTES
      return ADMIN_QUICK_ROUTES.filter(item =>
        item.title.toLowerCase().includes(q) ||
        item.group.toLowerCase().includes(q) ||
        item.keywords.toLowerCase().includes(q)
      )
    }
  },
  watch: {
    '$route.path'() {
      if (this.isMobile) {
        this.mobileDrawerVisible = false
      }
    },
    quickJumpQuery() {
      this.quickJumpIndex = 0
    }
  },
  mounted() {
    this.isDark = document.documentElement.getAttribute('data-theme') === 'dark'
    this.updateViewport()
    window.addEventListener('resize', this.updateViewport)
    window.addEventListener('keydown', this.handleGlobalKeydown)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.updateViewport)
    window.removeEventListener('keydown', this.handleGlobalKeydown)
  },
  methods: {
    toggleTheme() {
      this.isDark = !this.isDark
      if (this.isDark) {
        document.documentElement.setAttribute('data-theme', 'dark')
      } else {
        document.documentElement.removeAttribute('data-theme')
      }
      try {
        localStorage.setItem('xiaole_theme', this.isDark ? 'dark' : 'light')
      } catch (e) {
        // ignore storage errors
      }
    },
    handleGlobalKeydown(e) {
      if ((e.metaKey || e.ctrlKey) && e.key && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        this.openQuickJump()
      }
    },
    openQuickJump() {
      this.quickJumpQuery = ''
      this.quickJumpIndex = 0
      this.quickJumpVisible = true
      this.$nextTick(() => {
        if (this.$refs.quickJumpInput) {
          this.$refs.quickJumpInput.focus()
        }
      })
    },
    moveQuickJump(delta) {
      const len = this.filteredQuickRoutes.length
      if (!len) return
      this.quickJumpIndex = (this.quickJumpIndex + delta + len) % len
    },
    confirmQuickJump() {
      const target = this.filteredQuickRoutes[this.quickJumpIndex]
      if (target) {
        this.navigateQuickJump(target)
      }
    },
    navigateQuickJump(item) {
      this.quickJumpVisible = false
      this.handleMenuClick({ key: item.path })
    },
    updateViewport() {
      const isMobile = window.innerWidth <= 768
      this.isMobile = isMobile
      if (!isMobile) {
        this.mobileDrawerVisible = false
      }
    },
    handleToggleNav() {
      if (this.isMobile) {
        this.mobileDrawerVisible = !this.mobileDrawerVisible
      } else {
        this.collapsed = !this.collapsed
      }
    },
    goProfileFromDrawer() {
      this.mobileDrawerVisible = false
      if (this.$route.path !== '/admin/profile') {
        this.$router.push('/admin/profile')
      }
    },
    handleMenuClick({ key }) {
      if (this.isMobile) {
        this.mobileDrawerVisible = false
      }
      if (this.$route.path !== key) {
        this.$router.push(key)
      }
    },
    handleUserMenuClick({ key }) {
      if (key === 'profile') {
        this.$router.push('/admin/profile')
      } else if (key === 'logout') {
        this.logout()
      }
    },
    logout() {
      logoutApi().finally(() => {
        clearSiteClientCache()
        this.$router.push('/login')
        this.$message.success('已退出登录')
      })
    }
  }
}
</script>

<style lang="less" scoped>
.ios-layout {
  height: 100vh;
  overflow: hidden;
}

@supports (height: 100dvh) {
  .ios-layout,
  .ios-sider,
  .main-layout {
    height: 100dvh;
  }
}

.ios-sider {
  height: 100vh;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 20;
  display: flex;
  flex-direction: column;
  background: var(--ios-glass-chrome, rgba(255, 255, 255, 0.80)) !important;
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(18px) saturate(180%));
  backdrop-filter: var(--ios-glass-blur, blur(18px) saturate(180%));
  border-right: 1px solid var(--ios-hairline);
  box-shadow: var(--ios-specular-top);
  contain: layout style;
  transition: width 0.2s ease;
}

/deep/ .ios-sider .ant-layout-sider-children {
  height: 100%;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.sider-brand,
.drawer-brand-bar {
  height: 60px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
  border-bottom: 1px solid var(--ios-hairline);
  cursor: pointer;

  &.is-collapsed {
    justify-content: center;
    padding: 0;
  }
}

.drawer-brand-bar {
  justify-content: space-between;
  cursor: default;
}

.drawer-brand-left {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.drawer-close-btn {
  width: 32px;
  height: 32px;
  border: 0;
  border-radius: 10px;
  background: var(--ios-recessed-bg);
  color: var(--ios-label-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.brand-icon-wrap {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(180deg, #1E293B 0%, #0B1221 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 12px -4px rgba(11, 18, 33, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.16);
}

.brand-img {
  width: 22px;
  height: 22px;
  object-fit: contain;
}

.brand-text-wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-width: 0;
  flex: 1;
}

.brand-text-col {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.2;
}

.brand-name {
  font-size: 14px;
  font-weight: 700;
  color: var(--ios-label-primary);
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-sub {
  font-size: 10px;
  font-weight: 500;
  color: var(--ios-label-quaternary);
  font-family: var(--ios-font-mono);
  margin-top: 2px;
}

.admin-pill {
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--ios-blue-tint);
  color: var(--ios-blue);
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 0.05em;
  font-family: var(--ios-font-mono);
  flex-shrink: 0;
}

/* ⌘K 快速跳转按钮 */
.sider-search-wrap {
  padding: 12px 12px 4px;
  flex-shrink: 0;
}

.sider-search-btn {
  width: 100%;
  height: 34px;
  padding: 0 10px;
  border-radius: 10px;
  border: 1px solid var(--ios-hairline);
  background: var(--ios-recessed-bg);
  color: var(--ios-label-tertiary);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12.5px;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;

  &:hover {
    background: var(--ios-grouped-bg);
    border-color: var(--ios-hairline-strong);
    color: var(--ios-label-primary);
  }
}

.sider-search-left {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.sider-kbd {
  padding: 1px 6px;
  border-radius: 5px;
  border: 1px solid var(--ios-hairline);
  background: var(--ios-grouped-bg);
  color: var(--ios-label-tertiary);
  font-family: var(--ios-font-mono);
  font-size: 10.5px;
  line-height: 1.4;
}

/* 菜单滚动区（隐藏原生滚动条） */
.sider-menu-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 6px 10px 16px;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
  scrollbar-width: none;

  &::-webkit-scrollbar {
    display: none;
  }
}

/deep/ .ios-menu.ant-menu {
  background: transparent !important;
  border-right: none !important;

  .ant-menu-item-group-title {
    padding: 13px 12px 5px;
    font-size: 11px;
    font-weight: 600;
    color: var(--ios-label-quaternary);
    letter-spacing: 0.02em;
    line-height: 1.3;
  }

  .ant-menu-item {
    position: relative;
    height: 36px;
    line-height: 36px;
    margin: 2px 0 !important;
    padding: 0 12px !important;
    border-radius: 10px;
    border: 1px solid transparent;
    color: var(--ios-label-secondary);
    font-size: 13px;
    font-weight: 500;
    display: flex;
    align-items: center;
    transition: background-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;

    &::after {
      display: none !important;
    }

    .anticon {
      font-size: 14.5px;
      color: var(--ios-label-tertiary);
      margin-right: 10px;
      transition: color 0.15s ease;
    }

    &:hover {
      background: var(--ios-hover-bg) !important;
      color: var(--ios-label-primary);

      .anticon {
        color: var(--ios-label-primary);
      }
    }

    &.ant-menu-item-selected {
      background: var(--ios-grouped-bg) !important;
      border-color: var(--ios-hairline);
      box-shadow: var(--ios-shadow-thumb);
      color: var(--ios-blue) !important;
      font-weight: 600;

      &::before {
        content: "";
        position: absolute;
        left: 3px;
        top: 8px;
        bottom: 8px;
        width: 3px;
        border-radius: 3px;
        background: var(--ios-blue);
      }

      .anticon {
        color: var(--ios-blue);
      }
    }
  }

  &.ant-menu-inline-collapsed {
    width: 100%;

    .ant-menu-item {
      justify-content: center;
      padding: 0 !important;

      .anticon {
        margin-right: 0;
        font-size: 16px;
      }
    }
  }
}

.sider-footer {
  flex-shrink: 0;
  padding: 10px 12px 14px;
  border-top: 1px solid var(--ios-hairline);
}

.sider-user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 11px;
  border-radius: 12px;
  background: var(--ios-grouped-bg);
  border: 1px solid var(--ios-hairline);
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  cursor: pointer;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;

  &:hover {
    border-color: var(--ios-hairline-strong);
    box-shadow: var(--ios-shadow-thumb);
  }
}

.sider-avatar-wrap {
  position: relative;
  display: inline-flex;
  flex-shrink: 0;
}

.sider-online-dot {
  position: absolute;
  right: -1px;
  bottom: -1px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--ios-green-dot);
  border: 1.5px solid var(--ios-grouped-bg);
}

.ios-avatar-admin {
  background: linear-gradient(180deg, #334155 0%, #0F172A 100%) !important;
  flex-shrink: 0;
}

.sider-user-meta {
  flex: 1;
  min-width: 0;
}

.sider-username {
  font-size: 13px;
  font-weight: 600;
  color: var(--ios-label-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  line-height: 1.3;
}

.sider-user-sub {
  font-size: 11px;
  color: var(--ios-label-tertiary);
  line-height: 1.3;
}

.sider-arrow {
  font-size: 11px;
  color: var(--ios-label-quaternary);
}

.main-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  min-width: 0;
  transition: margin-left 0.2s ease;
}

.ios-header {
  height: 60px;
  line-height: normal;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: var(--ios-glass-chrome, rgba(255, 255, 255, 0.80)) !important;
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(18px) saturate(180%));
  backdrop-filter: var(--ios-glass-blur, blur(18px) saturate(180%));
  border-bottom: 1px solid var(--ios-hairline);
  z-index: 15;
  flex-shrink: 0;
  contain: layout style;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.header-trigger-btn {
  width: 34px;
  height: 34px;
  border: 1px solid var(--ios-hairline);
  border-radius: 10px;
  background: var(--ios-grouped-bg);
  color: var(--ios-label-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;

  &:hover {
    border-color: rgba(0, 113, 227, 0.32);
    background: var(--ios-blue-tint);
    color: var(--ios-blue);
  }
}

.header-page-title {
  font-size: 15.5px;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: var(--ios-label-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.header-scope-tag {
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--ios-blue-tint);
  color: var(--ios-blue);
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  white-space: nowrap;
}

.header-icon-btn {
  width: 34px;
  height: 34px;
  border: 1px solid var(--ios-hairline);
  border-radius: 10px;
  background: var(--ios-grouped-bg);
  color: var(--ios-label-secondary);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  flex-shrink: 0;
  transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;

  &:hover {
    border-color: rgba(0, 113, 227, 0.32);
    background: var(--ios-blue-tint);
    color: var(--ios-blue);
  }
}

.user-dropdown {
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 34px;
  padding: 0 12px 0 5px;
  border-radius: 999px;
  background: var(--ios-grouped-bg);
  border: 1px solid var(--ios-hairline);
  color: var(--ios-label-primary);
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  flex-shrink: 0;
  transition: border-color 0.15s ease;

  &:hover {
    border-color: var(--ios-hairline-strong);
  }
}

.admin-content {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 20px 24px 36px;
  background: transparent;
  -webkit-overflow-scrolling: touch;

  &--fullscreen {
    padding: 0;
    overflow: hidden;
  }
}

@media (max-width: 768px) {
  .ios-header {
    height: 54px;
    padding: 0 12px;
  }

  .header-username {
    display: none;
  }

  .user-dropdown {
    padding: 0;
    width: 34px;
    justify-content: center;
    background: transparent;
    border-color: transparent;
  }

  .admin-content {
    padding: 14px 12px calc(24px + env(safe-area-inset-bottom));

    &--fullscreen {
      padding: 0;
    }
  }
}
</style>
