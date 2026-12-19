<template>
  <a-layout id="admin-layout" class="ios-layout">
    <!-- 桌面端：iOS 轻量毛玻璃侧栏（24 项菜单按业务清晰分为 6 组） -->
    <a-layout-sider
      v-if="!isMobile"
      v-model="collapsed"
      collapsible
      :trigger="null"
      :width="240"
      :collapsed-width="76"
      class="ios-sider"
    >
      <!-- Logo 区域 -->
      <div class="sider-brand" :class="{ 'is-collapsed': collapsed }">
        <div class="brand-icon-wrap">
          <img :src="require('@/assets/brand-logo.png')" class="brand-img" alt="logo" />
        </div>
        <div v-if="!collapsed" class="brand-text-wrap">
          <span class="brand-name">AI 模型中转</span>
          <span class="admin-pill">ADMIN</span>
        </div>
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
          <a-avatar size="small" icon="user" class="ios-avatar-admin" />
          <div class="sider-user-meta">
            <div class="sider-username">{{ username }}</div>
            <div class="sider-user-sub">平台管理员</div>
          </div>
          <a-icon type="right" class="sider-arrow" />
        </div>
      </div>
    </a-layout-sider>

    <!-- 手机端：带遮罩、可随时关闭的 iOS 毛玻璃侧滑抽屉 -->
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
          <a-avatar size="small" icon="user" class="ios-avatar-admin" />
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
  </a-layout>
</template>

<script>
import { getUser, clearSiteClientCache } from '@/utils/auth'
import { logout as logoutApi } from '@/api/auth'

export default {
  name: 'AdminLayout',
  data() {
    return {
      collapsed: false,
      isMobile: false,
      mobileDrawerVisible: false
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
      return this.collapsed ? '76px' : '240px'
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
    this.updateViewport()
    window.addEventListener('resize', this.updateViewport)
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.updateViewport)
  },
  methods: {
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
  gap: 8px;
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
  background: linear-gradient(180deg, #3a3a3c 0%, #1c1c1e 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 3px 10px -3px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.22);
}

.brand-img {
  width: 22px;
  height: 22px;
  object-fit: contain;
}

.brand-text-wrap {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
  flex: 1;
}

.brand-name {
  font-size: 14.5px;
  font-weight: 600;
  color: var(--ios-label-primary, #1c1c1e);
  letter-spacing: -0.02em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.admin-pill {
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.12));
  color: var(--ios-label-secondary, #48484a);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.04em;
  flex-shrink: 0;
}

.sider-menu-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 6px 8px 16px;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;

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
    padding: 12px 12px 5px;
    font-size: 11px;
    font-weight: 600;
    color: var(--ios-label-quaternary, #8e8e93);
    line-height: 1.3;
  }

  .ant-menu-item {
    height: 36px;
    line-height: 36px;
    margin: 2px 0 !important;
    padding: 0 12px !important;
    border-radius: 10px;
    color: var(--ios-label-secondary, #48484a);
    font-size: 13px;
    font-weight: 500;
    display: flex;
    align-items: center;
    transition: background-color 0.15s ease, color 0.15s ease;

    &::after {
      display: none !important;
    }

    .anticon {
      font-size: 14.5px;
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
        font-size: 16px;
      }
    }
  }
}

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

.ios-avatar-admin {
  background: linear-gradient(180deg, #636366 0%, #2c2c2e 100%) !important;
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

.header-scope-tag {
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--ios-recessed-bg, rgba(118, 118, 128, 0.1));
  color: var(--ios-label-tertiary, #6e6e73);
  font-size: 11px;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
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

.admin-content {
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

  .admin-content {
    padding: 14px 12px calc(24px + env(safe-area-inset-bottom));

    &--fullscreen {
      padding: 0;
    }
  }
}
</style>
