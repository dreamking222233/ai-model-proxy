<template>
  <a-layout id="user-layout" class="ios-layout">
    <!-- 桌面端：光学瓷白毛玻璃固定侧边栏 -->
    <a-layout-sider
      v-if="!isMobile"
      v-model="collapsed"
      collapsible
      :trigger="null"
      :width="244"
      :collapsed-width="76"
      class="ios-sider"
    >
      <!-- Logo 区域 -->
      <div class="sider-brand" :class="{ 'is-collapsed': collapsed }" @click="handleMenuClick({ key: '/user/dashboard' })">
        <div class="brand-icon-wrap">
          <img :src="require('@/assets/brand-logo.png')" class="brand-img" alt="logo" />
        </div>
        <div v-if="!collapsed" class="brand-text-col">
          <span class="brand-name">{{ siteName }}</span>
          <span class="brand-sub">Model Gateway</span>
        </div>
      </div>

      <!-- ⌘K 快速跳转触发器 -->
      <div v-if="!collapsed" class="sider-search-wrap">
        <button type="button" class="sider-search-btn" @click="openQuickJump">
          <span class="sider-search-left">
            <a-icon type="search" />
            <span>快速跳转...</span>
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
          <a-menu-item-group v-if="!collapsed" key="g-workspace" title="工作空间">
            <a-menu-item key="/user/dashboard">
              <a-icon type="dashboard" />
              <span>仪表盘</span>
            </a-menu-item>
            <a-menu-item key="/user/chat">
              <a-icon type="message" />
              <span>AI 对话</span>
            </a-menu-item>
            <a-menu-item key="/user/media-workbench">
              <a-icon type="picture" />
              <span>媒体工作台</span>
            </a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/user/dashboard">
              <a-icon type="dashboard" />
              <span>仪表盘</span>
            </a-menu-item>
            <a-menu-item key="/user/chat">
              <a-icon type="message" />
              <span>AI 对话</span>
            </a-menu-item>
            <a-menu-item key="/user/media-workbench">
              <a-icon type="picture" />
              <span>媒体工作台</span>
            </a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="g-dev-billing" title="开发与账务">
            <a-menu-item key="/user/api-keys">
              <a-icon type="key" />
              <span id="tour-menu-api-keys">API 密钥</span>
            </a-menu-item>
            <a-menu-item key="/user/models">
              <a-icon type="appstore" />
              <span>模型列表</span>
            </a-menu-item>
            <a-menu-item key="/user/balance">
              <a-icon type="bar-chart" />
              <span>账单与用量</span>
            </a-menu-item>
            <a-menu-item key="/user/recharge">
              <a-icon type="wallet" />
              <span>{{ showRechargeMenu ? '充值与资产' : '资产来源' }}</span>
            </a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/user/api-keys">
              <a-icon type="key" />
              <span id="tour-menu-api-keys">API 密钥</span>
            </a-menu-item>
            <a-menu-item key="/user/models">
              <a-icon type="appstore" />
              <span>模型列表</span>
            </a-menu-item>
            <a-menu-item key="/user/balance">
              <a-icon type="bar-chart" />
              <span>账单与用量</span>
            </a-menu-item>
            <a-menu-item key="/user/recharge">
              <a-icon type="wallet" />
              <span>{{ showRechargeMenu ? '充值与资产' : '资产来源' }}</span>
            </a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="g-community" title="社区与推广">
            <a-menu-item key="/user/ranking">
              <a-icon type="trophy" />
              <span>使用排行</span>
            </a-menu-item>
            <a-menu-item key="/user/promotion">
              <a-icon type="share-alt" />
              <span>推广链接</span>
            </a-menu-item>
          </a-menu-item-group>
          <template v-else>
            <a-menu-item key="/user/ranking">
              <a-icon type="trophy" />
              <span>使用排行</span>
            </a-menu-item>
            <a-menu-item key="/user/promotion">
              <a-icon type="share-alt" />
              <span>推广链接</span>
            </a-menu-item>
          </template>
        </a-menu>
      </div>

      <!-- 底部用户信息 -->
      <div class="sider-footer" v-if="!collapsed">
        <div class="sider-user-card" @click="$router.push('/user/profile')">
          <div class="sider-avatar-wrap">
            <a-avatar size="small" icon="user" class="ios-avatar" />
            <span class="sider-online-dot"></span>
          </div>
          <div class="sider-user-meta">
            <div class="sider-username">{{ username }}</div>
            <div class="sider-user-sub">个人信息与安全</div>
          </div>
          <a-icon type="right" class="sider-arrow" />
        </div>
      </div>
    </a-layout-sider>

    <!-- 手机端：侧滑全功能导航抽屉（层级 850：高于底部 Dock 40，低于新手引导 900 与弹窗 1000） -->
    <a-drawer
      v-if="isMobile"
      placement="left"
      :width="280"
      :z-index="850"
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
          <span class="brand-name">{{ siteName }}</span>
        </div>
        <button type="button" class="drawer-close-btn" aria-label="关闭菜单" @click="mobileDrawerVisible = false">
          <a-icon type="close" />
        </button>
      </div>

      <div class="sider-menu-scroll drawer-menu-scroll">
        <a-menu
          theme="light"
          mode="inline"
          :selectedKeys="selectedKeys"
          @click="handleMenuClick"
          class="ios-menu"
        >
          <a-menu-item-group key="mg-workspace" title="工作空间">
            <a-menu-item key="/user/dashboard">
              <a-icon type="dashboard" />
              <span>仪表盘</span>
            </a-menu-item>
            <a-menu-item key="/user/chat">
              <a-icon type="message" />
              <span>AI 对话</span>
            </a-menu-item>
            <a-menu-item key="/user/media-workbench">
              <a-icon type="picture" />
              <span>媒体工作台</span>
            </a-menu-item>
          </a-menu-item-group>

          <a-menu-item-group key="mg-dev-billing" title="开发与账务">
            <a-menu-item key="/user/api-keys">
              <a-icon type="key" />
              <span id="tour-menu-api-keys">API 密钥</span>
            </a-menu-item>
            <a-menu-item key="/user/models">
              <a-icon type="appstore" />
              <span>模型列表</span>
            </a-menu-item>
            <a-menu-item key="/user/balance">
              <a-icon type="bar-chart" />
              <span>账单与用量</span>
            </a-menu-item>
            <a-menu-item key="/user/recharge">
              <a-icon type="wallet" />
              <span>{{ showRechargeMenu ? '充值与资产' : '资产来源' }}</span>
            </a-menu-item>
          </a-menu-item-group>

          <a-menu-item-group key="mg-community" title="社区与推广">
            <a-menu-item key="/user/ranking">
              <a-icon type="trophy" />
              <span>使用排行</span>
            </a-menu-item>
            <a-menu-item key="/user/promotion">
              <a-icon type="share-alt" />
              <span>推广链接</span>
            </a-menu-item>
          </a-menu-item-group>
        </a-menu>
      </div>

      <div class="sider-footer">
        <div class="sider-user-card" @click="goProfileFromDrawer">
          <div class="sider-avatar-wrap">
            <a-avatar size="small" icon="user" class="ios-avatar" />
            <span class="sider-online-dot"></span>
          </div>
          <div class="sider-user-meta">
            <div class="sider-username">{{ username }}</div>
            <div class="sider-user-sub">个人信息与安全</div>
          </div>
          <a-icon type="right" class="sider-arrow" />
        </div>
      </div>
    </a-drawer>

    <!-- 主内容区域 -->
    <a-layout class="main-layout" :style="{ marginLeft: mainLayoutMarginLeft }">
      <!-- 顶部毛玻璃导航栏 -->
      <a-layout-header class="ios-header">
        <div class="header-left">
          <button
            type="button"
            class="header-trigger-btn"
            :aria-label="isMobile ? '打开导航菜单' : (collapsed ? '展开侧边栏' : '收起侧边栏')"
            @click="handleToggleNav"
          >
            <a-icon :type="isMobile ? 'menu' : (collapsed ? 'menu-unfold' : 'menu-fold')" />
          </button>
          <span class="header-page-title">{{ currentPageTitle }}</span>
        </div>

        <div class="header-right">
          <button
            id="tour-menu-quickstart"
            type="button"
            class="header-quickstart-btn"
            :class="{ active: isRouteActive('/user/quickstart') }"
            @click="handleMenuClick({ key: '/user/quickstart' })"
          >
            <a-icon type="rocket" />
            <span>快速开始</span>
          </button>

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

          <a-badge :count="announcementCount" :offset="[-2, 5]">
            <a-tooltip title="平台公告">
              <button class="header-icon-btn" type="button" @click="openAnnouncementDrawer">
                <a-icon type="notification" />
              </button>
            </a-tooltip>
          </a-badge>

          <a-dropdown>
            <span class="user-dropdown">
              <a-avatar size="small" icon="user" class="ios-avatar" />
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

      <!-- 滚动内容区 -->
      <a-layout-content
        class="user-content"
        :class="{
          'user-content--fullscreen': isFullscreen,
          'user-content--has-dock': isMobile && !isFullscreen
        }"
      >
        <router-view />
      </a-layout-content>

      <!-- 手机端：悬浮毛玻璃 5-Tab 底部导航栏 -->
      <div v-if="isMobile && !isFullscreen" class="mobile-dock-wrap">
        <nav class="mobile-glass-dock" aria-label="快捷导航">
          <button
            type="button"
            class="dock-tab"
            :class="{ active: isRouteActive('/user/dashboard') }"
            @click="handleMenuClick({ key: '/user/dashboard' })"
          >
            <a-icon type="dashboard" />
            <span>概览</span>
          </button>
          <button
            type="button"
            class="dock-tab"
            :class="{ active: isRouteActive('/user/api-keys') }"
            @click="handleMenuClick({ key: '/user/api-keys' })"
          >
            <a-icon type="key" />
            <span>密钥</span>
          </button>
          <button
            type="button"
            class="dock-tab"
            :class="{ active: isRouteActive('/user/balance') }"
            @click="handleMenuClick({ key: '/user/balance' })"
          >
            <a-icon type="file-text" />
            <span>账单</span>
          </button>
          <button
            type="button"
            class="dock-tab"
            :class="{ active: isRouteActive('/user/models') }"
            @click="handleMenuClick({ key: '/user/models' })"
          >
            <a-icon type="appstore" />
            <span>模型</span>
          </button>
          <button
            type="button"
            class="dock-tab"
            :class="{ active: mobileDrawerVisible }"
            @click="mobileDrawerVisible = true"
          >
            <a-icon type="ellipsis" />
            <span>更多</span>
          </button>
        </nav>
      </div>
    </a-layout>

    <!-- ⌘K 快速跳转弹窗 -->
    <a-modal
      v-model="quickJumpVisible"
      :footer="null"
      :closable="false"
      :width="480"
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
          placeholder="搜索页面名称或功能，回车跳转..."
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
        <div v-if="!filteredQuickRoutes.length" class="quick-jump-empty">未找到匹配的页面</div>
      </div>
    </a-modal>

    <!-- 平台公告抽屉 -->
    <a-drawer
      title="平台公告"
      placement="right"
      :width="isMobile ? '100%' : 420"
      :visible="announcementDrawerVisible"
      @close="announcementDrawerVisible = false"
    >
      <a-spin :spinning="announcementLoading">
        <div v-if="announcements.length" class="announcement-list">
          <div v-for="item in announcements" :key="item.id" class="announcement-item">
            <div class="announcement-head">
              <div class="announcement-title">{{ item.title }}</div>
              <a-tag :color="item.source === 'fixed' ? 'blue' : 'green'">
                {{ item.source === 'fixed' ? '开屏' : '平台' }}
              </a-tag>
            </div>
            <div class="announcement-content">{{ item.content }}</div>
            <div v-if="item.support_wechat || item.support_qq" class="announcement-contact">
              <span v-if="item.support_wechat"><a-icon type="wechat" /> {{ item.support_wechat }}</span>
              <span v-if="item.support_qq"><a-icon type="qq" /> {{ item.support_qq }}</span>
            </div>
          </div>
        </div>
        <a-empty v-else description="暂无公告" />
      </a-spin>
    </a-drawer>

    <UserOnboardingTour
      @expand-sidebar="handleExpandSidebar"
      @collapse-sidebar="handleCollapseSidebar"
    />
  </a-layout>
</template>

<script>
import { getUser, clearSiteClientCache } from '@/utils/auth'
import { getAnnouncements, getSiteConfig } from '@/api/user'
import { logout as logoutApi } from '@/api/auth'
import UserOnboardingTour from '@/components/common/UserOnboardingTour.vue'
import { isOnboardingActive } from '@/utils/onboarding'

export default {
  name: 'UserLayout',
  components: {
    UserOnboardingTour
  },
  data() {
    return {
      collapsed: false,
      isMobile: false,
      mobileDrawerVisible: false,
      siteConfig: {},
      announcementDrawerVisible: false,
      announcementLoading: false,
      announcements: [],
      isDark: false,
      quickJumpVisible: false,
      quickJumpQuery: '',
      quickJumpIndex: 0
    }
  },
  computed: {
    selectedKeys() {
      if (this.$route.path === '/user/m-chat') {
        return ['/user/chat']
      }
      return [this.$route.path]
    },
    username() {
      const user = getUser()
      return user ? user.username : '用户'
    },
    siteName() {
      return this.siteConfig.site_name || 'AI 模型中转'
    },
    showRechargeMenu() {
      return Boolean(this.siteConfig.online_recharge_enabled)
    },
    announcementCount() {
      return this.announcements.length
    },
    isFullscreen() {
      return this.$route.meta && this.$route.meta.fullscreen === true
    },
    currentPageTitle() {
      if (this.$route.path === '/user/recharge' && !this.showRechargeMenu) {
        return '资产来源'
      }
      return (this.$route.meta && this.$route.meta.title) || this.siteName
    },
    mainLayoutMarginLeft() {
      if (this.isMobile) return '0'
      return this.collapsed ? '76px' : '244px'
    },
    quickRoutes() {
      return [
        { path: '/user/dashboard', title: '仪表盘', group: '工作空间', icon: 'dashboard', keywords: 'dashboard overview 概览 首页' },
        { path: '/user/chat', title: 'AI 对话', group: '工作空间', icon: 'message', keywords: 'chat 对话 聊天' },
        { path: '/user/media-workbench', title: '媒体工作台', group: '工作空间', icon: 'picture', keywords: 'media image 生图 媒体' },
        { path: '/user/api-keys', title: 'API 密钥', group: '开发与账务', icon: 'key', keywords: 'api key token 密钥' },
        { path: '/user/models', title: '模型列表', group: '开发与账务', icon: 'appstore', keywords: 'models 模型 广场 价格' },
        { path: '/user/balance', title: '账单与用量', group: '开发与账务', icon: 'bar-chart', keywords: 'balance log usage 账单 消费 用量' },
        { path: '/user/recharge', title: this.showRechargeMenu ? '充值与资产' : '资产来源', group: '开发与账务', icon: 'wallet', keywords: 'recharge 充值 兑换 资产' },
        { path: '/user/quickstart', title: '快速开始', group: '接入指南', icon: 'rocket', keywords: 'quickstart docs 接入 文档' },
        { path: '/user/ranking', title: '使用排行', group: '社区与推广', icon: 'trophy', keywords: 'ranking 排行 榜单' },
        { path: '/user/promotion', title: '推广链接', group: '社区与推广', icon: 'share-alt', keywords: 'promotion 邀请 推广' },
        { path: '/user/profile', title: '个人信息与安全', group: '账号', icon: 'user', keywords: 'profile 密码 个人 信息' }
      ]
    },
    filteredQuickRoutes() {
      const q = (this.quickJumpQuery || '').trim().toLowerCase()
      if (!q) return this.quickRoutes
      return this.quickRoutes.filter(item =>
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
    this.syncViewport()
    window.addEventListener('resize', this.syncViewport)
    window.addEventListener('keydown', this.handleGlobalKeydown)
    this.fetchSiteConfig()
    this.fetchAnnouncements()
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.syncViewport)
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
    syncViewport() {
      const mobile = window.innerWidth <= 768
      this.isMobile = mobile
      if (!mobile) {
        this.mobileDrawerVisible = false
      } else if (!isOnboardingActive()) {
        this.collapsed = true
      }
    },
    handleToggleNav() {
      if (this.isMobile) {
        this.mobileDrawerVisible = !this.mobileDrawerVisible
      } else {
        this.collapsed = !this.collapsed
      }
    },
    handleExpandSidebar() {
      if (this.isMobile) {
        this.mobileDrawerVisible = true
      } else {
        this.collapsed = false
      }
    },
    handleCollapseSidebar() {
      if (this.isMobile) {
        this.mobileDrawerVisible = false
      }
    },
    isRouteActive(path) {
      return this.$route.path === path
    },
    goProfileFromDrawer() {
      this.mobileDrawerVisible = false
      if (this.$route.path !== '/user/profile') {
        this.$router.push('/user/profile')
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
      this.announcementLoading = true
      try {
        const res = await getAnnouncements()
        this.announcements = Array.isArray(res.data) ? res.data : []
      } catch (e) {
        this.announcements = []
      } finally {
        this.announcementLoading = false
      }
    },
    openAnnouncementDrawer() {
      this.announcementDrawerVisible = true
      this.fetchAnnouncements()
    },
    handleMenuClick({ key }) {
      if (this.isMobile) {
        this.mobileDrawerVisible = false
      }
      const targetPath = (key === '/user/chat' && this.isMobile) ? '/user/m-chat' : key
      if (this.$route.path !== targetPath) {
        this.$router.push(targetPath)
      }
    },
    handleUserMenuClick({ key }) {
      if (key === 'profile') {
        this.$router.push('/user/profile')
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

/* =============================================
   桌面端：光学瓷白毛玻璃侧栏
   ============================================= */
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
  border-right: 1px solid var(--ios-hairline, rgba(15, 23, 42, 0.075));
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
  gap: 11px;
  flex-shrink: 0;
  border-bottom: 1px solid var(--ios-hairline, rgba(15, 23, 42, 0.075));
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
  gap: 10px;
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
  background: linear-gradient(180deg, #1682F0 0%, #0071E3 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 12px -4px rgba(0, 113, 227, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.30);
}

.brand-img {
  width: 22px;
  height: 22px;
  object-fit: contain;
}

.brand-text-col {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.2;
}

.brand-name {
  font-size: 14.5px;
  font-weight: 700;
  color: var(--ios-label-primary);
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-sub {
  font-size: 10.5px;
  font-weight: 500;
  color: var(--ios-label-quaternary);
  font-family: var(--ios-font-mono);
  margin-top: 2px;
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
  padding: 6px 10px 14px;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;

  &::-webkit-scrollbar {
    display: none;
  }
}

/deep/ .ios-menu.ant-menu {
  background: transparent !important;
  border-right: none !important;

  .ant-menu-item-group-title {
    padding: 14px 12px 5px;
    font-size: 11px;
    font-weight: 600;
    color: var(--ios-label-quaternary);
    letter-spacing: 0.02em;
    line-height: 1.3;
  }

  .ant-menu-item {
    position: relative;
    height: 38px;
    line-height: 38px;
    margin: 2px 0 !important;
    padding: 0 12px !important;
    border-radius: 10px;
    border: 1px solid transparent;
    color: var(--ios-label-secondary);
    font-size: 13.5px;
    font-weight: 500;
    display: flex;
    align-items: center;
    transition: background-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;

    &::after {
      display: none !important;
    }

    .anticon {
      font-size: 15px;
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

    /* 悬浮白瓷选中胶囊 + 3px 左侧科技蓝指示条 */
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
        top: 9px;
        bottom: 9px;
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
        font-size: 17px;
      }
    }
  }
}

/* 底部精致白瓷账号卡 */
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

.ios-avatar {
  background: linear-gradient(180deg, #38BDF8 0%, #0071E3 100%) !important;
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

/* =============================================
   主区域 + 毛玻璃顶栏（严格锁定单行防挤压）
   ============================================= */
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

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  white-space: nowrap;
}

.header-quickstart-btn {
  appearance: none;
  border: 1px solid rgba(0, 113, 227, 0.24);
  height: 34px;
  padding: 0 13px;
  border-radius: 999px;
  background: var(--ios-blue-tint);
  color: var(--ios-blue);
  font-size: 13px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;

  &:hover {
    background: rgba(0, 113, 227, 0.15);
    border-color: rgba(0, 113, 227, 0.36);
  }

  &.active {
    background: var(--ios-blue);
    border-color: var(--ios-blue);
    color: #ffffff;
    box-shadow: 0 4px 12px -4px rgba(0, 113, 227, 0.45);
  }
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
  transition: border-color 0.15s ease, background-color 0.15s ease;

  &:hover {
    border-color: var(--ios-hairline-strong);
  }
}

/* 主滚动内容区 */
.user-content {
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

  &--has-dock {
    padding-bottom: calc(88px + env(safe-area-inset-bottom));
  }
}

/* =============================================
   手机端：悬浮毛玻璃 5-Tab 底部导航栏
   ============================================= */
.mobile-dock-wrap {
  position: fixed;
  left: 12px;
  right: 12px;
  bottom: calc(10px + env(safe-area-inset-bottom));
  z-index: 40;
  pointer-events: none;
}

.mobile-glass-dock {
  pointer-events: auto;
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  padding: 5px;
  border-radius: 24px;
  background: var(--ios-glass-chrome);
  -webkit-backdrop-filter: var(--ios-glass-blur);
  backdrop-filter: var(--ios-glass-blur);
  border: 1px solid var(--ios-hairline);
  box-shadow: var(--ios-shadow-dock), var(--ios-specular-top);
  contain: layout style;
}

.dock-tab {
  appearance: none;
  border: 0;
  background: transparent;
  color: var(--ios-label-tertiary);
  padding: 6px 4px;
  border-radius: 18px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-size: 10.5px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;

  /deep/ .anticon {
    font-size: 16px;
  }

  &.active {
    background: var(--ios-blue-tint);
    color: var(--ios-blue);
    font-weight: 600;
  }
}

/* 公告列表 */
.announcement-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.announcement-item {
  padding: 15px 16px;
  border: 1px solid var(--ios-hairline);
  border-radius: 14px;
  background: var(--ios-grouped-bg);
}

.announcement-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 8px;
}

.announcement-title {
  font-size: 14.5px;
  font-weight: 600;
  color: var(--ios-label-primary);
  line-height: 1.4;
}

.announcement-content {
  white-space: pre-wrap;
  color: var(--ios-label-secondary);
  line-height: 1.65;
  font-size: 13px;
  word-break: break-word;
}

.announcement-contact {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 10px;
  color: var(--ios-blue);
  font-size: 13px;
  font-weight: 600;
}

@media (max-width: 768px) {
  .ios-header {
    height: 54px;
    padding: 0 12px;
  }

  .header-right {
    gap: 6px;
  }

  .header-quickstart-btn {
    height: 32px;
    padding: 0 10px;
    font-size: 12.5px;
    gap: 5px;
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

  .user-content {
    padding: 14px 12px 24px;

    &--fullscreen {
      padding: 0;
    }

    &--has-dock {
      padding-bottom: calc(88px + env(safe-area-inset-bottom));
    }
  }
}
</style>

<style lang="less">
.ios-mobile-nav-drawer .ant-drawer-content {
  background: var(--ios-glass-chrome-strong, rgba(255, 255, 255, 0.94));
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(18px) saturate(180%));
  backdrop-filter: var(--ios-glass-blur, blur(18px) saturate(180%));
}
</style>
