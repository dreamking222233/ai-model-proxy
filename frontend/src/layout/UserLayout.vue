<template>
  <a-layout id="user-layout" class="ios-layout">
    <!-- 桌面端：iOS 轻量毛玻璃固定侧边栏（3 处真毛玻璃壳层之一） -->
    <a-layout-sider
      v-if="!isMobile"
      v-model="collapsed"
      collapsible
      :trigger="null"
      :width="236"
      :collapsed-width="76"
      class="ios-sider"
    >
      <!-- Logo 区域 -->
      <div class="sider-brand" :class="{ 'is-collapsed': collapsed }">
        <div class="brand-icon-wrap">
          <img :src="require('@/assets/brand-logo.png')" class="brand-img" alt="logo" />
        </div>
        <span v-if="!collapsed" class="brand-name">{{ siteName }}</span>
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
            <a-menu-item key="/user/m-chat">
              <a-icon type="mobile" />
              <span>手机端对话</span>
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
            <a-menu-item key="/user/m-chat">
              <a-icon type="mobile" />
              <span>手机端对话</span>
            </a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="g-dev" title="开发接入">
            <a-menu-item key="/user/api-keys">
              <a-icon type="key" />
              <span id="tour-menu-api-keys">API 密钥</span>
            </a-menu-item>
            <a-menu-item key="/user/models">
              <a-icon type="appstore" />
              <span>模型列表</span>
            </a-menu-item>
            <a-menu-item key="/user/quickstart">
              <a-icon type="rocket" />
              <span id="tour-menu-quickstart">快速开始</span>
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
            <a-menu-item key="/user/quickstart">
              <a-icon type="rocket" />
              <span id="tour-menu-quickstart">快速开始</span>
            </a-menu-item>
          </template>

          <a-menu-item-group v-if="!collapsed" key="g-finance" title="账单与资产">
            <a-menu-item key="/user/balance">
              <a-icon type="file-text" />
              <span>账单记录</span>
            </a-menu-item>
            <a-menu-item v-if="showRechargeMenu" key="/user/recharge">
              <a-icon type="wallet" />
              <span>在线充值</span>
            </a-menu-item>
            <a-menu-item key="/user/redemption">
              <a-icon type="gift" />
              <span>兑换码充值</span>
            </a-menu-item>
            <a-menu-item key="/user/asset-source">
              <a-icon type="profile" />
              <span>资产来源</span>
            </a-menu-item>
            <a-menu-item key="/user/stats">
              <a-icon type="pie-chart" />
              <span>用量统计</span>
            </a-menu-item>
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
            <a-menu-item key="/user/balance">
              <a-icon type="file-text" />
              <span>账单记录</span>
            </a-menu-item>
            <a-menu-item v-if="showRechargeMenu" key="/user/recharge">
              <a-icon type="wallet" />
              <span>在线充值</span>
            </a-menu-item>
            <a-menu-item key="/user/redemption">
              <a-icon type="gift" />
              <span>兑换码充值</span>
            </a-menu-item>
            <a-menu-item key="/user/asset-source">
              <a-icon type="profile" />
              <span>资产来源</span>
            </a-menu-item>
            <a-menu-item key="/user/stats">
              <a-icon type="pie-chart" />
              <span>用量统计</span>
            </a-menu-item>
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
          <a-avatar size="small" icon="user" class="ios-avatar" />
          <div class="sider-user-meta">
            <div class="sider-username">{{ username }}</div>
            <div class="sider-user-sub">个人信息与安全</div>
          </div>
          <a-icon type="right" class="sider-arrow" />
        </div>
      </div>
    </a-layout-sider>

    <!-- 手机端：iOS 毛玻璃侧滑全功能导航抽屉（层级 850：高于底部 Dock 40，低于新手引导 900 与弹窗 1000） -->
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
            <a-menu-item key="/user/m-chat">
              <a-icon type="mobile" />
              <span>手机端对话</span>
            </a-menu-item>
          </a-menu-item-group>

          <a-menu-item-group key="mg-dev" title="开发接入">
            <a-menu-item key="/user/api-keys">
              <a-icon type="key" />
              <span id="tour-menu-api-keys">API 密钥</span>
            </a-menu-item>
            <a-menu-item key="/user/models">
              <a-icon type="appstore" />
              <span>模型列表</span>
            </a-menu-item>
            <a-menu-item key="/user/quickstart">
              <a-icon type="rocket" />
              <span id="tour-menu-quickstart">快速开始</span>
            </a-menu-item>
          </a-menu-item-group>

          <a-menu-item-group key="mg-finance" title="账单与资产">
            <a-menu-item key="/user/balance">
              <a-icon type="file-text" />
              <span>账单记录</span>
            </a-menu-item>
            <a-menu-item v-if="showRechargeMenu" key="/user/recharge">
              <a-icon type="wallet" />
              <span>在线充值</span>
            </a-menu-item>
            <a-menu-item key="/user/redemption">
              <a-icon type="gift" />
              <span>兑换码充值</span>
            </a-menu-item>
            <a-menu-item key="/user/asset-source">
              <a-icon type="profile" />
              <span>资产来源</span>
            </a-menu-item>
            <a-menu-item key="/user/stats">
              <a-icon type="pie-chart" />
              <span>用量统计</span>
            </a-menu-item>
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
          <a-avatar size="small" icon="user" class="ios-avatar" />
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
      <!-- 顶部毛玻璃导航栏（3 处真毛玻璃壳层之一） -->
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

      <!-- 手机端：iOS 悬浮毛玻璃 5-Tab 底部导航栏（3 处真毛玻璃壳层之一） -->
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

    <!-- 平台公告抽屉（响应式宽度，手机端不越界） -->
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
      announcements: []
    }
  },
  computed: {
    selectedKeys() {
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
      return (this.$route.meta && this.$route.meta.title) || this.siteName
    },
    mainLayoutMarginLeft() {
      if (this.isMobile) return '0'
      return this.collapsed ? '76px' : '236px'
    }
  },
  watch: {
    '$route.path'() {
      if (this.isMobile) {
        this.mobileDrawerVisible = false
      }
    }
  },
  mounted() {
    this.syncViewport()
    window.addEventListener('resize', this.syncViewport)
    this.fetchSiteConfig()
    this.fetchAnnouncements()
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.syncViewport)
  },
  methods: {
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
      // 手机端在离开菜单引导步骤或跳过/完成引导时自动收起导航抽屉，避免残留遮挡页面目标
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
      if (this.$route.path !== key) {
        this.$router.push(key)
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
   桌面端：iOS 浅色毛玻璃侧栏（3 处真毛玻璃壳层之一）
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
  background: var(--ios-glass-chrome, rgba(255, 255, 255, 0.72)) !important;
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  border-right: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.1));
  box-shadow: var(--ios-specular-top, inset 0 1px 0 rgba(255, 255, 255, 0.95));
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
  height: 58px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.08));

  &.is-collapsed {
    justify-content: center;
    padding: 0;
  }
}

.drawer-brand-bar {
  justify-content: space-between;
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
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.1));
  color: var(--ios-label-secondary, #48484a);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.brand-icon-wrap {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: linear-gradient(180deg, #2b92ff 0%, #007aff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 3px 10px -3px rgba(0, 122, 255, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.35);
}

.brand-img {
  width: 22px;
  height: 22px;
  object-fit: contain;
}

.brand-name {
  font-size: 15px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 菜单滚动区 */
.sider-menu-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 8px 8px 14px;
  -webkit-overflow-scrolling: touch;

  &::-webkit-scrollbar {
    width: 4px;
  }
  &::-webkit-scrollbar-thumb {
    background: rgba(60, 60, 67, 0.16);
    border-radius: 4px;
  }
}

/deep/ .ios-menu.ant-menu {
  background: transparent !important;
  border-right: none !important;

  .ant-menu-item-group-title {
    padding: 12px 12px 6px;
    font-size: 11px;
    font-weight: 600;
    color: var(--ios-label-quaternary, #8e8e93);
    line-height: 1.3;
  }

  .ant-menu-item {
    height: 38px;
    line-height: 38px;
    margin: 2px 0 !important;
    padding: 0 12px !important;
    border-radius: 10px;
    color: var(--ios-label-secondary, #48484a);
    font-size: 13.5px;
    font-weight: 500;
    display: flex;
    align-items: center;
    transition: background-color 0.15s ease, color 0.15s ease;

    &::after {
      display: none !important;
    }

    .anticon {
      font-size: 15px;
      color: var(--ios-label-tertiary, #6e6e73);
      margin-right: 10px;
      transition: color 0.15s ease;
    }

    &:hover {
      background: var(--ios-hover-bg, rgba(118, 118, 128, 0.07)) !important;
      color: var(--ios-label-primary, #1c1c1e);
    }

    &.ant-menu-item-selected {
      background: var(--ios-active-row, rgba(0, 122, 255, 0.11)) !important;
      color: var(--ios-blue, #007aff) !important;
      font-weight: 600;

      .anticon {
        color: var(--ios-blue, #007aff);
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

/* 底部账号卡片 */
.sider-footer {
  flex-shrink: 0;
  padding: 10px 12px 14px;
  border-top: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.08));
}

.sider-user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 12px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  cursor: pointer;
  transition: background-color 0.15s ease;

  &:hover {
    background: rgba(118, 118, 128, 0.14);
  }
}

.ios-avatar {
  background: linear-gradient(180deg, #5ac8fa 0%, #007aff 100%) !important;
  flex-shrink: 0;
}

.sider-user-meta {
  flex: 1;
  min-width: 0;
}

.sider-username {
  font-size: 13px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  line-height: 1.3;
}

.sider-user-sub {
  font-size: 11px;
  color: var(--ios-label-tertiary, #6e6e73);
  line-height: 1.3;
}

.sider-arrow {
  font-size: 11px;
  color: var(--ios-label-quaternary, #8e8e93);
}

/* =============================================
   主区域 + 毛玻璃顶栏（3 处真毛玻璃壳层之一）
   ============================================= */
.main-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  min-width: 0;
  transition: margin-left 0.2s ease;
}

.ios-header {
  height: 58px;
  line-height: normal;
  padding: 0 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: var(--ios-glass-chrome, rgba(255, 255, 255, 0.72)) !important;
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  border-bottom: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.1));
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
  border: 0;
  border-radius: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-primary, #1c1c1e);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color 0.15s ease, color 0.15s ease;

  &:hover {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }
}

.header-page-title {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: var(--ios-label-primary, #1c1c1e);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.header-icon-btn {
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: 10px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-primary, #1c1c1e);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  transition: background-color 0.15s ease, color 0.15s ease;

  &:hover {
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
  }
}

.user-dropdown {
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 34px;
  padding: 0 10px 0 5px;
  border-radius: 999px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.09));
  color: var(--ios-label-primary, #1c1c1e);
  font-size: 13px;
  font-weight: 500;
  transition: background-color 0.15s ease;

  &:hover {
    background: rgba(118, 118, 128, 0.15);
  }
}

/* 主滚动内容区 */
.user-content {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 20px 24px 32px;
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
   手机端：悬浮毛玻璃 5-Tab 底部导航栏（3 处真毛玻璃壳层之一）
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
  border-radius: 26px;
  background: var(--ios-glass-chrome, rgba(255, 255, 255, 0.76));
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  border: 1px solid var(--ios-glass-rim, rgba(255, 255, 255, 0.9));
  box-shadow: var(--ios-shadow-dock, 0 14px 36px -10px rgba(15, 23, 42, 0.18)), var(--ios-specular-top);
  contain: layout style;
}

.dock-tab {
  appearance: none;
  border: 0;
  background: transparent;
  color: var(--ios-label-tertiary, #6e6e73);
  padding: 6px 4px;
  border-radius: 20px;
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
    background: var(--ios-blue-tint, rgba(0, 122, 255, 0.11));
    color: var(--ios-blue, #007aff);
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
  border: 0.5px solid var(--ios-hairline, rgba(60, 60, 67, 0.1));
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.88);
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
  color: var(--ios-label-primary, #1c1c1e);
  line-height: 1.4;
}

.announcement-content {
  white-space: pre-wrap;
  color: var(--ios-label-secondary, #48484a);
  line-height: 1.65;
  font-size: 13px;
  word-break: break-word;
}

.announcement-contact {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 10px;
  color: var(--ios-blue, #007aff);
  font-size: 13px;
  font-weight: 600;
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
  background: var(--ios-glass-chrome-strong, rgba(255, 255, 255, 0.86));
  -webkit-backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
  backdrop-filter: var(--ios-glass-blur, blur(14px) saturate(160%));
}
</style>
